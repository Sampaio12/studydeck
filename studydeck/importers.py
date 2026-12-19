"""Import/export: Markdown Q&A, CSV, JSON and Anki-style TSV.

Markdown format (one card per block):

    ## What is the capital of France?
    Paris
    Tags: geography, europe

    ## 2 + 2 = ?
    4

CSV columns: front, back, tags (tags separated by ';').
TSV (Anki): front<TAB>back<TAB>tag1 tag2
"""
from __future__ import annotations

import csv
import io
import json
import re

from .models import Card, Deck

_MD_HEAD = re.compile(r"^##\s+(.*\S)\s*$")
_MD_TAGS = re.compile(r"^Tags?:\s*(.+)$", re.IGNORECASE)


def _split_tags(raw: str, sep: str = ",") -> tuple[str, ...]:
    return tuple(t.strip() for t in raw.split(sep) if t.strip())


def import_markdown(text: str) -> list[Card]:
    cards: list[Card] = []
    front: str | None = None
    body: list[str] = []
    tags: tuple[str, ...] = ()

    def flush() -> None:
        if front is not None:
            back = "\n".join(body).strip()
            if not back:
                raise ValueError(f"card {front!r} has an empty answer")
            cards.append(Card(front=front, back=back, tags=tags))

    for line in text.splitlines():
        m = _MD_HEAD.match(line)
        if m:
            flush()
            front, body, tags = m.group(1), [], ()
            continue
        if front is None:
            continue
        tm = _MD_TAGS.match(line.strip())
        if tm:
            tags = _split_tags(tm.group(1))
        else:
            body.append(line)
    flush()
    if not cards:
        raise ValueError("no cards found: expected '## question' blocks")
    return cards


def import_csv(text: str) -> list[Card]:
    reader = csv.DictReader(io.StringIO(text))
    if reader.fieldnames is None or "front" not in reader.fieldnames or "back" not in reader.fieldnames:
        raise ValueError("CSV must have 'front' and 'back' columns")
    cards = []
    for row in reader:
        if not (row.get("front") or "").strip():
            continue
        cards.append(Card(front=row["front"], back=row["back"] or "",
                          tags=_split_tags(row.get("tags") or "", sep=";")))
    if not cards:
        raise ValueError("no cards found in CSV")
    return cards


def import_json(text: str) -> list[Card]:
    data = json.loads(text)
    if isinstance(data, dict):
        if "cards" not in data:
            raise ValueError("JSON object must contain a 'cards' list")
        data = data["cards"]
    if not isinstance(data, list):
        raise ValueError("JSON must be a list of cards or an object with 'cards'")
    return [Card.from_dict(item) for item in data]


def import_tsv(text: str) -> list[Card]:
    cards = []
    for line in text.splitlines():
        if not line.strip() or line.lstrip().startswith("#"):
            continue
        parts = line.split("\t")
        if len(parts) < 2:
            raise ValueError(f"TSV line needs at least front<TAB>back: {line!r}")
        tags = tuple(parts[2].split()) if len(parts) > 2 else ()
        cards.append(Card(front=parts[0], back=parts[1], tags=tags))
    if not cards:
        raise ValueError("no cards found in TSV")
    return cards


IMPORTERS = {"md": import_markdown, "markdown": import_markdown,
             "csv": import_csv, "json": import_json, "tsv": import_tsv}


def import_file(path: str) -> list[Card]:
    from pathlib import Path
    p = Path(path)
    if not p.is_file():
        raise ValueError(f"file not found: {path}")
    ext = p.suffix.lower().lstrip(".")
    if ext not in IMPORTERS:
        raise ValueError(f"unsupported format '.{ext}': use md, csv, json or tsv")
    return IMPORTERS[ext](p.read_text(encoding="utf-8"))


def export_tsv(deck: Deck) -> str:
    out = io.StringIO()
    for c in deck.cards:
        front = c.front.replace("\t", " ").replace("\n", " ")
        back = c.back.replace("\t", " ").replace("\n", "<br>")
        out.write(f"{front}\t{back}\t{' '.join(c.tags)}\n")
    return out.getvalue()


def export_json(deck: Deck) -> str:
    return json.dumps(deck.to_dict(), ensure_ascii=False, indent=2) + "\n"


def export_markdown(deck: Deck) -> str:
    blocks = []
    for c in deck.cards:
        block = f"## {c.front}\n{c.back}"
        if c.tags:
            block += f"\nTags: {', '.join(c.tags)}"
        blocks.append(block)
    return "\n\n".join(blocks) + "\n"
