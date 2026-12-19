"""JSON deck storage: atomic writes, .bak backup, schema versioning."""
from __future__ import annotations

import json
import os
import shutil
from pathlib import Path

from .models import Deck

SCHEMA_VERSION = 1


class StoreError(Exception):
    pass


class DeckStore:
    def __init__(self, path: str | Path):
        self.path = Path(path)

    def exists(self) -> bool:
        return self.path.is_file()

    def load(self) -> Deck:
        if not self.exists():
            raise StoreError(f"deck file not found: {self.path}")
        try:
            data = json.loads(self.path.read_text(encoding="utf-8"))
        except (OSError, json.JSONDecodeError) as exc:
            raise StoreError(f"cannot read deck file {self.path}: {exc}") from exc
        if not isinstance(data, dict) or data.get("schema") != SCHEMA_VERSION:
            raise StoreError(
                f"unsupported schema in {self.path}: "
                f"expected {SCHEMA_VERSION}, got {data.get('schema') if isinstance(data, dict) else type(data).__name__}")
        try:
            return Deck.from_dict(data["deck"])
        except (KeyError, ValueError) as exc:
            raise StoreError(f"invalid deck data in {self.path}: {exc}") from exc

    def save(self, deck: Deck) -> None:
        payload = {"schema": SCHEMA_VERSION, "deck": deck.to_dict()}
        text = json.dumps(payload, ensure_ascii=False, indent=2) + "\n"
        self.path.parent.mkdir(parents=True, exist_ok=True)
        if self.path.is_file():
            shutil.copyfile(self.path, self.path.with_suffix(self.path.suffix + ".bak"))
        tmp = self.path.with_suffix(self.path.suffix + ".tmp")
        tmp.write_text(text, encoding="utf-8")
        os.replace(tmp, self.path)  # atomic on POSIX and Windows

    def backup_path(self) -> Path:
        return self.path.with_suffix(self.path.suffix + ".bak")

    def restore_backup(self) -> Deck:
        bak = self.backup_path()
        if not bak.is_file():
            raise StoreError(f"no backup found at {bak}")
        shutil.copyfile(bak, self.path)
        return self.load()
