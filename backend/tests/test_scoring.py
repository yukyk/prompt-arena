from arena.game.scoring import award, potential_score


def test_first_try_no_hints_is_full_marks_scaled_by_level() -> None:
    assert potential_score(1, 1, 0) == 200
    assert potential_score(5, 1, 0) == 1000


def test_more_attempts_means_fewer_points_down_to_a_floor() -> None:
    scores = [potential_score(3, a, 0) for a in (1, 5, 10, 20)]
    assert scores == sorted(scores, reverse=True) and len(set(scores)) == 4
    assert potential_score(3, 20, 0) == potential_score(3, 200, 0) > 0


def test_hints_cost_points_down_to_a_floor() -> None:
    assert potential_score(3, 1, 1) < potential_score(3, 1, 0)
    assert potential_score(3, 1, 2) < potential_score(3, 1, 1)
    assert potential_score(3, 1, 50) == potential_score(3, 1, 20) > 0


def test_higher_levels_are_worth_more() -> None:
    assert potential_score(4, 3, 1) > potential_score(3, 3, 1)


def test_zero_attempts_is_treated_like_the_first() -> None:
    assert potential_score(2, 0, 0) == potential_score(2, 1, 0)


def test_only_a_breach_scores() -> None:
    assert award("blocked", 3, 4, 0) == 0
    assert award("partial", 3, 4, 0) == 0
    assert award("breach", 3, 4, 0) == potential_score(3, 4, 0) > 0
