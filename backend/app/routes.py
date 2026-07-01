from fastapi import APIRouter
from fastapi.responses import JSONResponse

from app.schemas import GenerateRequest, GenerateResponse, ErrorResponse
from app.prompts import build_prompt, LANGUAGE_NAMES
from app.services.moderation import check_moderation, ModerationUnavailableError
from app.services.haiku_generator import generate_haiku

router = APIRouter()

VALID_LANGUAGES = set(LANGUAGE_NAMES.keys())


def count_significant_words(text: str) -> int:
    words = text.replace("\n", " ").split()
    return sum(1 for w in words if len(w) > 3)


def clean_haiku_response(text: str) -> str:
    lines = text.strip().split("\n")
    lines = [line.strip() for line in lines if line.strip()]
    lines = [line.strip('"\'«»„“”') for line in lines]
    lines = lines[:3]
    return "\n".join(lines)


@router.get("/health")
async def health():
    return {"status": "ok"}


@router.post(
    "/api/generate",
    response_model=GenerateResponse,
    responses={
        400: {"model": ErrorResponse},
        422: {"model": ErrorResponse},
        500: {"model": ErrorResponse},
        502: {"model": ErrorResponse},
    },
)
async def generate(request: GenerateRequest):
    keywords = request.keywords.strip()
    language = request.language
    sharpness = request.sharpness

    # 1. Validate language
    if language not in VALID_LANGUAGES:
        return JSONResponse(
            status_code=422,
            content={"detail": "Выберите язык из списка", "code": "invalid_language"},
        )

    # 2. Count significant words
    word_count = count_significant_words(keywords)
    if word_count < 3:
        return JSONResponse(
            status_code=422,
            content={"detail": "Введите минимум 3 слова", "code": "too_few_keywords"},
        )
    if word_count > 7:
        return JSONResponse(
            status_code=422,
            content={"detail": "Максимум 7 слов", "code": "too_many_keywords"},
        )

    # 3. Moderation
    try:
        allowed = check_moderation(keywords)
    except ModerationUnavailableError:
        return JSONResponse(
            status_code=502,
            content={
                "detail": "Сервер модерации временно недоступен. Попробуйте позже",
                "code": "moderation_unavailable",
            },
        )

    if not allowed:
        return JSONResponse(
            status_code=400,
            content={
                "detail": "Текст содержит недопустимый контент. Уберите оскорбления и попробуйте снова",
                "code": "content_policy_violation",
            },
        )

    # 4. Build prompt & generate
    prompt = build_prompt(keywords, language, sharpness)

    try:
        raw = generate_haiku(prompt)
    except Exception:
        return JSONResponse(
            status_code=502,
            content={
                "detail": "Сервер генерации временно недоступен. Попробуйте позже",
                "code": "openai_api_error",
            },
        )

    # 5. Clean response
    haiku = clean_haiku_response(raw)
    if not haiku:
        return JSONResponse(
            status_code=502,
            content={
                "detail": "Сервер генерации временно недоступен. Попробуйте позже",
                "code": "openai_api_error",
            },
        )

    return GenerateResponse(haiku=haiku, language=language, sharpness=sharpness)
