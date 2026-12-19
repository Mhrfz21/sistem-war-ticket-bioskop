
from app.utils.audit_log import LogEntry
from app.services.memory_log_tracker import MemoryLogTracker


def test_audit_log_tracker():
    tracker = MemoryLogTracker()

    tracker.record_log(LogEntry("192.168.1.1", "/films", 200))
    tracker.record_log(LogEntry("192.168.1.2", "/tickets", 404))
    tracker.record_log(LogEntry("192.168.1.1", "/booking", 500))
    tracker.record_log(LogEntry("192.168.1.3", "/films", 200))

    assert tracker.get_frequency_by_status() == {
        200: 2,
        404: 1,
        500: 1
    }

    assert len(tracker.unique_ips) == 3
    assert len(tracker.history) == 4

    assert tracker.endpoints_by_status[200] == [
        "/films",
        "/films"
    ]
