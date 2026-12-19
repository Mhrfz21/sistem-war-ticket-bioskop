
from abc import ABC, abstractmethod

from app.utils.audit_log import LogEntry


class ILogTracker(ABC):

    @abstractmethod
    def record_log(self, entry: LogEntry):
        pass

    @abstractmethod
    def get_frequency_by_status(self):
        pass
