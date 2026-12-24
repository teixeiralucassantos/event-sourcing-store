import pytest

from event_store.store import ConcurrencyError, EventStore


def test_append_and_read_stream():
    store = EventStore()
    store.append("conta-1", "AccountOpened", {"owner": "Maria"}, expected_version=0)
    events = store.read_stream("conta-1")
    assert len(events) == 1
    assert events[0].event_type == "AccountOpened"
    assert events[0].version == 1


def test_sequential_appends_increment_version():
    store = EventStore()
    store.append("conta-1", "AccountOpened", {"owner": "Maria"}, expected_version=0)
    store.append("conta-1", "MoneyDeposited", {"amount": 100.0}, expected_version=1)
    events = store.read_stream("conta-1")
    assert [e.version for e in events] == [1, 2]


def test_append_with_wrong_expected_version_raises_concurrency_error():
    store = EventStore()
    store.append("conta-1", "AccountOpened", {"owner": "Maria"}, expected_version=0)
    with pytest.raises(ConcurrencyError):
        store.append("conta-1", "MoneyDeposited", {"amount": 100.0}, expected_version=0)  # deveria ser 1


def test_read_stream_since_version_skips_earlier_events():
    store = EventStore()
    store.append("conta-1", "AccountOpened", {"owner": "Maria"}, expected_version=0)
    store.append("conta-1", "MoneyDeposited", {"amount": 100.0}, expected_version=1)
    store.append("conta-1", "MoneyDeposited", {"amount": 50.0}, expected_version=2)
    events = store.read_stream("conta-1", since_version=1)
    assert [e.version for e in events] == [2, 3]


def test_streams_are_independent():
    store = EventStore()
    store.append("conta-1", "AccountOpened", {"owner": "Maria"}, expected_version=0)
    store.append("conta-2", "AccountOpened", {"owner": "Joao"}, expected_version=0)
    assert len(store.read_stream("conta-1")) == 1
    assert len(store.read_stream("conta-2")) == 1
