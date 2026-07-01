from pydantic import BaseModel, Field


class GenerateRequest(BaseModel):
    keywords: str = Field(..., min_length=1, description="Ключевые слова через пробел/перенос")
    language: str = Field(..., description="Код языка: ru / en / zh / ja / tr")
    sharpness: int = Field(..., ge=0, le=4, description="Острота 0–4")


class GenerateResponse(BaseModel):
    haiku: str
    language: str
    sharpness: int


class ErrorResponse(BaseModel):
    detail: str
    code: str
