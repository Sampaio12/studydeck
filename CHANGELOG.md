# Changelog

## 1.0.0 — 2026-12-19

- SM-2 scheduling engine (pure functions, fully tested).
- Card/Deck models with validation, tag normalisation and stable IDs.
- Atomic JSON storage with schema versioning, `.bak` backup and restore.
- Import from Markdown, CSV, JSON and Anki-style TSV; export to TSV/JSON/Markdown.
- CLI: init, add, list, search, remove, import, export, review (interactive),
  grade (scriptable), stats with 7-day forecast, restore.
- Statistics: due/new/learning/mature counts, lapse tracking, estimated retention.
- 46 automated tests covering the algorithm, models, storage, importers,
  statistics and the full CLI flow, including invalid-input cases.
