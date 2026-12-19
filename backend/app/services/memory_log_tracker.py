
from collections import Counter, defaultdict

from app.interfaces.log_tracker import ILogTracker
from app.interfaces.log_writer import ILogWriter
from app.interfaces.log_reader import ILogReader
from app.utils.audit_log import LogEntry


class MemoryLogTracker(ILogTracker, ILogWriter, ILogReader):

    def __init__(self):
        self.status_counter = Counter()
        self.endpoints_by_status = defaultdict(list)
        self.unique_ips = set()
        self.history = []

    def record_log(self, entry: LogEntry):
        self.status_counter[entry.status_code] += 1
        self.endpoints_by_status[entry.status_code].append(entry.endpoint)
        self.unique_ips.add(entry.ip_address)
        self.history.append(entry)

    def get_frequency_by_status(self):
        return dict(self.status_counter)
