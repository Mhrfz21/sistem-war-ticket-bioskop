
from abc import ABC, abstractmethod


class ILogReader(ABC):

    @abstractmethod
    def get_frequency_by_status(self):
        pass
