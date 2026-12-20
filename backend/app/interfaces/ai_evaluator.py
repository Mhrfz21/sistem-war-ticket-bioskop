
from abc import ABC, abstractmethod

from app.schemas.grading import GradingSummary


class IAIEvaluator(ABC):

    @abstractmethod
    def evaluate(self, answer: str, reference: str) -> GradingSummary:
        """
        Mengevaluasi jawaban berdasarkan jawaban referensi.
        """
        pass
