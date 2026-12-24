"""Evento imutavel de um stream de event sourcing."""
from __future__ import annotations

from dataclasses import dataclass, field
from datetime import datetime, timezone
from typing import Any


@dataclass(frozen=True)
class Event:
    stream_id: str
    event_type: str
    data: dict[str, Any]
    version: int
    occurred_at: datetime = field(default_factory=lambda: datetime.now(timezone.utc))
