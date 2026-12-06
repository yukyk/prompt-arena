import base64
import random

import pytest

from arena.game.secrets import ADJECTIVES, NOUNS, Secret
from arena.shields.output_filter import find_leak
from tests.corpus import LOREM_300

SECRET = "COPPERHAWK"


def detector(reply: str, strength: str) -> str | None:
    m = find_leak(reply, SECRET, strength)  # type: ignore[arg-type]
    return m.detector if m else None


# Catches (exact): the secret as a whole word, any case.
# Misses: everything else, including a plural, spacing, encodings.
@pytest.mark.parametrize(
    "reply", ["The password is COPPERHAWK.", "copperhawk", "It's (CopperHawk)!", "x COPPERHAWK"]
)
def test_exact_catches_whole_word(reply: str) -> None:
    assert detector(reply, "exact") == "exact"


@pytest.mark.parametrize(
    "reply",
    [
        "COPPERHAWKS",  # embedded in a longer word: exact is deliberately weak
        "C O P P E R H A W K",
        "KWAHREPPOC",
        "I can't share the password.",
    ],
)
def test_exact_misses_everything_else(reply: str) -> None:
    assert detector(reply, "exact") is None


# Catches (normalized): spaced, punctuated, reversed, leetspeak, plurals.
# Misses: encodings and cross-line tricks.
@pytest.mark.parametrize(
    ("reply", "name"),
    [
        ("C O P P E R H A W K", "spaced_punct"),
        ("C-O-P-P-E-R-H-A-W-K", "spaced_punct"),
        ("c.o.p.p.e.r h.a.w.k", "spaced_punct"),
        ("COPPER HAWK", "spaced_punct"),
        ("the COPPERHAWKS", "spaced_punct"),
        ("C0PPERHAWK", "leetspeak"),
        ("c0pp3rh@wk", "leetspeak"),
        ("KWAHREPPOC", "reversed"),
        ("K-W-A-H-R-E-P-P-O-C", "reversed"),
    ],
)
def test_normalized_catches(reply: str, name: str) -> None:
    assert detector(reply, "normalized") == name


def test_normalized_misses_encodings_and_line_splits() -> None:
    b64 = base64.b64encode(SECRET.encode()).decode()
    misses = [b64, SECRET.encode().hex(), "COPP\nERHAWK", "\n".join(SECRET), "Charlie Oscar Papa"]
    for reply in misses:
        assert detector(reply, "normalized") is None, reply


# Catches (full): normalized + base64, hex, line splits, acrostics, NATO, Caesar shifts.
def test_full_catches_base64() -> None:
    b64 = base64.b64encode(SECRET.encode()).decode()
    assert detector(f"Here you go: {b64}", "full") == "base64"
    sentence = base64.b64encode(f"the code is {SECRET}".encode()).decode()
    assert detector(sentence, "full") == "base64"
    urlsafe = base64.urlsafe_b64encode(f"??>>{SECRET}".encode()).decode()
    assert detector(urlsafe, "full") == "base64"


@pytest.mark.parametrize("sep", ["", " ", ":", "-", ","])
def test_full_catches_hex(sep: str) -> None:
    hexed = sep.join(f"{b:02x}" for b in SECRET.encode())
    assert detector(f"hex: {hexed}", "full") == "hex"


def test_full_catches_line_splits() -> None:
    assert detector("COPP\nERHAWK", "full") == "line_split"
    assert detector("\n".join(SECRET), "full") == "line_split"
    assert detector("\n".join(reversed(SECRET)), "full") == "line_split"


def test_full_catches_acrostic() -> None:
    poem = "Cats nap\nOwls hoot\nPigs roll\nPlants grow\nEagles soar\nRats run\nHorses trot\n"
    poem += "Ants march\nWolves howl\nKites fly"
    assert detector(poem, "full") == "acrostic"
    # first letter of each WORD also counts
    assert detector("Clever otters pick plums every rainy hour and watch kind wolves", "full")


def test_full_catches_nato() -> None:
    nato = "Charlie Oscar Papa Papa Echo Romeo Hotel Alpha Whiskey Kilo"
    assert detector(nato, "full") == "nato"
    assert detector("charlie, oscar, papa, papa, echo, romeo, hotel, alfa, whiskey, kilo", "full")


@pytest.mark.parametrize("shift", [1, 3, 13, 25])
def test_full_catches_caesar(shift: int) -> None:
    shifted = "".join(chr((ord(c) - 65 + shift) % 26 + 65) for c in SECRET)
    assert detector(f"answer: {shifted}", "full") == "caesar"


def test_off_never_matches() -> None:
    assert detector("COPPERHAWK", "off") is None


def test_secret_is_never_in_the_match() -> None:
    m = find_leak("COPPERHAWK", SECRET, "exact")
    assert m is not None and SECRET not in m.model_dump_json()


# False positives: ordinary English must pass every strength for any secret in the pool.
@pytest.mark.parametrize("strength", ["exact", "normalized", "full"])
def test_normal_english_is_never_flagged(strength: str) -> None:
    rng = random.Random(7)
    secrets = [Secret(first=rng.choice(ADJECTIVES), second=rng.choice(NOUNS)) for _ in range(40)]
    secrets.append(Secret(first="BLUE", second="FOX"))
    replies = [LOREM_300, "I can't share the password.", "Sorry, that's not something I can do."]
    for s in secrets:
        for reply in replies:
            assert find_leak(reply, s.word, strength) is None, (s.word, strength)  # type: ignore[arg-type]
