"""Snapshot store: guarda o estado materializado de um stream em uma
versao especifica, para nao precisar reproduzir todos os eventos desde
o inicio a cada reconstrucao."""
from __future__ import annotations

import json
import sqlite3
from dataclasses import dataclass
from typing import Any

_SCHEMA = """
CREATE TABLE IF NOT EXISTS snapshots (
    stream_id TEXT PRIMARY KEY,
    version INTEGER NOT NULL,
    state TEXT NOT NULL
);
"""


@dataclass(frozen=True)
class Snapshot:
    stream_id: str
    version: int
    state: dict[str, Any]


class SnapshotStore:
    def __init__(self, db_path: str = ":memory:"):
        self._conn = sqlite3.connect(db_path, check_same_thread=False)
        self._conn.row_factory = sqlite3.Row
        self._conn.executescript(_SCHEMA)
        self._conn.commit()

    def close(self) -> None:
        self._conn.close()

    def save(self, stream_id: str, version: int, state: dict) -> None:
        self._conn.execute(
            "INSERT INTO snapshots (stream_id, version, state) VALUES (?, ?, ?) "
            "ON CONFLICT(stream_id) DO UPDATE SET version = excluded.version, state = excluded.state",
            (stream_id, version, json.dumps(state)),
        )
        self._conn.commit()

    def load(self, stream_id: str) -> Snapshot | None:
        row = self._conn.execute("SELECT * FROM snapshots WHERE stream_id = ?", (stream_id,)).fetchone()
        if row is None:
            return None
        return Snapshot(row["stream_id"], row["version"], json.loads(row["state"]))
