
from pydantic import BaseModel, Field


class GradingSummary(BaseModel):
    grade: str = Field(
        pattern=r"^[A-D]$",
        description="Nilai akhir harus berupa A, B, C, atau D"
    )

    similarity_score: float = Field(
        ge=0.0,
        le=1.0,
        description="Skor kemiripan harus berada antara 0 dan 1"
    )

    notes: str = Field(
        min_length=1,
        description="Catatan hasil evaluasi"
    )


class EvaluationRequest(BaseModel):
    answer: str = Field(
        min_length=1,
        description="Jawaban yang akan dievaluasi"
    )

    reference: str = Field(
        min_length=1,
        description="Jawaban referensi sebagai acuan"
    )
