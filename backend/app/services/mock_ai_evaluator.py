
from app.interfaces.ai_evaluator import IAIEvaluator
from app.schemas.grading import GradingSummary


class MockAIEvaluator(IAIEvaluator):

    def evaluate(self, answer: str, reference: str) -> GradingSummary:
        if not answer.strip():
            raise ValueError("Jawaban tidak boleh kosong")

        if not reference.strip():
            raise ValueError("Jawaban referensi tidak boleh kosong")

        answer_words = set(answer.lower().split())
        reference_words = set(reference.lower().split())

        similarity = (
            len(answer_words & reference_words)
            / len(reference_words)
            if reference_words
            else 0.0
        )

        if similarity >= 0.8:
            grade = "A"
        elif similarity >= 0.6:
            grade = "B"
        elif similarity >= 0.4:
            grade = "C"
        else:
            grade = "D"

        return GradingSummary(
            grade=grade,
            similarity_score=round(similarity, 2),
            notes=(
                f"Evaluasi simulasi berhasil. "
                f"Tingkat kemiripan jawaban adalah {similarity:.2f}."
            )
        )
