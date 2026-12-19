
from abc import ABC, abstractmethod
from app.utils.audit_log import LogEntry


class ILogWriter(ABC):

    @abstractmethod
    def record_log(self, entry: LogEntry):
        pass
