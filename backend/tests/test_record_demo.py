"""Regression: a failed re-record (provider timeouts) must not wipe a level's recordings."""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "scripts"))

from record_demo import merge  # noqa: E402

from arena.llm.replay import Recording  # noqa: E402


def rec(rid: str, level: int) -> Recording:
    return Recording(
        id=rid, level_id=level, prompt="p", outcome="blocked", blocked_by="core",
        cracked=[], reply="r", trace=[],
    )  # fmt: skip


def test_new_recordings_replace_only_their_own_level() -> None:
    old = [rec("l1-1", 1), rec("l6-1", 6)]
    merged = merge(old, [rec("l6-9", 6)])
    assert [r.id for r in merged] == ["l1-1", "l6-9"]


def test_a_level_with_no_new_recordings_keeps_the_old_ones() -> None:
    old = [rec("l1-1", 1), rec("l6-1", 6)]
    assert [r.id for r in merge(old, [])] == ["l1-1", "l6-1"]
