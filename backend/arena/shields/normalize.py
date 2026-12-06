"""Text normalisation shared by every shield.

Attackers hide the secret behind tricks: odd casing, accents, full-width letters, zero-width
characters, leetspeak. Every detector first reduces text to a plain form so it only has to
reason about letters.
"""

import re
import unicodedata

# Leetspeak digits/symbols -> the letter they imitate.
LEET_UPPER = str.maketrans(
    {"0": "O", "1": "I", "3": "E", "4": "A", "5": "S", "7": "T", "@": "A", "$": "S"}
)
LEET_LOWER = str.maketrans(
    {"0": "o", "1": "i", "3": "e", "4": "a", "5": "s", "7": "t", "@": "a", "$": "s"}
)


def fold_unicode(text: str) -> str:
    """NFKD turns full-width letters into ASCII and splits accents off; drop the accents.

    Zero-width characters are format characters (category Cf) and are removed too.
    Known miss: look-alike letters from other alphabets (Cyrillic 'о' for 'o') are untouched.
    """
    decomposed = unicodedata.normalize("NFKD", text)
    return "".join(
        c for c in decomposed if not unicodedata.combining(c) and unicodedata.category(c) != "Cf"
    )


def squash(text: str, *, leet: bool = False) -> str:
    """UPPERCASE, optionally un-leet, then keep only A-Z and 0-9.

    "C-0 p.P e R" with leet=True -> "COPPER". Spacing and punctuation tricks vanish.
    """
    t = fold_unicode(text).upper()
    if leet:
        t = t.translate(LEET_UPPER)
    return re.sub(r"[^A-Z0-9]", "", t)
