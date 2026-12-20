
import pytest
from pydantic import ValidationError

from app.schemas.grading import GradingSummary
from app.interfaces.ai_evaluator import IAIEvaluator
from app.services.mock_ai_evaluator import MockAIEvaluator
from app.services.ai_evaluation_service import AIEvaluationService


def test_valid_grading_summary():
    result = GradingSummary(
        grade="A",
        similarity_score=0.95,
        notes="Jawaban sangat sesuai."
    )

    assert result.grade == "A"
    assert result.similarity_score == 0.95


def test_invalid_grade():
    with pytest.raises(ValidationError):
        GradingSummary(
            grade="E",
            similarity_score=0.95,
            notes="Nilai tidak valid."
        )


def test_invalid_similarity_score():
    with pytest.raises(ValidationError):
        GradingSummary(
            grade="A",
            similarity_score=1.5,
            notes="Skor melebihi batas."
        )


def test_similarity_score_below_zero():
    with pytest.raises(ValidationError):
        GradingSummary(
            grade="A",
            similarity_score=-0.1,
            notes="Skor di bawah batas."
        )


def test_mock_ai_evaluator():
    evaluator = MockAIEvaluator()

    result = evaluator.evaluate(
        answer="Python adalah bahasa pemrograman",
        reference="Python adalah bahasa pemrograman"
    )

    assert isinstance(result, GradingSummary)
    assert result.grade == "A"
    assert result.similarity_score == 1.0


def test_mock_ai_evaluator_empty_answer():
    evaluator = MockAIEvaluator()

    with pytest.raises(ValueError):
        evaluator.evaluate(
            answer="",
            reference="Python adalah bahasa pemrograman"
        )


def test_mock_ai_evaluator_empty_reference():
    evaluator = MockAIEvaluator()

    with pytest.raises(ValueError):
        evaluator.evaluate(
            answer="Python adalah bahasa pemrograman",
            reference=""
        )


def test_ai_evaluation_service_dependency_injection():
    evaluator = MockAIEvaluator()
    service = AIEvaluationService(evaluator)

    result = service.evaluate_answer(
        answer="Python adalah bahasa pemrograman",
        reference="Python adalah bahasa pemrograman"
    )

    assert isinstance(service.evaluator, IAIEvaluator)
    assert isinstance(result, GradingSummary)
    assert result.grade == "A"
    assert result.similarity_score == 1.0
