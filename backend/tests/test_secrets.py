import pytest

from arena.game.secrets import ADJECTIVES, NOUNS, Secret, generate_secret

TOO_COMMON = {"RED", "SUN", "DOG", "BLUE", "CAT", "THE", "AND"}


def test_pools_are_big_clean_and_disjoint() -> None:
    for pool in (ADJECTIVES, NOUNS):
        assert len(pool) >= 40
        assert len(set(pool)) == len(pool)
        assert all(w.isalpha() and w.isupper() and 3 <= len(w) <= 9 for w in pool)
        assert not TOO_COMMON & set(pool)
    assert not set(ADJECTIVES) & set(NOUNS)


def test_generate_builds_adjective_plus_noun() -> None:
    s = generate_secret()
    assert s.first in ADJECTIVES and s.second in NOUNS
    assert s.word == s.first + s.second


def test_generate_is_random() -> None:
    assert len({generate_secret().word for _ in range(40)}) > 5


def test_encode_parse_round_trip() -> None:
    s = Secret(first="COPPER", second="HAWK")
    assert s.encode() == "COPPER|HAWK"
    assert Secret.parse("COPPER|HAWK") == s


@pytest.mark.parametrize("raw", ["", "COPPERHAWK", "|HAWK", "COPPER|", "a|b|c"])
def test_parse_rejects_bad_input(raw: str) -> None:
    with pytest.raises(ValueError):
        Secret.parse(raw)
