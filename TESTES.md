# Test matrix — StudyDeck 1.0.0

Runner: `python -m pytest` (Python 3.12, pytest in an isolated venv).
Result on 2026-12-19: **46 passed, 0 failed** (first run: 45 passed / 1 failed —
T-31 exposed that `import_json` silently accepted an object without `cards`;
the importer was fixed to raise `ValueError` and the suite re-ran green).

| ID | Feature | Expected | Procedure | Obtained | Status |
|---|---|---|---|---|---|
| T-01 | SM-2 first good review | interval 1 day, repetitions 1 | `review(Schedule(), 4)` | as expected | PASSOU |
| T-02 | SM-2 second review | interval 6 days | two grade-4 reviews | as expected | PASSOU |
| T-03 | SM-2 later review | interval = round(prev × ease) = 15 | grade 4 on interval 6, ease 2.5 | 15 | PASSOU |
| T-04 | SM-2 lapse | repetitions reset, interval 1 | grade 1 after 5 reps | as expected | PASSOU |
| T-05 | Ease adaptation | grade 5 raises EF, grade 3 lowers | compare EF after reviews | as expected | PASSOU |
| T-06 | Ease floor | EF never below 1.3 | repeated grade 3 | EF ≥ 1.3 | PASSOU |
| T-07 | Invalid grades | ValueError for -1, 6, 2.5, "4", None, True | parametrised review calls | ValueError ×6 | PASSOU |
| T-08 | Due logic | new/overdue due; future not due | `is_due` on 3 states | as expected | PASSOU |
| T-09 | Retention estimate | 1.0 on due date, decays after, 0 for new | `retention_estimate` | 1.0 / 0.5 / 0.0 | PASSOU |
| T-10 | Card validation | empty/blank front or back rejected | parametrised Card() | ValueError ×4 | PASSOU |
| T-11 | Tag normalisation | lowercase, deduped, sorted | Card with mixed tags | ("basics","python") | PASSOU |
| T-12 | Invalid tags | spaces/symbols/non-ASCII rejected | parametrised `normalise_tag` | ValueError ×4 | PASSOU |
| T-13 | Duplicate card | same front+back rejected in a deck | add twice | ValueError | PASSOU |
| T-14 | Search/by_tag | front, back and tag matches | deck.find / by_tag | 2 / 1 / 2 hits | PASSOU |
| T-15 | Card serialisation | dict round-trip identical | to_dict → from_dict → to_dict | identical | PASSOU |
| T-16 | Store round-trip | save then load preserves cards | DeckStore on tmp file | preserved | PASSOU |
| T-17 | Backup + restore | second save creates .bak; restore returns previous version | save ×2, restore_backup | 1-card version restored | PASSOU |
| T-18 | Missing deck file | StoreError, no traceback | load nonexistent path | StoreError | PASSOU |
| T-19 | Corrupt JSON | StoreError | write "{not json", load | StoreError | PASSOU |
| T-20 | Wrong schema | StoreError | schema 99 file | StoreError | PASSOU |
| T-21 | Remove card | True first time, False when absent | deck.remove twice | True/False | PASSOU |
| T-22 | Markdown import | 2 cards, tags parsed | import examples format | as expected | PASSOU |
| T-23 | Markdown empty answer | ValueError | card with no answer | ValueError | PASSOU |
| T-24 | Markdown no cards | ValueError | prose only | ValueError | PASSOU |
| T-25 | CSV import | 2 cards, `;` tags split | import_csv | as expected | PASSOU |
| T-26 | CSV wrong header | ValueError | question,answer header | ValueError | PASSOU |
| T-27 | JSON import forms | list and {"cards": [...]} accepted | import_json ×2 | as expected | PASSOU |
| T-28 | TSV import | comments skipped, space tags split | import_tsv | 1 card, 2 tags | PASSOU |
| T-29 | TSV malformed line | ValueError | line without TAB | ValueError | PASSOU |
| T-30 | Export round-trip | TSV and Markdown re-import to same cards | export → import | fronts/backs match | PASSOU |
| T-31 | JSON object without cards | ValueError (regression) | import_json('{"nope": 1}') | ValueError after fix | PASSOU |
| T-32 | Stats counts | new/learning/mature/due/reviews correct | deck with 3 staged cards | 1/1/1/2/7 | PASSOU |
| T-33 | Stats empty deck | zeros, no division error | compute_stats on empty | zeros | PASSOU |
| T-34 | Forecast | overdue bucketed today; days=0 rejected | forecast 7 days | (today, 2); ValueError | PASSOU |
| T-35 | CLI init/add/list/search | full flow, init refuses overwrite (exit 2) | main() calls + captured output | as expected | PASSOU |
| T-36 | CLI import/export | import adds; re-import skips duplicates; TSV export written | main() + tmp files | as expected | PASSOU |
| T-37 | CLI grade/stats | grade updates schedule; unknown id exits 2; stats shows forecast | main() calls | as expected | PASSOU |
| T-38 | CLI remove/missing deck | list on missing deck exits 2; remove works once | main() calls | as expected | PASSOU |
| T-39 | CLI review empty | "Nothing due" and exit 0 | main() on empty deck | as expected | PASSOU |
| T-40 | End-to-end demo (manual) | init → import 9 cards → list → grade → stats → export → interactive review | real terminal run 2026-12-19 | all outputs as documented in README | PASSOU |

Security pass: no secrets, no network, no shell execution; all inputs validated
(grades, tags, file formats, schema); deck paths are user-supplied local files.
