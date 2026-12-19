from datetime import date, timedelta

import pytest

from studydeck.importers import (export_markdown, export_tsv, import_csv,
                                  import_json, import_markdown, import_tsv)
from studydeck.models import Card, Deck
from studydeck.sm2 import Schedule
from studydeck.stats import compute_stats, forecast

TODAY = date(2026, 12, 19)
MD = """# My deck title (ignored)

## Capital of France?
Paris
Tags: geography, europe

## 2 + 2 = ?
4
"""


def test_import_markdown():
    cards = import_markdown(MD)
    assert len(cards) == 2
    assert cards[0].back == "Paris" and cards[0].tags == ("europe", "geography")
    assert cards[1].tags == ()


def test_import_markdown_empty_answer_rejected():
    with pytest.raises(ValueError):
        import_markdown("## Lonely question\n")


def test_import_markdown_no_cards():
    with pytest.raises(ValueError):
        import_markdown("just prose, no headings")


def test_import_csv_and_bad_csv():
    cards = import_csv("front,back,tags\nQ1,A1,python;basics\nQ2,A2,\n")
    assert len(cards) == 2 and cards[0].tags == ("basics", "python")
    with pytest.raises(ValueError):
        import_csv("question,answer\nQ,A\n")


def test_import_json_forms():
    cards = import_json('[{"front": "q", "back": "a"}]')
    assert cards[0].front == "q"
    cards = import_json('{"cards": [{"front": "q2", "back": "a2"}]}')
    assert cards[0].front == "q2"
    with pytest.raises(ValueError):
        import_json('{"nope": 1}')


def test_import_tsv_skips_comments():
    cards = import_tsv("# comment\nQ\tA\ttag1 tag2\n")
    assert len(cards) == 1 and cards[0].tags == ("tag1", "tag2")
    with pytest.raises(ValueError):
        import_tsv("no-tab-line\n")


def test_export_roundtrip_tsv_and_markdown():
    deck = Deck(name="d")
    deck.add(Card(front="Q?", back="A.", tags=("x",)))
    assert import_tsv(export_tsv(deck))[0].front == "Q?"
    assert import_markdown(export_markdown(deck))[0].back == "A."


def _deck_with_history():
    deck = Deck(name="s")
    new = deck.add(Card(front="new", back="n"))
    learning = deck.add(Card(front="learn", back="l"))
    learning.schedule = Schedule(repetitions=1, interval_days=1, due=TODAY)
    learning.reviews = 1
    mature = deck.add(Card(front="mat", back="m"))
    mature.schedule = Schedule(repetitions=6, interval_days=45, due=TODAY + timedelta(days=45))
    mature.reviews = 6
    return deck, new, learning, mature


def test_stats_counts():
    deck, *_ = _deck_with_history()
    s = compute_stats(deck, TODAY)
    assert s.total == 3 and s.new_cards == 1 and s.learning == 1 and s.mature == 1
    assert s.due_today == 2 and s.total_reviews == 7


def test_stats_empty_deck():
    s = compute_stats(Deck(name="e"), TODAY)
    assert s.total == 0 and s.avg_ease == 0.0 and s.estimated_retention == 0.0


def test_forecast():
    deck, *_ = _deck_with_history()
    fc = forecast(deck, days=7, today=TODAY)
    assert fc[0] == (TODAY, 2)          # new + due today (overdue bucket)
    assert sum(c for _, c in fc) == 2   # mature card is 45 days out
    with pytest.raises(ValueError):
        forecast(deck, days=0, today=TODAY)
