# StudyDeck

![StudyDeck — real terminal output](assets/banner.svg)

**Local flashcards with SM-2 spaced repetition. No account, no cloud, no
dependencies — just Python's standard library and one JSON file per deck.**

Spaced repetition is the most evidence-backed study technique there is, but the
popular tools want an account, a sync subscription, or a heavyweight desktop
app. StudyDeck is the opposite: a small, scriptable CLI you can run anywhere
Python 3.10+ runs, with decks you can read, diff, back up and version-control
because they are plain JSON.

## Who it is for

- Students preparing for exams, certifications (AWS, Cisco, CompTIA…) or language tests
- Developers memorising APIs, commands and concepts
- Teachers generating decks from Markdown notes
- Anyone who wants Anki-style scheduling without leaving the terminal

## Install

```bash
pip install .          # from this repository
# or simply run without installing:
python -m studydeck --help
```

No third-party packages are required at runtime.

## Quick start

```bash
studydeck init "Python Basics"
studydeck import examples/cards.md          # 5 ready-made cards
studydeck add "What is a tuple?" "An immutable sequence" --tag python
studydeck review                            # interactive session
studydeck stats                             # progress + 7-day forecast
```

## Real output

```text
$ studydeck import examples/cards.md
Imported 5 card(s), skipped 0 duplicate(s). Deck now has 5.

$ studydeck import examples/geography.csv
Imported 4 card(s), skipped 0 duplicate(s). Deck now has 9.

$ studydeck list
b506e0e2d6f1a94e  due=new  reviews=0  What does `len("abc")` return? [basics, python]
1c4172ada812c8be  due=new  reviews=0  What is the difference between a list and a tuple? [basics, python]
...
9 card(s).

$ studydeck stats
Deck: Python Basics
Cards: 9 | due today: 8 | new: 8 | learning: 1 | mature: 0 | reviews: 1 | lapses: 0 | avg ease: 2.50 | est. retention: 100%

Forecast:
  2026-12-19    8  ########
  2026-12-20    1  #
  2026-12-21    0
```

## Commands

| Command | What it does |
|---|---|
| `init <name>` | Create a deck file (refuses to overwrite without `--force`) |
| `add <front> <back> [--tag t]` | Add one card |
| `list [--tag t] [--due]` | List cards with due dates and review counts |
| `search <query>` | Search fronts, backs and tags |
| `remove <id>` | Remove a card by id |
| `import <file>` | Import `.md`, `.csv`, `.json` or `.tsv` (duplicates skipped) |
| `export [--format tsv\|json\|md] [--output f]` | Export the deck (TSV opens in Anki) |
| `review [--tag t] [--limit n] [--shuffle]` | Interactive review session |
| `grade <id> <0-5>` | Grade one card non-interactively (scripting/tests) |
| `stats [--days n]` | Counts, retention estimate and due forecast |
| `restore` | Restore the automatic `.bak` backup |

The deck file defaults to `studydeck.json`; select another with `--deck path`.

## How scheduling works (SM-2)

Each review is graded 0–5. Grades 0–2 mean "forgot": the card resets and comes
back tomorrow. Grades 3–5 grow the interval — 1 day, then 6 days, then
`interval × ease factor` — while the ease factor adapts to how hard the card
feels, never dropping below 1.3. See `studydeck/sm2.py` (pure functions, fully
unit-tested) and [docs/architecture.md](docs/architecture.md).

## Card formats

**Markdown** — one `## question` block per card, optional `Tags:` line
(see `examples/cards.md`). **CSV** — `front,back,tags` columns, tags separated
by `;` (see `examples/geography.csv`). **JSON** — a list of card objects or
`{"cards": [...]}`. **TSV** — Anki-style `front<TAB>back<TAB>tags`.

## Backup & safety

Every save keeps the previous version as `<deck>.json.bak` and writes
atomically, so a crash mid-save cannot corrupt a deck. `studydeck restore`
brings the backup back. The file format is versioned; an unknown schema fails
loudly instead of guessing.

## Tests

```bash
pip install pytest
python -m pytest        # 46 tests
```

Full test matrix with expected/obtained results: [TESTES.md](TESTES.md).

## Contributing

Issues and PRs are welcome. Please keep the stdlib-only rule, add tests for new
behaviour, and run the full suite before opening a PR.

## License

MIT — © 2026 Marcelo Sampaio Rego. See [LICENSE](LICENSE).

---

**Versão em português:** o StudyDeck é um programa de flashcards 100% local com
repetição espaçada (algoritmo SM-2): sem conta, sem nuvem e sem dependências.
Crie baralhos, importe perguntas de arquivos Markdown/CSV/JSON/TSV, revise no
terminal e acompanhe estatísticas e previsão de revisões. Instalação e uso
iguais aos exemplos acima.
