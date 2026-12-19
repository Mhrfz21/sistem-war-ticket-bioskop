
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool

from app.core.database import Base
from app.models.audit_log import AuditLog
from app.utils.audit_log import LogEntry
from app.services.memory_log_tracker import MemoryLogTracker
from app.services.database_log_tracker import DatabaseLogTracker
from app.services.audit_log_service import AuditLogService


def test_memory_tracker_with_service():
    tracker = MemoryLogTracker()
    service = AuditLogService(tracker)

    service.record_request(LogEntry("192.168.1.1", "/movies", 200))
    service.record_request(LogEntry("192.168.1.2", "/tickets", 404))

    assert service.get_frequency_by_status() == {
        200: 1,
        404: 1
    }


def test_database_tracker_with_service():
    engine = create_engine(
        "sqlite://",
        connect_args={"check_same_thread": False},
        poolclass=StaticPool
    )

    TestingSessionLocal = sessionmaker(
        autocommit=False,
        autoflush=False,
        bind=engine
    )

    Base.metadata.create_all(bind=engine)

    try:
        tracker = DatabaseLogTracker(TestingSessionLocal)
        service = AuditLogService(tracker)

        service.record_request(LogEntry("192.168.1.1", "/movies", 200))
        service.record_request(LogEntry("192.168.1.2", "/tickets", 404))

        assert service.get_frequency_by_status() == {
            200: 1,
            404: 1
        }

    finally:
        Base.metadata.drop_all(bind=engine)
        engine.dispose()
