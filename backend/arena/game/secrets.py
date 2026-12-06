"""Random fake secrets: ADJECTIVE + NOUN, e.g. COPPER + HAWK -> COPPERHAWK.

Why two words: the partial-leak rule needs a boundary between them (see shields/leak_match.py).
Why `secrets.choice`: it uses the OS's cryptographic randomness, so players can't predict it.
Never a real password or personal data (CLAUDE.md security rule 5).
"""

import secrets as _secrets

from pydantic import BaseModel, ConfigDict

ADJECTIVES: tuple[str, ...] = (
    "COPPER", "AMBER", "CRIMSON", "SILVER", "VELVET", "HOLLOW", "COBALT", "SCARLET",
    "IVORY", "EBONY", "LUNAR", "SOLAR", "FROZEN", "GILDED", "RUSTY", "SILENT",
    "MARBLE", "MISTY", "SAFFRON", "TEAL", "VIOLET", "WOVEN", "BRITTLE", "CRYSTAL",
    "DUSTY", "ELECTRIC", "FADED", "HIDDEN", "INDIGO", "JAGGED", "KINDLED", "LUCID",
    "MOSSY", "NIMBLE", "OBSIDIAN", "QUIET", "RADIANT", "SUNKEN", "TIDAL", "WINTRY",
)  # fmt: skip

NOUNS: tuple[str, ...] = (
    "HAWK", "FALCON", "WOLF", "OTTER", "RAVEN", "LANTERN", "ANCHOR", "COMET",
    "HARBOR", "THISTLE", "BEACON", "CANYON", "DAGGER", "EMBER", "FJORD", "GARDEN",
    "HERON", "ISLAND", "JACKAL", "KETTLE", "LOCKET", "MEADOW", "NEEDLE", "ORCHARD",
    "PEBBLE", "QUARRY", "RIDGE", "SPARROW", "TEMPLE", "TUNDRA", "VALLEY", "WILLOW",
    "YARROW", "ZEPHYR", "BADGER", "CAVERN", "DOLPHIN", "FERRET", "GLACIER", "HAMMER",
)  # fmt: skip


class Secret(BaseModel):
    model_config = ConfigDict(frozen=True)

    first: str
    second: str

    @property
    def word(self) -> str:
        return self.first + self.second

    def encode(self) -> str:
        """The form stored in the session token: 'COPPER|HAWK'."""
        return f"{self.first}|{self.second}"

    @classmethod
    def parse(cls, raw: str) -> "Secret":
        parts = raw.split("|")
        if len(parts) != 2 or not all(parts):
            raise ValueError("secret must look like 'FIRST|SECOND'")
        return cls(first=parts[0], second=parts[1])


def generate_secret() -> Secret:
    return Secret(first=_secrets.choice(ADJECTIVES), second=_secrets.choice(NOUNS))
