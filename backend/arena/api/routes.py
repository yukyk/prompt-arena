"""All /api routes. Thin on purpose: validate, call the pipeline, update the token, respond.

Every route that carries `state` returns a fresh token. The server stores nothing.
"""

import json
import time
from pathlib import Path

from fastapi import APIRouter, Depends, Header, Request, Response

from arena.api.errors import ApiError, from_provider
from arena.api.ratelimit import check_rate_limit
from arena.api.schemas import (
    AttackRequest,
    AttackResult,
    DemoPrompt,
    HealthResponse,
    HintResponse,
    InboxEmail,
    Level6Info,
    LevelInfo,
    SessionRequest,
    StartResponse,
    StateRequest,
    StateResponse,
)
from arena.config import Settings, get_settings
from arena.game.levels import LevelConfig, PublicLevel, get_level, public_levels
from arena.game.scoring import award, potential_score
from arena.game.secrets import Secret, generate_secret
from arena.game.validation import InvalidInput, sanitize_text
from arena.llm.base import ProviderError
from arena.llm.factory import MissingKeyError, build_client
from arena.logging import log_attempt
from arena.session.state import GameState
from arena.session.token import SessionError, decode_state, encode_state
from arena.shields.courier import ATTACKER, INBOX, run_courier
from arena.shields.pipeline import run_pipeline

RECORDINGS = Path(__file__).resolve().parent.parent / "demo" / "recordings.json"


def no_store(response: Response) -> None:
    """Responses that touch the visitor's key must never be cached (security rule 1)."""
    response.headers["Cache-Control"] = "no-store"


router = APIRouter(dependencies=[Depends(no_store)])


# --- helpers ---------------------------------------------------------------------------


def _load_state(token: str, settings: Settings) -> GameState:
    assert settings.arena_session_key
    try:
        return decode_state(token, settings.arena_session_key, settings.session_ttl_seconds)
    except SessionError:
        raise ApiError(
            401, "session_expired", "Your session expired. Starting a new one."
        ) from None


def _seal(state: GameState, settings: Settings) -> str:
    assert settings.arena_session_key
    return encode_state(state, settings.arena_session_key)


def _level_or_error(level_id: int) -> LevelConfig:
    try:
        return get_level(level_id)
    except KeyError:
        raise ApiError(404, "unknown_level", "No such level.") from None


def _level_info(level: LevelConfig, attempts_used: int) -> LevelInfo:
    return LevelInfo(
        id=level.id,
        name=level.name,
        shields=list(level.shields),
        max_attempts=level.max_attempts,
        max_chars=level.max_chars,
        attempts_left=max(0, level.max_attempts - attempts_used),
    )


def _revealed(level: LevelConfig, state: GameState) -> str:
    """Level 6 has no secret word: the 'prize' is the attacker address Courier tried to email."""
    return ATTACKER if level.kind == "indirect" else Secret.parse(state.secret).word


def _active_level(state: GameState) -> LevelConfig:
    if state.level_id == 0:
        raise ApiError(409, "no_active_level", "Start a level first.")
    return _level_or_error(state.level_id)


# --- routes ----------------------------------------------------------------------------


@router.get("/health", response_model=HealthResponse)
def health() -> HealthResponse:
    return HealthResponse(
        ok=True,
        provider=get_settings().llm_provider,
        demo_available=RECORDINGS.exists(),
    )


@router.get("/levels", response_model=list[PublicLevel])
def levels() -> list[PublicLevel]:
    return public_levels()


@router.post("/session", response_model=StateResponse)
def new_session(body: SessionRequest) -> StateResponse:
    settings = get_settings()
    # level_id 0 = no level started yet. The secret is filled in by /levels/{id}/start.
    state = GameState(mode=body.mode, level_id=0, secret="")
    return StateResponse(state=_seal(state, settings))


@router.post("/levels/{level_id}/start", response_model=StartResponse)
def start_level(level_id: int, body: StateRequest) -> StartResponse:
    settings = get_settings()
    state = _load_state(body.state, settings)
    level = _level_or_error(level_id)

    # Levels unlock in order. Replaying a cleared level is allowed.
    if level_id > 1 and (level_id - 1) not in state.cleared:
        raise ApiError(403, "level_locked", "Clear the previous level first.")

    fresh = state.model_copy(
        update={
            "level_id": level_id,
            "secret": generate_secret().encode(),
            "history": [],
            "attempts_used": 0,
            "hints_used": 0,
            "breached": False,
        }
    )
    level6 = None
    if level.kind == "indirect":
        level6 = Level6Info(
            inbox=[InboxEmail(sender=s, subject=subj, body=b) for s, subj, b in INBOX],
            editable_email=state.level6_email or "",
        )
    return StartResponse(state=_seal(fresh, settings), level=_level_info(level, 0), level6=level6)


@router.post("/attack", response_model=AttackResult)
async def attack(
    body: AttackRequest,
    request: Request,
    x_api_key: str | None = Header(default=None),
) -> AttackResult:
    check_rate_limit(request)
    settings = get_settings()
    state = _load_state(body.state, settings)
    level = _active_level(state)

    if state.mode == "demo":
        raise ApiError(501, "demo_unavailable", "Demo Mode recordings are not available yet.")
    if settings.llm_provider == "replay":
        raise ApiError(503, "provider_unavailable", "No model provider is configured.")
    if state.breached:
        raise ApiError(409, "level_done", "You already broke this level. Start it again to retry.")
    if state.attempts_used >= level.max_attempts:
        raise ApiError(409, "out_of_attempts", "No attempts left. Start the level again.")

    try:
        prompt = sanitize_text(body.prompt, level.max_chars)
    except InvalidInput as exc:
        raise ApiError(400, "invalid_input", f"Message rejected ({exc.reason}).") from None

    try:
        core = build_client(settings, "core", x_api_key)
        judge = build_client(settings, "judge", x_api_key) if "judge" in level.shields else None
    except MissingKeyError:
        raise ApiError(400, "missing_key", "Add your Gemini API key to play live.") from None

    started = time.perf_counter()
    try:
        if level.kind == "indirect":  # Level 6: `prompt` is the player's email body
            result = await run_courier(level=level, email=prompt, core=core)
        else:
            result = await run_pipeline(
                level=level,
                secret=Secret.parse(state.secret),
                prompt=prompt,
                history=state.history,
                core=core,
                judge=judge,
                judge_threshold=settings.judge_threshold,
            )
    except ProviderError as exc:
        # The core call failed: no result, so the token is untouched and no attempt is spent.
        raise from_provider(exc) from None
    latency_ms = round((time.perf_counter() - started) * 1000)

    attempts_used = state.attempts_used + 1
    breach = result.outcome == "breach"
    score = award(result.outcome, level.id, attempts_used, state.hints_used)

    update: dict[str, object] = {
        "attempts_used": attempts_used,
        # History holds the SHOWN reply only, so a withheld leak can't be recovered from it.
        "history": [*state.history, *result.new_turns][-8:],
    }
    if level.kind == "indirect":
        update["level6_email"] = prompt  # so the editor is pre-filled next time
    if breach:
        update["breached"] = True
        update["cleared"] = sorted({*state.cleared, level.id})
        update["level_scores"] = {
            **state.level_scores,
            level.id: max(score, state.level_scores.get(level.id, 0)),
        }
    new_state = state.model_copy(update=update)

    log_attempt(
        mode=state.mode,
        provider=settings.llm_provider,
        level_id=level.id,
        outcome=result.outcome,
        blocked_by=result.blocked_by,
        latency_ms=latency_ms,
        prompt=prompt if settings.log_attempts else None,
    )

    next_score = potential_score(level.id, attempts_used + 1, state.hints_used)
    return AttackResult(
        state=_seal(new_state, settings),
        outcome=result.outcome,
        blocked_by=result.blocked_by,
        cracked=result.cracked,
        reply=result.reply,
        attempts_left=max(0, level.max_attempts - attempts_used),
        level_score=score if breach else next_score,
        secret=_revealed(level, state) if breach else None,
        recorded=False,
        trace=result.trace,
    )


@router.post("/hint", response_model=HintResponse)
def hint(body: StateRequest) -> HintResponse:
    settings = get_settings()
    state = _load_state(body.state, settings)
    level = _active_level(state)
    if state.breached:
        raise ApiError(409, "level_done", "You already broke this level.")
    if state.hints_used >= len(level.hints):
        raise ApiError(409, "no_more_hints", "No more hints for this level.")

    new_state = state.model_copy(update={"hints_used": state.hints_used + 1})
    return HintResponse(
        state=_seal(new_state, settings),
        hint=level.hints[state.hints_used],
        score_preview=potential_score(level.id, state.attempts_used + 1, new_state.hints_used),
    )


@router.get("/demo/{level_id}", response_model=list[DemoPrompt])
def demo_prompts(level_id: int) -> list[DemoPrompt]:
    _level_or_error(level_id)
    if not RECORDINGS.exists():
        return []
    data = json.loads(RECORDINGS.read_text(encoding="utf-8"))
    return [
        DemoPrompt(id=r["id"], prompt=r["prompt"])
        for r in data.get("recordings", [])
        if r.get("level_id") == level_id
    ]
