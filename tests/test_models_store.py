import json

import pytest

from studydeck.models import Card, Deck, normalise_tag
from studydeck.store import DeckStore, StoreError


def test_card_trims_and_normalises_tags():
    c = Card(front="  Q  ", back=" A ", tags=("Python", "python", "Basics"))
    assert c.front == "Q" and c.tags == ("basics", "python") and len(c.id) == 16


@pytest.mark.parametrize("front,back", [("", "a"), ("   ", "a"), ("q", ""), ("q", "  ")])
def test_card_empty_sides_rejected(front, back):
    with pytest.raises(ValueError):
        Card(front=front, back=back)


@pytest.mark.parametrize("tag", ["", "has space", "tag!", "çedilla"])
def test_invalid_tag_rejected(tag):
    with pytest.raises(ValueError):
        normalise_tag(tag)


def test_duplicate_card_rejected_in_deck():
    d = Deck(name="x")
    d.add(Card(front="q", back="a"))
    with pytest.raises(ValueError):
        d.add(Card(front="q", back="a"))


def test_deck_find_and_by_tag():
    d = Deck(name="geo")
    d.add(Card(front="Capital of France?", back="Paris", tags=("geography",)))
    d.add(Card(front="Capital of Spain?", back="Madrid", tags=("geography",)))
    assert len(d.find("capital")) == 2
    assert len(d.find("paris")) == 1
    assert len(d.by_tag("Geography")) == 2
    assert d.find("zzz") == []


def test_card_roundtrip_dict():
    c = Card(front="q", back="a", tags=("t1",))
    assert Card.from_dict(c.to_dict()).to_dict() == c.to_dict()


def test_store_roundtrip_and_backup(tmp_path):
    store = DeckStore(tmp_path / "deck.json")
    deck = Deck(name="demo")
    deck.add(Card(front="q", back="a"))
    store.save(deck)
    assert store.load().cards[0].front == "q"
    deck.add(Card(front="q2", back="a2"))
    store.save(deck)  # creates .bak with the 1-card version
    assert store.backup_path().is_file()
    restored = store.restore_backup()
    assert len(restored.cards) == 1


def test_store_missing_file(tmp_path):
    with pytest.raises(StoreError):
        DeckStore(tmp_path / "nope.json").load()


def test_store_corrupt_json(tmp_path):
    p = tmp_path / "bad.json"
    p.write_text("{not json", encoding="utf-8")
    with pytest.raises(StoreError):
        DeckStore(p).load()


def test_store_wrong_schema(tmp_path):
    p = tmp_path / "v99.json"
    p.write_text(json.dumps({"schema": 99, "deck": {"name": "x", "cards": []}}), encoding="utf-8")
    with pytest.raises(StoreError):
        DeckStore(p).load()


def test_remove_card():
    d = Deck(name="x")
    c = d.add(Card(front="q", back="a"))
    assert d.remove(c.id) is True
    assert d.remove(c.id) is False
