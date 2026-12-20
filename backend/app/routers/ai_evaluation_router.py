
from fastapi import APIRouter, Depends, HTTPException

from app.schemas.grading import EvaluationRequest, GradingSummary
from app.services.ai_evaluation_service import AIEvaluationService
from app.services.mock_ai_evaluator import MockAIEvaluator


router = APIRouter(
    prefix="/ai-evaluation",
    tags=["AI Evaluation"]
)


def get_ai_evaluation_service():
    evaluator = MockAIEvaluator()
    return AIEvaluationService(evaluator)


@router.post("/evaluate", response_model=GradingSummary)
def evaluate_answer(
    request: EvaluationRequest,
    service: AIEvaluationService = Depends(get_ai_evaluation_service)
):
    try:
        return service.evaluate_answer(
            answer=request.answer,
            reference=request.reference
        )
    except ValueError as error:
        raise HTTPException(
            status_code=400,
            detail=str(error)
        )
