
from app.interfaces.ai_evaluator import IAIEvaluator
from app.schemas.grading import GradingSummary


class AIEvaluationService:

    def __init__(self, evaluator: IAIEvaluator):
        self.evaluator = evaluator

    def evaluate_answer(
        self,
        answer: str,
        reference: str
    ) -> GradingSummary:
        return self.evaluator.evaluate(
            answer=answer,
            reference=reference
        )
