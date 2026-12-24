from event_store.snapshot import SnapshotStore


def test_load_returns_none_when_no_snapshot():
    store = SnapshotStore()
    assert store.load("conta-1") is None


def test_save_and_load_snapshot():
    store = SnapshotStore()
    store.save("conta-1", version=5, state={"balance": 150.0})
    snapshot = store.load("conta-1")
    assert snapshot.version == 5
    assert snapshot.state == {"balance": 150.0}


def test_save_overwrites_previous_snapshot_for_same_stream():
    store = SnapshotStore()
    store.save("conta-1", version=5, state={"balance": 150.0})
    store.save("conta-1", version=10, state={"balance": 300.0})
    snapshot = store.load("conta-1")
    assert snapshot.version == 10
    assert snapshot.state == {"balance": 300.0}
