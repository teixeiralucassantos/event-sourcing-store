"""Event store append-only com concorrencia otimista, snapshots e replay de agregados."""

from .event import Event
from .replay import rebuild_state
from .snapshot import Snapshot, SnapshotStore
from .store import ConcurrencyError, EventStore

__all__ = ["Event", "rebuild_state", "Snapshot", "SnapshotStore", "ConcurrencyError", "EventStore"]
