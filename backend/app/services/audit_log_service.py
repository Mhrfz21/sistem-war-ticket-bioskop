from app.interfaces.log_tracker import ILogTracker
from app.services.database_log_tracker import DatabaseLogTracker
from app.utils.audit_log import LogEntry

# Service untuk mengelola pencatatan dan pembacaan audit log.
class AuditLogService:
    def __init__(self, tracker: ILogTracker):
        self.tracker = tracker

    def record_request(self, entry: LogEntry, db=None):
        if db is not None and isinstance(self.tracker, DatabaseLogTracker):
            self.tracker.record_log(entry, db=db)
        else:
            self.tracker.record_log(entry)

    def get_frequency_by_status(self):
        return self.tracker.get_frequency_by_status()


audit_service = AuditLogService(DatabaseLogTracker())
