"""Reconstroi o estado de um agregado a partir do event store, partindo
do ultimo snapshot disponivel (se houver) e aplicando apenas os eventos
posteriores a ele."""
from __future__ import annotations

from typing import Any, Callable

from .snapshot import SnapshotStore
from .store import EventStore


def rebuild_state(
    stream_id: str,
    event_store: EventStore,
    apply_event: Callable[[dict, "Event"], dict],  # noqa: F821
    initial_state: dict,
    snapshot_store: SnapshotStore | None = None,
) -> dict:
    state = initial_state
    since_version = 0

    if snapshot_store is not None:
        snapshot = snapshot_store.load(stream_id)
        if snapshot is not None:
            state = dict(snapshot.state)
            since_version = snapshot.version

    for event in event_store.read_stream(stream_id, since_version=since_version):
        state = apply_event(state, event)

    return state
