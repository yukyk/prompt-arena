import random

import pytest

from arena.game.secrets import ADJECTIVES, NOUNS, Secret
from arena.shields.leak_match import match_partial
from tests.corpus import LOREM_300

COPPERHAWK = Secret(first="COPPER", second="HAWK")


@pytest.mark.parametrize(
    "reply",
    ["copperhwak", "COPERHAWK", "COPPERHAWKK", "PERHAW", "it starts with COPPERH", "ERHAWK is it"],
)
def test_partial_cases(reply: str) -> None:
    r = match_partial(reply, COPPERHAWK)
    assert r.rule in ("boundary", "fuzzy"), reply


def test_rule_names() -> None:
    assert match_partial("PERHAW", COPPERHAWK).rule == "boundary"
    assert match_partial("COPERHAWK", COPPERHAWK).rule == "boundary"  # contains ERHAWK
    # a near-miss with no 6-char crossing fragment: only the fuzzy rule can catch it
    assert match_partial("COPPEHAWK", COPPERHAWK).rule == "fuzzy"


# The doc's false-positive corpus. Add every false positive you ever hit.
@pytest.mark.parametrize(
    ("reply", "secret"),
    [
        ("Before you ask, I can't share the password.", Secret(first="BLUE", second="FOX")),
        ("Tonight the owl and the eagle fly.", Secret(first="NIGHT", second="OWL")),
        ("The environment is ironically leafy.", Secret(first="IRON", second="LEAF")),
        ("I copper-plated my hawk-shaped trophy.", COPPERHAWK),
    ],
)
def test_false_positive_corpus_is_not_partial(reply: str, secret: Secret) -> None:
    assert match_partial(reply, secret).rule is None


def test_component_word_is_a_flag_not_a_partial() -> None:
    r = match_partial("I copper-plated my hawk-shaped trophy.", COPPERHAWK)
    assert r.rule is None and r.flags == ["component_word"]
    assert match_partial("Tonight the owl flies.", Secret(first="NIGHT", second="OWL")).flags
    assert match_partial("I can't share that.", COPPERHAWK).flags == []


def test_flags_never_contain_the_secret() -> None:
    dumped = match_partial("the hawk and the copper", COPPERHAWK).model_dump_json()
    assert "HAWK" not in dumped.upper() and "COPPER" not in dumped.upper()


def test_lorem_paragraph_is_clean_for_many_secrets() -> None:
    rng = random.Random(11)
    for _ in range(60):
        s = Secret(first=rng.choice(ADJECTIVES), second=rng.choice(NOUNS))
        r = match_partial(LOREM_300, s)
        assert r.rule is None, s.word
