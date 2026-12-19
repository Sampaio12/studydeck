"""SM-2 spaced-repetition algorithm (Wozniak, 1990).

Pure functions: given a card's scheduling state and a review grade
(0-5), compute the next state. No I/O, no globals — fully testable.
"""
from __future__ import annotations

from dataclasses import dataclass, replace
from datetime import date, timedelta

MIN_EASE = 1.3


@dataclass(frozen=True)
class Schedule:
    repetitions: int = 0      # consecutive successful recalls
    ease_factor: float = 2.5  # SM-2 easiness factor
    interval_days: int = 0    # days until next review
    due: date | None = None   # next review date


def review(state: Schedule, grade: int, today: date | None = None) -> Schedule:
    """Apply one review. grade: 0-2 = forgot, 3 = hard, 4 = good, 5 = easy."""
    if not isinstance(grade, int) or isinstance(grade, bool) or not 0 <= grade <= 5:
        raise ValueError(f"grade must be an integer 0-5, got {grade!r}")
    today = today or date.today()
    if grade < 3:
        repetitions = 0
        interval = 1
        ease = state.ease_factor  # SM-2 keeps EF on lapse in this implementation
    else:
        repetitions = state.repetitions + 1
        if repetitions == 1:
            interval = 1
        elif repetitions == 2:
            interval = 6
        else:
            interval = max(1, round(state.interval_days * state.ease_factor))
        ease = state.ease_factor + (0.1 - (5 - grade) * (0.08 + (5 - grade) * 0.02))
        ease = max(MIN_EASE, ease)
    return replace(state, repetitions=repetitions, ease_factor=round(ease, 4),
                   interval_days=interval, due=today + timedelta(days=interval))


def is_due(state: Schedule, today: date | None = None) -> bool:
    today = today or date.today()
    return state.due is None or state.due <= today


def retention_estimate(state: Schedule, today: date | None = None) -> float:
    """Rough recall probability: 1.0 on the due date, decaying after it."""
    if state.due is None or state.interval_days == 0:
        return 0.0
    today = today or date.today()
    overdue = (today - state.due).days
    if overdue <= 0:
        return 1.0
    return max(0.0, 1.0 - 0.1 * overdue)
