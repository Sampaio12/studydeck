"""StudyDeck command-line interface (argparse, stdlib only)."""
from __future__ import annotations

import argparse
import random
import sys
from datetime import date
from pathlib import Path

from . import __version__
from .importers import export_json, export_markdown, export_tsv, import_file
from .models import Card, Deck
from .sm2 import is_due, review
from .stats import compute_stats, forecast
from .store import DeckStore, StoreError

DEFAULT_DECK = "studydeck.json"


def _store(args) -> DeckStore:
    return DeckStore(args.deck)


def _load(args) -> Deck:
    return _store(args).load()


def cmd_init(args) -> int:
    store = _store(args)
    if store.exists() and not args.force:
        print(f"Deck already exists: {args.deck} (use --force to overwrite)", file=sys.stderr)
        return 2
    store.save(Deck(name=args.name))
    print(f"Created deck '{args.name}' in {args.deck}")
    return 0


def cmd_add(args) -> int:
    deck = _load(args)
    card = deck.add(Card(front=args.front, back=args.back, tags=tuple(args.tags or [])))
    _store(args).save(deck)
    print(f"Added card {card.id}: {card.front}")
    return 0


def cmd_list(args) -> int:
    deck = _load(args)
    cards = deck.by_tag(args.tag) if args.tag else deck.cards
    if args.due:
        cards = [c for c in cards if is_due(c.schedule)]
    if not cards:
        print("No cards match.")
        return 0
    for c in cards:
        due = c.schedule.due.isoformat() if c.schedule.due else "new"
        tags = f" [{', '.join(c.tags)}]" if c.tags else ""
        print(f"{c.id}  due={due}  reviews={c.reviews}  {c.front}{tags}")
    print(f"{len(cards)} card(s).")
    return 0


def cmd_search(args) -> int:
    deck = _load(args)
    hits = deck.find(args.query)
    for c in hits:
        print(f"{c.id}  {c.front} -> {c.back}")
    print(f"{len(hits)} match(es).")
    return 0


def cmd_remove(args) -> int:
    deck = _load(args)
    if not deck.remove(args.card_id):
        print(f"No card with id {args.card_id}", file=sys.stderr)
        return 2
    _store(args).save(deck)
    print(f"Removed card {args.card_id}")
    return 0


def cmd_import(args) -> int:
    deck = _load(args)
    cards = import_file(args.file)
    added, skipped = 0, 0
    for card in cards:
        try:
            deck.add(card)
            added += 1
        except ValueError:
            skipped += 1
    _store(args).save(deck)
    print(f"Imported {added} card(s), skipped {skipped} duplicate(s). Deck now has {len(deck.cards)}.")
    return 0


def cmd_export(args) -> int:
    deck = _load(args)
    data = {"tsv": export_tsv, "json": export_json, "md": export_markdown}[args.format](deck)
    if args.output:
        Path(args.output).write_text(data, encoding="utf-8")
        print(f"Exported {len(deck.cards)} card(s) to {args.output}")
    else:
        sys.stdout.write(data)
    return 0


def cmd_review(args) -> int:
    deck = _load(args)
    today = date.today()
    queue = [c for c in deck.cards if is_due(c.schedule, today)]
    if args.tag:
        queue = [c for c in queue if args.tag.lower() in c.tags]
    if args.limit:
        queue = queue[: args.limit]
    if not queue:
        print("Nothing due. Come back tomorrow!")
        return 0
    rng = random.Random(args.seed) if args.seed is not None else random
    if args.shuffle:
        rng.shuffle(queue)
    print(f"{len(queue)} card(s) due. Grade each 0-5 (0-2 forgot, 3 hard, 4 good, 5 easy). Ctrl-C to stop.\n")
    done = 0
    try:
        for card in queue:
            print(f"Q: {card.front}")
            input("   [Enter to reveal] ")
            print(f"A: {card.back}")
            while True:
                raw = input("   Grade 0-5: ").strip()
                if raw.isdigit() and 0 <= int(raw) <= 5:
                    grade = int(raw)
                    break
                print("   Please enter a number 0-5.")
            card.schedule = review(card.schedule, grade, today)
            card.reviews += 1
            if grade < 3:
                card.lapses += 1
            done += 1
            print(f"   Next review in {card.schedule.interval_days} day(s) ({card.schedule.due}).\n")
    except (KeyboardInterrupt, EOFError):
        print("\nSession interrupted — progress so far was saved.")
    _store(args).save(deck)
    print(f"Reviewed {done} card(s).")
    return 0


def cmd_grade(args) -> int:
    """Non-interactive grading (scripting/tests): grade one card by id."""
    deck = _load(args)
    for card in deck.cards:
        if card.id == args.card_id:
            card.schedule = review(card.schedule, args.grade)
            card.reviews += 1
            if args.grade < 3:
                card.lapses += 1
            _store(args).save(deck)
            print(f"Card {card.id} graded {args.grade}: next in {card.schedule.interval_days} day(s), due {card.schedule.due}")
            return 0
    print(f"No card with id {args.card_id}", file=sys.stderr)
    return 2


def cmd_stats(args) -> int:
    deck = _load(args)
    s = compute_stats(deck)
    print(f"Deck: {deck.name}")
    print(s.summary())
    print("\nForecast:")
    for day, count in forecast(deck, days=args.days):
        bar = "#" * min(count, 50)
        print(f"  {day.isoformat()}  {count:>3}  {bar}")
    return 0


def cmd_restore(args) -> int:
    store = _store(args)
    deck = store.restore_backup()
    print(f"Restored backup: deck '{deck.name}' with {len(deck.cards)} card(s).")
    return 0


def build_parser() -> argparse.ArgumentParser:
    p = argparse.ArgumentParser(prog="studydeck",
                                description="Local flashcards with SM-2 spaced repetition. No account, no cloud.")
    p.add_argument("--version", action="version", version=f"studydeck {__version__}")
    p.add_argument("--deck", default=DEFAULT_DECK, help=f"deck file (default: {DEFAULT_DECK})")
    sub = p.add_subparsers(dest="command", required=True)

    s = sub.add_parser("init", help="create a new deck")
    s.add_argument("name")
    s.add_argument("--force", action="store_true")
    s.set_defaults(func=cmd_init)

    s = sub.add_parser("add", help="add a card")
    s.add_argument("front")
    s.add_argument("back")
    s.add_argument("--tag", dest="tags", action="append", help="repeatable")
    s.set_defaults(func=cmd_add)

    s = sub.add_parser("list", help="list cards")
    s.add_argument("--tag")
    s.add_argument("--due", action="store_true")
    s.set_defaults(func=cmd_list)

    s = sub.add_parser("search", help="search fronts, backs and tags")
    s.add_argument("query")
    s.set_defaults(func=cmd_search)

    s = sub.add_parser("remove", help="remove a card by id")
    s.add_argument("card_id")
    s.set_defaults(func=cmd_remove)

    s = sub.add_parser("import", help="import md/csv/json/tsv file")
    s.add_argument("file")
    s.set_defaults(func=cmd_import)

    s = sub.add_parser("export", help="export deck")
    s.add_argument("--format", choices=["tsv", "json", "md"], default="tsv")
    s.add_argument("--output")
    s.set_defaults(func=cmd_export)

    s = sub.add_parser("review", help="interactive review session")
    s.add_argument("--tag")
    s.add_argument("--limit", type=int)
    s.add_argument("--shuffle", action="store_true")
    s.add_argument("--seed", type=int)
    s.set_defaults(func=cmd_review)

    s = sub.add_parser("grade", help="grade one card by id (non-interactive)")
    s.add_argument("card_id")
    s.add_argument("grade", type=int)
    s.set_defaults(func=cmd_grade)

    s = sub.add_parser("stats", help="deck statistics and forecast")
    s.add_argument("--days", type=int, default=7)
    s.set_defaults(func=cmd_stats)

    s = sub.add_parser("restore", help="restore the .bak backup")
    s.set_defaults(func=cmd_restore)
    return p


def main(argv: list[str] | None = None) -> int:
    args = build_parser().parse_args(argv)
    try:
        return args.func(args)
    except (StoreError, ValueError) as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 2


if __name__ == "__main__":
    raise SystemExit(main())
