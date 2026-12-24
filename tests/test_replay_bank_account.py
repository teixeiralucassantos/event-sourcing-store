import pytest

from event_store.bank_account_example import (
    InsufficientFundsError,
    apply_bank_account_event,
    validate_withdrawal,
)
from event_store.replay import rebuild_state
from event_store.snapshot import SnapshotStore
from event_store.store import EventStore


def test_rebuild_state_from_full_event_history():
    store = EventStore()
    store.append("conta-1", "AccountOpened", {"owner": "Maria"}, expected_version=0)
    store.append("conta-1", "MoneyDeposited", {"amount": 200.0}, expected_version=1)
    store.append("conta-1", "MoneyWithdrawn", {"amount": 50.0}, expected_version=2)

    state = rebuild_state("conta-1", store, apply_bank_account_event, initial_state={})

    assert state == {"owner": "Maria", "balance": 150.0}


def test_rebuild_state_uses_snapshot_and_only_replays_newer_events():
    store = EventStore()
    snapshots = SnapshotStore()
    store.append("conta-1", "AccountOpened", {"owner": "Maria"}, expected_version=0)
    store.append("conta-1", "MoneyDeposited", {"amount": 200.0}, expected_version=1)
    snapshots.save("conta-1", version=2, state={"owner": "Maria", "balance": 200.0})

    # mais um evento depois do snapshot: so este precisa ser reaplicado.
    store.append("conta-1", "MoneyWithdrawn", {"amount": 30.0}, expected_version=2)

    state = rebuild_state("conta-1", store, apply_bank_account_event, initial_state={}, snapshot_store=snapshots)

    assert state == {"owner": "Maria", "balance": 170.0}


def test_withdrawal_validation_against_rebuilt_state():
    store = EventStore()
    store.append("conta-1", "AccountOpened", {"owner": "Maria"}, expected_version=0)
    store.append("conta-1", "MoneyDeposited", {"amount": 100.0}, expected_version=1)
    state = rebuild_state("conta-1", store, apply_bank_account_event, initial_state={})

    validate_withdrawal(state, 50.0)  # nao deve levantar
    with pytest.raises(InsufficientFundsError):
        validate_withdrawal(state, 500.0)
