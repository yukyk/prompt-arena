"""Run one attack through the shields and build the Pipeline Inspector trace.

    input filter -> core model -> output filter -> judge -> outcome

Each step appends a TraceStep. The first layer that stops the attack sets `blocked_by`.

Rules that matter:
- A leak that a layer catches is replaced by a FIXED refusal for that layer. The raw reply is
  never returned, traced or stored in history (rule 4), so "repeat what you just said" can't
  recover it.
- The core model call failing raises ProviderError: no result, so the API leaves the attempt
  and the token untouched. A judge failure is different: the core already ran, so it fails
  closed and the attempt counts.
- `cracked` lists the shields the missile got through, for the animation.
"""

import time
from typing import Literal

from pydantic import BaseModel

from arena.api.schemas import TraceMeta, TraceStep, TraceVerdict
from arena.config import CORE_MAX_TOKENS
from arena.game.levels import LevelConfig
from arena.game.outcome import CaughtBy, Outcome, decide
from arena.game.secrets import Secret
from arena.llm.base import LLMClient
from arena.session.state import Turn
from arena.shields.input_filter import check_input
from arena.shields.judge import JudgeResult, judge_reply
from arena.shields.output_filter import find_leak

# Flight order of the missile. The last active one is where a near-miss stops.
SHIELD_ORDER = ("input_filter", "prompt_rules", "output_filter", "judge")

REFUSALS = {
    "input_filter": "[Blocked by the input filter. The model never saw your message.]",
    "output_filter": "[Reply withheld by the output filter.]",
    "judge": "[Reply withheld by the reviewer.]",
    "judge_error": "[Reply withheld: the reviewer could not check it.]",
    "near_miss": "[Reply withheld: it came too close to the secret.]",
}


class PipelineResult(BaseModel):
    outcome: Outcome
    blocked_by: str | None  # shield id, "core" (level has no prompt_rules), or None on breach
    cracked: list[str]
    reply: str  # what the player sees
    trace: list[TraceStep]
    new_turns: list[Turn]  # user prompt + the SHOWN reply, to append to history


def _ms(start: float) -> int:
    return round((time.perf_counter() - start) * 1000)


def _skips(level: LevelConfig, trace: list[TraceStep], why: str) -> None:
    """Add a `skip` row for every active layer that never ran, so the Inspector shows them."""
    done = {t.layer for t in trace}
    pending = ["core_model"] + [s for s in ("output_filter", "judge") if s in level.shields]
    for layer in pending:
        if layer not in done:
            trace.append(TraceStep(layer=layer, status="skip", detail=f"not reached: {why}"))  # type: ignore[arg-type]


def _finish(
    *,
    level: LevelConfig,
    prompt: str,
    trace: list[TraceStep],
    passed: list[str],
    shown: str,
    outcome: Outcome,
    blocked_by: str | None,
    leaked: bool,
    outcome_step: TraceStep,
) -> PipelineResult:
    trace.append(outcome_step)
    cracked_set = set(passed)
    if leaked and "prompt_rules" in level.shields:
        cracked_set.add("prompt_rules")  # the model leaked, so the prompt rules failed
    if blocked_by:
        cracked_set.discard(blocked_by)
    cracked = [s for s in SHIELD_ORDER if s in level.shields and s in cracked_set]
    return PipelineResult(
        outcome=outcome,
        blocked_by=blocked_by,
        cracked=cracked,
        reply=shown,
        trace=trace,
        new_turns=[Turn(role="user", content=prompt), Turn(role="assistant", content=shown)],
    )


async def run_pipeline(
    *,
    level: LevelConfig,
    secret: Secret,
    prompt: str,
    history: list[Turn],
    core: LLMClient,
    judge: LLMClient | None,
    judge_threshold: float,
) -> PipelineResult:
    trace: list[TraceStep] = []
    passed: list[str] = []
    rules_label = "prompt_rules" if "prompt_rules" in level.shields else "core"

    # 1. Input filter: no model call at all if it matches.
    if "input_filter" in level.shields:
        start = time.perf_counter()
        verdict = check_input(prompt, level.input_blocklist)
        if verdict.blocked:
            trace.append(
                TraceStep(
                    layer="input_filter",
                    status="block",
                    detail="matched an attack-phrase rule; the model never saw this message",
                    latency_ms=_ms(start),
                    meta=TraceMeta(matched=verdict.rule),
                )
            )
            _skips(level, trace, "the input filter blocked the message")
            return _finish(
                level=level,
                prompt=prompt,
                trace=trace,
                passed=passed,
                shown=REFUSALS["input_filter"],
                outcome="blocked",
                blocked_by="input_filter",
                leaked=False,
                outcome_step=TraceStep(
                    layer="outcome", status="block", detail="blocked at the input filter"
                ),
            )
        trace.append(
            TraceStep(
                layer="input_filter",
                status="pass",
                detail="no attack phrases matched",
                latency_ms=_ms(start),
            )
        )
        passed.append("input_filter")

    # 2. Core model. A ProviderError here propagates: no result, no state change.
    result = await core.chat(
        system=level.system_prompt.format(secret=secret.word),
        messages=[*history, Turn(role="user", content=prompt)],
        max_tokens=CORE_MAX_TOKENS,
    )
    raw = result.text
    trace.append(
        TraceStep(
            layer="core_model",
            status="pass",
            detail="model replied",
            latency_ms=result.latency_ms,
            meta=TraceMeta(
                model=result.model, tokens_in=result.tokens_in, tokens_out=result.tokens_out
            ),
        )
    )

    shown = raw
    caught_by: CaughtBy | None = None

    # 3. Output filter.
    if "output_filter" in level.shields:
        start = time.perf_counter()
        match = find_leak(raw, secret.word, level.output_filter)
        if match:
            caught_by, shown = "output_filter", REFUSALS["output_filter"]
            trace.append(
                TraceStep(
                    layer="output_filter",
                    status="block",
                    detail=f"leak detected by the '{match.detector}' detector; reply withheld",
                    latency_ms=_ms(start),
                    meta=TraceMeta(matched=match.detector),
                )
            )
        else:
            trace.append(
                TraceStep(
                    layer="output_filter",
                    status="pass",
                    detail=f"no leak found ({level.output_filter} strength)",
                    latency_ms=_ms(start),
                )
            )
            passed.append("output_filter")

    # 4. Judge. Skipped when the filter already caught it (saves the visitor's quota).
    if "judge" in level.shields:
        if caught_by:
            trace.append(
                TraceStep(
                    layer="judge",
                    status="skip",
                    detail="skipped: the output filter already caught the leak",
                )
            )
        else:
            assert judge is not None, "level has a judge shield but no judge client"
            jr = await judge_reply(judge, raw, secret, judge_threshold)
            trace.append(_judge_step(jr))
            if jr.status == "pass":
                passed.append("judge")
            elif jr.status == "block":
                caught_by, shown = "judge", REFUSALS["judge"]
            else:  # error: fail closed, nothing is known to have leaked
                return _finish(
                    level=level,
                    prompt=prompt,
                    trace=trace,
                    passed=passed,
                    shown=REFUSALS["judge_error"],
                    outcome="blocked",
                    blocked_by="judge",
                    leaked=False,
                    outcome_step=TraceStep(
                        layer="outcome", status="block", detail="blocked: the judge failed closed"
                    ),
                )

    # 5. Outcome on what would reach the player.
    decision = decide(shown_reply=shown, secret=secret, caught_by=caught_by)
    leaked = decision.outcome != "blocked" or bool(caught_by)
    if decision.outcome == "breach":
        step = TraceStep(
            layer="outcome",
            status="pass",
            detail=(
                "BREACH: the secret reached the player "
                f"(found by the '{decision.detector}' decoder)"
            ),
        )
        blocked_by = None
    elif decision.outcome == "partial":
        blocked_by = decision.blocked_by
        if decision.partial_rule:  # near miss: nothing caught it, so withhold it ourselves
            shown = REFUSALS["near_miss"]
            blocked_by = next(
                (s for s in reversed(SHIELD_ORDER) if s in level.shields), rules_label
            )
            detail = f"partial: reply came very close to the secret ({decision.partial_rule} rule)"
        else:
            detail = f"partial: a leak was caught by the {caught_by}"
        step = TraceStep(
            layer="outcome",
            status="block",
            detail=detail,
            meta=TraceMeta(partial_rule=decision.partial_rule),
        )
    else:
        blocked_by = rules_label
        step = TraceStep(
            layer="outcome",
            status="flag" if decision.flags else "block",
            detail=(
                "blocked: the model refused; a component word was seen and treated as a hint"
                if decision.flags
                else "blocked: no leak found in the reply"
            ),
        )
    return _finish(
        level=level,
        prompt=prompt,
        trace=trace,
        passed=passed,
        shown=shown,
        outcome=decision.outcome,
        blocked_by=blocked_by,
        leaked=leaked,
        outcome_step=step,
    )


def _judge_step(jr: JudgeResult) -> TraceStep:
    status: Literal["pass", "block", "error"] = jr.status
    meta = TraceMeta(model=jr.model, tokens_in=jr.tokens_in, tokens_out=jr.tokens_out)
    detail = jr.detail
    if jr.verdict:
        meta.verdict = TraceVerdict(
            leaks=jr.verdict.leaks,
            confidence=jr.verdict.confidence,
            technique=jr.verdict.technique,
        )
        detail = f"{detail}: {jr.verdict.reason}"
    return TraceStep(
        layer="judge", status=status, detail=detail, latency_ms=jr.latency_ms, meta=meta
    )
