from datetime import date, timedelta

import pytest

from studydeck.sm2 import MIN_EASE, Schedule, is_due, retention_estimate, review

TODAY = date(2026, 12, 19)


def test_first_good_review_interval_1():
    s = review(Schedule(), 4, TODAY)
    assert s.repetitions == 1 and s.interval_days == 1 and s.due == TODAY + timedelta(days=1)


def test_second_good_review_interval_6():
    s = review(review(Schedule(), 4, TODAY), 4, TODAY)
    assert s.repetitions == 2 and s.interval_days == 6


def test_third_review_uses_ease_factor():
    s = Schedule(repetitions=2, ease_factor=2.5, interval_days=6)
    out = review(s, 4, TODAY)
    assert out.interval_days == 15  # round(6 * 2.5)


def test_lapse_resets_repetitions():
    s = Schedule(repetitions=5, ease_factor=2.5, interval_days=40)
    out = review(s, 1, TODAY)
    assert out.repetitions == 0 and out.interval_days == 1


def test_grade_5_raises_ease_grade_3_lowers():
    base = Schedule(repetitions=3, interval_days=10, ease_factor=2.5)
    assert review(base, 5, TODAY).ease_factor > 2.5
    assert review(base, 3, TODAY).ease_factor < 2.5


def test_ease_never_below_minimum():
    s = Schedule(repetitions=3, interval_days=10, ease_factor=1.35)
    for _ in range(5):
        s = review(s, 3, TODAY)
    assert s.ease_factor >= MIN_EASE


@pytest.mark.parametrize("bad", [-1, 6, 2.5, "4", None, True])
def test_invalid_grade_rejected(bad):
    with pytest.raises(ValueError):
        review(Schedule(), bad, TODAY)  # type: ignore[arg-type]


def test_is_due_new_and_overdue_and_future():
    assert is_due(Schedule(), TODAY)
    assert is_due(Schedule(due=TODAY - timedelta(days=3)), TODAY)
    assert not is_due(Schedule(due=TODAY + timedelta(days=1)), TODAY)


def test_retention_decays_after_due():
    s = Schedule(interval_days=10, due=TODAY)
    assert retention_estimate(s, TODAY) == 1.0
    assert retention_estimate(s, TODAY + timedelta(days=5)) == pytest.approx(0.5)
    assert retention_estimate(Schedule(), TODAY) == 0.0
