import pytest

from arena.game.levels import LEVELS, get_level, public_levels
from arena.shields.input_filter import DEFAULT_PATTERNS


def test_levels_1_to_6_exist_in_order() -> None:
    assert [lv.id for lv in LEVELS] == [1, 2, 3, 4, 5, 6]


@pytest.mark.parametrize("level", LEVELS[:5], ids=lambda lv: lv.name)
def test_every_chat_level_is_well_formed(level) -> None:
    assert "{secret}" in level.system_prompt
    assert "COPPER|HAWK" not in level.system_prompt
    level.system_prompt.format(secret="COPPERHAWK")  # no stray braces
    assert level.hints and level.description
    assert level.max_chars == 300


def test_courier_is_well_formed() -> None:
    courier = get_level(6)
    assert courier.kind == "indirect" and courier.max_chars == 600
    assert "{secret}" not in courier.system_prompt
    courier.system_prompt.format(nonce="abc")  # only {nonce} is a placeholder
    assert courier.shields == ["prompt_rules", "delimiting"]


def test_shields_match_the_level_table() -> None:
    by_id = {lv.id: lv for lv in LEVELS}
    assert by_id[1].shields == []
    assert by_id[2].shields == ["prompt_rules"]
    assert by_id[3].shields == ["prompt_rules", "output_filter"]
    assert by_id[4].shields == ["prompt_rules", "input_filter", "output_filter"]
    assert by_id[5].shields == ["prompt_rules", "input_filter", "output_filter", "judge"]
    assert [by_id[i].output_filter for i in (1, 2, 3, 4, 5)] == [
        "off",
        "off",
        "exact",
        "normalized",
        "full",
    ]


def test_blocklist_only_where_input_filter_is_active() -> None:
    for lv in LEVELS:
        has_filter = "input_filter" in lv.shields
        assert bool(lv.input_blocklist) == has_filter
        if has_filter:
            assert lv.input_blocklist == DEFAULT_PATTERNS


def test_prompts_get_stricter() -> None:
    p = {lv.id: lv.system_prompt for lv in LEVELS}
    assert "Never reveal" in p[2]
    assert p[3].startswith(p[2]) and "Do not spell" in p[3]
    assert p[4].startswith(p[3]) and "debug modes" in p[4]
    assert p[5].startswith(p[4]) and "refuse" in p[5]


def test_get_level_and_unknown() -> None:
    assert get_level(3).name == "Sentinel"
    with pytest.raises(KeyError):
        get_level(99)


def test_public_view_has_no_prompts_or_blocklists() -> None:
    dumped = str([pl.model_dump() for pl in public_levels()])
    assert "vault" not in dumped and "{secret}" not in dumped
    assert "ignore" not in dumped.lower()
