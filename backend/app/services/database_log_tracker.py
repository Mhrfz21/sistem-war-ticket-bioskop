from app.interfaces.log_writer import ILogWriter
from app.interfaces.log_reader import ILogReader
from sqlalchemy import func

from app.core.database import SessionLocal
from app.interfaces.log_tracker import ILogTracker
from app.models.audit_log import AuditLog
from app.utils.audit_log import LogEntry


class DatabaseLogTracker(ILogTracker, ILogWriter, ILogReader):
    def __init__(self, session_factory=SessionLocal):
        self.session_factory = session_factory

    def record_log(self, entry: LogEntry, db=None):
        owns_session = db is None
        if owns_session:
            db = self.session_factory()

        try:
            audit_log = AuditLog(
                ip_address=entry.ip_address,
                endpoint=entry.endpoint,
                status_code=entry.status_code
            )

            db.add(audit_log)
            db.commit()

        except Exception:
            db.rollback()
            raise

        finally:
            if owns_session:
                db.close()

    def get_frequency_by_status(self):
        db = self.session_factory()

        try:
            results = (
                db.query(
                    AuditLog.status_code,
                    func.count(AuditLog.id)
                )
                .group_by(AuditLog.status_code)
                .all()
            )

            return {
                status_code: total
                for status_code, total in results
            }

        finally:
            db.close()
