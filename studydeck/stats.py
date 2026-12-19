"""Deck statistics: due counts, mastery, retention, forecast."""
from __future__ import annotations

from dataclasses import dataclass
from datetime import date, timedelta

from .models import Deck
from .sm2 import is_due, retention_estimate


@dataclass
class DeckStats:
    total: int
    due_today: int
    new_cards: int
    learning: int     # repetitions 1-2
    mature: int       # interval >= 21 days
    total_reviews: int
    total_lapses: int
    avg_ease: float
    estimated_retention: float  # mean over reviewed cards, 0.0 if none

    def summary(self) -> str:
        return (f"Cards: {self.total} | due today: {self.due_today} | "
                f"new: {self.new_cards} | learning: {self.learning} | "
                f"mature: {self.mature} | reviews: {self.total_reviews} | "
                f"lapses: {self.total_lapses} | avg ease: {self.avg_ease:.2f} | "
                f"est. retention: {self.estimated_retention:.0%}")


def compute_stats(deck: Deck, today: date | None = None) -> DeckStats:
    today = today or date.today()
    cards = deck.cards
    reviewed = [c for c in cards if c.reviews > 0]
    retention = (sum(retention_estimate(c.schedule, today) for c in reviewed) / len(reviewed)
                 if reviewed else 0.0)
    return DeckStats(
        total=len(cards),
        due_today=sum(1 for c in cards if is_due(c.schedule, today)),
        new_cards=sum(1 for c in cards if c.reviews == 0),
        learning=sum(1 for c in cards if 1 <= c.schedule.repetitions <= 2),
        mature=sum(1 for c in cards if c.schedule.interval_days >= 21),
        total_reviews=sum(c.reviews for c in cards),
        total_lapses=sum(c.lapses for c in cards),
        avg_ease=(sum(c.schedule.ease_factor for c in cards) / len(cards)) if cards else 0.0,
        estimated_retention=round(retention, 4),
    )


def forecast(deck: Deck, days: int = 7, today: date | None = None) -> list[tuple[date, int]]:
    """How many cards fall due on each of the next `days` days (incl. overdue today)."""
    if days < 1:
        raise ValueError("days must be >= 1")
    today = today or date.today()
    result: list[tuple[date, int]] = []
    for offset in range(days):
        day = today + timedelta(days=offset)
        if offset == 0:
            count = sum(1 for c in deck.cards if c.schedule.due is None or c.schedule.due <= day)
        else:
            count = sum(1 for c in deck.cards if c.schedule.due == day)
        result.append((day, count))
    return result
