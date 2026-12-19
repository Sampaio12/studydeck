"""Card and Deck data models with validation and (de)serialisation."""
from __future__ import annotations

import hashlib
import re
from dataclasses import dataclass, field
from datetime import date

from .sm2 import Schedule

_TAG_RE = re.compile(r"^[a-z0-9][a-z0-9_-]*$")


def normalise_tag(tag: str) -> str:
    t = tag.strip().lower()
    if not _TAG_RE.match(t):
        raise ValueError(f"invalid tag {tag!r}: use letters, digits, '-' or '_'")
    return t


def card_id(front: str, back: str) -> str:
    return hashlib.sha256(f"{front}\x00{back}".encode("utf-8")).hexdigest()[:16]


@dataclass
class Card:
    front: str
    back: str
    tags: tuple[str, ...] = ()
    schedule: Schedule = field(default_factory=Schedule)
    reviews: int = 0
    lapses: int = 0
    id: str = ""

    def __post_init__(self) -> None:
        if not self.front or not self.front.strip():
            raise ValueError("card front must not be empty")
        if not self.back or not self.back.strip():
            raise ValueError("card back must not be empty")
        self.front = self.front.strip()
        self.back = self.back.strip()
        self.tags = tuple(sorted({normalise_tag(t) for t in self.tags}))
        if not self.id:
            self.id = card_id(self.front, self.back)

    def to_dict(self) -> dict:
        s = self.schedule
        return {"id": self.id, "front": self.front, "back": self.back,
                "tags": list(self.tags), "reviews": self.reviews,
                "lapses": self.lapses,
                "schedule": {"repetitions": s.repetitions,
                             "ease_factor": s.ease_factor,
                             "interval_days": s.interval_days,
                             "due": s.due.isoformat() if s.due else None}}

    @classmethod
    def from_dict(cls, d: dict) -> "Card":
        if not isinstance(d, dict):
            raise ValueError("card record must be an object")
        sd = d.get("schedule") or {}
        due = sd.get("due")
        schedule = Schedule(repetitions=int(sd.get("repetitions", 0)),
                            ease_factor=float(sd.get("ease_factor", 2.5)),
                            interval_days=int(sd.get("interval_days", 0)),
                            due=date.fromisoformat(due) if due else None)
        return cls(front=str(d.get("front", "")), back=str(d.get("back", "")),
                   tags=tuple(d.get("tags") or []), schedule=schedule,
                   reviews=int(d.get("reviews", 0)), lapses=int(d.get("lapses", 0)),
                   id=str(d.get("id", "")))


@dataclass
class Deck:
    name: str
    cards: list[Card] = field(default_factory=list)

    def __post_init__(self) -> None:
        if not self.name or not self.name.strip():
            raise ValueError("deck name must not be empty")
        self.name = self.name.strip()

    def add(self, card: Card) -> Card:
        if any(c.id == card.id for c in self.cards):
            raise ValueError(f"duplicate card id {card.id} (same front/back)")
        self.cards.append(card)
        return card

    def remove(self, cid: str) -> bool:
        before = len(self.cards)
        self.cards = [c for c in self.cards if c.id != cid]
        return len(self.cards) != before

    def find(self, query: str) -> list[Card]:
        q = query.lower()
        return [c for c in self.cards
                if q in c.front.lower() or q in c.back.lower()
                or any(q in t for t in c.tags)]

    def by_tag(self, tag: str) -> list[Card]:
        t = normalise_tag(tag)
        return [c for c in self.cards if t in c.tags]

    def to_dict(self) -> dict:
        return {"name": self.name, "cards": [c.to_dict() for c in self.cards]}

    @classmethod
    def from_dict(cls, d: dict) -> "Deck":
        if not isinstance(d, dict) or "name" not in d:
            raise ValueError("deck record must be an object with a name")
        deck = cls(name=str(d["name"]))
        for raw in d.get("cards") or []:
            deck.add(Card.from_dict(raw))
        return deck
