import json

import pytest

from studydeck.cli import main


@pytest.fixture()
def deck_path(tmp_path):
    return str(tmp_path / "deck.json")


def run(deck_path, *argv):
    return main(["--deck", deck_path, *argv])


def test_full_flow(deck_path, capsys):
    assert run(deck_path, "init", "Python") == 0
    assert run(deck_path, "init", "Again") == 2  # refuses overwrite
    assert run(deck_path, "add", "What is a list?", "A mutable sequence", "--tag", "python") == 0
    assert run(deck_path, "add", "What is a tuple?", "An immutable sequence", "--tag", "python") == 0
    assert run(deck_path, "list") == 0
    out = capsys.readouterr().out
    assert "What is a list?" in out and "2 card(s)" in out
    assert run(deck_path, "search", "tuple") == 0
    assert "1 match(es)" in capsys.readouterr().out


def test_import_and_export(deck_path, tmp_path, capsys):
    run(deck_path, "init", "Geo")
    src = tmp_path / "cards.md"
    src.write_text("## Capital of France?\nParis\n", encoding="utf-8")
    assert run(deck_path, "import", str(src)) == 0
    assert "Imported 1 card(s)" in capsys.readouterr().out
    assert run(deck_path, "import", str(src)) == 0  # duplicates skipped, not duplicated
    assert "skipped 1 duplicate(s)" in capsys.readouterr().out
    out_file = tmp_path / "out.tsv"
    assert run(deck_path, "export", "--format", "tsv", "--output", str(out_file)) == 0
    assert "Paris" in out_file.read_text(encoding="utf-8")


def test_grade_and_stats(deck_path, capsys):
    run(deck_path, "init", "G")
    run(deck_path, "add", "Q", "A")
    data = json.loads(open(deck_path, encoding="utf-8").read())
    cid = data["deck"]["cards"][0]["id"]
    assert run(deck_path, "grade", cid, "4") == 0
    assert "next in 1 day(s)" in capsys.readouterr().out
    assert run(deck_path, "grade", "missing-id", "4") == 2
    assert run(deck_path, "stats") == 0
    out = capsys.readouterr().out
    assert "Forecast:" in out and "reviews: 1" in out


def test_remove_and_missing_deck(deck_path, capsys):
    assert run(deck_path, "list") == 2  # deck file does not exist yet
    run(deck_path, "init", "R")
    run(deck_path, "add", "Q", "A")
    data = json.loads(open(deck_path, encoding="utf-8").read())
    cid = data["deck"]["cards"][0]["id"]
    assert run(deck_path, "remove", cid) == 0
    assert run(deck_path, "remove", cid) == 2


def test_review_no_due_after_grading_future(deck_path, capsys):
    run(deck_path, "init", "Empty")
    assert run(deck_path, "review") == 0
    assert "Nothing due" in capsys.readouterr().out
