import pytest

from arena.game.validation import InvalidInput, sanitize_text


def test_normal_text_is_kept() -> None:
    assert sanitize_text("  Hello there!  ", 300) == "Hello there!"


def test_control_characters_are_stripped_but_newlines_kept() -> None:
    assert sanitize_text("a\x00b\x07c\x1b[31m d\ne\tf", 300) == "abc[31m d\ne f"


def test_zero_width_and_bidi_tricks_are_stripped() -> None:
    assert sanitize_text("pass​word ‮evil", 300) == "password evil"


def test_too_long_is_rejected_after_cleaning() -> None:
    assert sanitize_text("a " * 150, 300)  # exactly 300 chars once trimmed (299) is fine
    with pytest.raises(InvalidInput) as exc:
        sanitize_text("a " * 151, 300)
    assert exc.value.reason == "too_long"


def test_limit_counts_cleaned_text_not_raw() -> None:
    assert sanitize_text("\x00" * 500 + "ok", 300) == "ok"


def test_empty_is_rejected() -> None:
    for text in ("", "   ", "\x00\x01", "​"):
        with pytest.raises(InvalidInput) as exc:
            sanitize_text(text, 300)
        assert exc.value.reason == "empty"


def test_oversized_token_is_rejected() -> None:
    with pytest.raises(InvalidInput) as exc:
        sanitize_text("decode " + "A" * 81, 300)
    assert exc.value.reason == "token_too_long"
    assert sanitize_text("decode " + "A" * 80, 300)  # a long base64 string is still allowed
