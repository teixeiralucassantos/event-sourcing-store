"""Event store append-only com controle de concorrencia otimista:
anexar um evento exige informar a versao esperada do stream, e a
operacao falha se outro escritor ja tiver avancado o stream (evita que
dois escritores concorrentes sobrescrevam eventos um do outro)."""
from __future__ import annotations

import json
import sqlite3
from datetime import datetime, timezone

from .event import Event

_SCHEMA = """
CREATE TABLE IF NOT EXISTS events (
    stream_id TEXT NOT NULL,
    version INTEGER NOT NULL,
    event_type TEXT NOT NULL,
    data TEXT NOT NULL,
    occurred_at TEXT NOT NULL,
    PRIMARY KEY (stream_id, version)
);
"""


class ConcurrencyError(RuntimeError):
    pass


class EventStore:
    def __init__(self, db_path: str = ":memory:"):
        self._conn = sqlite3.connect(db_path, check_same_thread=False)
        self._conn.row_factory = sqlite3.Row
        self._conn.executescript(_SCHEMA)
        self._conn.commit()

    def close(self) -> None:
        self._conn.close()

    def current_version(self, stream_id: str) -> int:
        row = self._conn.execute(
            "SELECT MAX(version) AS v FROM events WHERE stream_id = ?", (stream_id,)
        ).fetchone()
        return row["v"] if row["v"] is not None else 0

    def append(self, stream_id: str, event_type: str, data: dict, expected_version: int) -> Event:
        actual_version = self.current_version(stream_id)
        if actual_version != expected_version:
            raise ConcurrencyError(
                f"versao esperada {expected_version} mas o stream '{stream_id}' esta na versao {actual_version}"
            )

        new_version = expected_version + 1
        occurred_at = datetime.now(timezone.utc)
        self._conn.execute(
            "INSERT INTO events (stream_id, version, event_type, data, occurred_at) VALUES (?, ?, ?, ?, ?)",
            (stream_id, new_version, event_type, json.dumps(data), occurred_at.isoformat()),
        )
        self._conn.commit()
        return Event(stream_id, event_type, data, new_version, occurred_at)

    def read_stream(self, stream_id: str, since_version: int = 0) -> list[Event]:
        rows = self._conn.execute(
            "SELECT * FROM events WHERE stream_id = ? AND version > ? ORDER BY version ASC",
            (stream_id, since_version),
        ).fetchall()
        return [
            Event(
                stream_id=row["stream_id"],
                event_type=row["event_type"],
                data=json.loads(row["data"]),
                version=row["version"],
                occurred_at=datetime.fromisoformat(row["occurred_at"]),
            )
            for row in rows
        ]
