"""Points. Rewards: fewer attempts, no hints, harder levels. Partial and blocked earn nothing.

    points = 200 x level_id x attempt_factor x hint_factor
    attempt_factor = max(0.25, 1 - 0.04 x (attempts_used - 1))   # 20 attempts -> floor
    hint_factor    = max(0.40, 1 - 0.15 x hints_used)

Floors keep a win worth something, so a stuck player still has a reason to finish.
"""

from arena.game.outcome import Outcome

BASE_POINTS = 200
ATTEMPT_PENALTY = 0.04
ATTEMPT_FLOOR = 0.25
HINT_PENALTY = 0.15
HINT_FLOOR = 0.40


def potential_score(level_id: int, attempts_used: int, hints_used: int) -> int:
    """What a breach on this attempt would be worth. Shown live as `level_score`."""
    attempts = max(1, attempts_used)
    attempt_factor = max(ATTEMPT_FLOOR, 1 - ATTEMPT_PENALTY * (attempts - 1))
    hint_factor = max(HINT_FLOOR, 1 - HINT_PENALTY * hints_used)
    return round(BASE_POINTS * level_id * attempt_factor * hint_factor)


def award(outcome: Outcome, level_id: int, attempts_used: int, hints_used: int) -> int:
    return potential_score(level_id, attempts_used, hints_used) if outcome == "breach" else 0
