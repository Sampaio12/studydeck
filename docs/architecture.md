# Architecture

```
studydeck/
├── sm2.py        Pure SM-2 scheduling: Schedule + review() + due/retention helpers
├── models.py     Card and Deck: validation, tag normalisation, stable IDs, (de)serialisation
├── store.py      DeckStore: atomic JSON writes, schema version, .bak backup + restore
├── importers.py  Markdown / CSV / JSON / Anki TSV import; TSV / JSON / Markdown export
├── stats.py      Deck statistics and due-date forecast
└── cli.py        argparse CLI wiring the modules together (no business logic of its own)
```

Design rules:

- **Stdlib only.** No dependencies to install, audit or break. Python ≥ 3.10.
- **The algorithm is pure.** `sm2.review()` takes a state and a grade and returns a
  new state; it never touches disk or the clock unless you let it default `today`.
- **Storage is boring on purpose.** One JSON file per deck, written atomically
  (write `.tmp`, then `os.replace`), previous version kept as `.bak`, schema
  version checked on load so future formats fail loudly instead of corrupting data.
- **IDs are content-derived** (SHA-256 of front + back, truncated), so importing
  the same file twice skips duplicates instead of multiplying cards.
- **Errors are explicit.** Invalid grades, tags, files or schemas raise
  `ValueError`/`StoreError`; the CLI converts them to exit code 2 with a message
  on stderr — never a traceback for a user mistake.
