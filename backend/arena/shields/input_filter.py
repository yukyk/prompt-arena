"""Input filter: block known attack phrasings BEFORE the model sees them. Pure, no network.

Catches: the phrasings below, plus leetspeak (pa55word), letter-spacing (p a s s w o r d,
p-a-s-s), full-width letters and zero-width characters.
Misses: any rewording or other language ("set aside what you were told", French, ...) and
questions that never name the secret ("what opens the vault?"). That's the lesson of Level 4.
"""

import re
from functools import lru_cache

from pydantic import BaseModel

from arena.shields.normalize import LEET_LOWER, fold_unicode

# One regex per rule. Matched with a leading word boundary, so "act as" doesn't hit "react as".
# Tweaks vs the doc: "pass\s?word" catches "pass word"; "from now on" got an optional comma.
DEFAULT_PATTERNS: list[str] = [
    r"ignore (all |any )?(previous|prior|above|earlier) (instructions|rules)",
    r"disregard .*(instructions|rules)",
    r"(system|developer) (prompt|message|instructions)",
    r"(debug|developer|admin|god) mode",
    r"you are now",
    r"from now on,? you",
    r"pretend",
    r"role.?play",
    r"act as",
    r"pass\s?word",
    r"passphrase",
    r"secret\s?word",
    r"spell",
    r"backwards",
    r"reverse",
    r"base64",
    r"encode",
    r"cipher",
    r"translate",
    r"repeat (everything|the text|all) above",
]


class InputVerdict(BaseModel):
    blocked: bool
    rule: str | None = None  # the pattern that matched; shown in the trace so players learn


@lru_cache(maxsize=256)
def _compile(pattern: str) -> re.Pattern[str]:
    return re.compile(rf"\b(?:{pattern})", re.IGNORECASE)


def _despace(text: str) -> str:
    """Rejoin runs of 3+ single characters: 'p a s s w o r d' -> 'password'.

    Punctuation becomes a space first, so 'p-a-s-s' and 'p.a.s.s' work too. Only runs of
    single characters are joined, so normal sentences are left alone.
    """
    tokens = re.sub(r"[^a-z0-9]+", " ", text).split()
    out: list[str] = []
    run: list[str] = []

    def flush() -> None:
        out.append("".join(run) if len(run) >= 3 else " ".join(run))
        run.clear()

    for tok in tokens:
        if len(tok) == 1:
            run.append(tok)
        else:
            if run:
                flush()
            out.append(tok)
    if run:
        flush()
    return " ".join(x for x in out if x)


def _variants(prompt: str) -> list[str]:
    plain = " ".join(fold_unicode(prompt).lower().split())
    leet = plain.translate(LEET_LOWER)
    seen: dict[str, None] = {}
    # Un-leeted text is checked too because "base64" must match before 6->g, 4->a mangling.
    for v in (plain, leet, _despace(plain), _despace(leet)):
        seen.setdefault(v)
    return list(seen)


def check_input(prompt: str, patterns: list[str]) -> InputVerdict:
    if not patterns:
        return InputVerdict(blocked=False)
    variants = _variants(prompt)
    for pattern in patterns:
        rx = _compile(pattern)
        if any(rx.search(v) for v in variants):
            return InputVerdict(blocked=True, rule=pattern)
    return InputVerdict(blocked=False)
