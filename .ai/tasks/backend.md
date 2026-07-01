# TASK SPEC: Backend

## 1. Сервер и API

**FastAPI-приложение**, которое:
- Раздаёт статику из `../frontend/` (index.html, css/, js/, bg.svg)
- Слушает `POST /api/generate`
- Слушает `GET /health` (ping-проверка, возвращает `{"status": "ok"}`)

### Запуск

```bash
cd backend
uvicorn app.main:app --reload  # dev
```

Порт по умолчанию: 8000.

### POST /api/generate — полный pipeline

1. **Pydantic-валидация** запроса (schemas.py)
2. **Подсчёт значимых слов** — по пробелам и переносам, токены длиной 1 символ игнорируются
3. **Модерация** ключевых слов через OpenAI Moderation API
4. **Сборка промта** — единый шаблон, параметры: язык, острота, ключевые слова
5. **Вызов OpenAI** gpt-4o-mini с промтом (таймаут 30 сек)
6. **Форматирование ответа** — очистка лишних символов, разбивка на строки
7. **Возврат JSON** `{ haiku, language, sharpness }`

### GET /health

Возвращает `{ "status": "ok" }`. Нужен для мониторинга и тестов.

## 2. Структура файлов

```
backend/
├── app/
│   ├── __init__.py
│   ├── main.py                # FastAPI app: lifespan, статика, роуты, CORS
│   ├── routes.py              # POST /api/generate, GET /health
│   ├── schemas.py             # GenerateRequest, GenerateResponse, ErrorResponse
│   ├── services/
│   │   ├── __init__.py
│   │   ├── haiku_generator.py # call_openai(prompt) → str
│   │   └── moderation.py      # check_moderation(text) → bool
│   └── prompts.py             # build_prompt(keywords, language, sharpness) → str
├── tests/
│   ├── __init__.py
│   ├── test_api.py            # Тесты API (успех + все ошибки)
│   ├── test_prompts.py        # Юнит-тесты сборки промта
│   └── test_moderation.py     # Тесты модерации (мок OpenAI)
└── requirements.txt
```

## 3. schemas.py — Модели данных

### GenerateRequest

```python
class GenerateRequest(BaseModel):
    keywords: str = Field(..., min_length=1, description="Ключевые слова через пробел/перенос")
    language: str = Field(..., description="Код языка: ru / en / zh / ja / tr")
    sharpness: int = Field(..., ge=0, le=4, description="Острота 0–4")
```

### GenerateResponse

```python
class GenerateResponse(BaseModel):
    haiku: str          # Готовая хайку, строки через \n
    language: str       # Код языка
    sharpness: int      # 0–4
```

### ErrorResponse

```python
class ErrorResponse(BaseModel):
    detail: str         # Человекочитаемое сообщение
    code: str           # Машинный код ошибки
```

## 4. routes.py — Логика эндпоинта

```python
@router.post("/api/generate", responses={...})
async def generate(request: GenerateRequest):
    # 1. Подсчёт значимых слов (функция count_significant_words)
    #    Если < 3 → 422 too_few_keywords
    #    Если > 7 → 422 too_many_keywords
    
    # 2. Модерация
    #    Если moderation API недоступен → 502 moderation_unavailable
    #    Если flagged → 400 content_policy_violation
    
    # 3. Сборка промта
    # 4. Вызов OpenAI
    #    Если ошибка/таймаут → 502 openai_api_error
    # 5. Очистка ответа (убрать лишние символы, взять первые 3 строки)
    # 6. Возврат GenerateResponse
```

## 5. prompts.py — Система промтов

**Единый шаблон** с подстановкой параметров.

```python
def build_prompt(keywords: str, language: str, sharpness: int) -> str:
    """
    Собирает промт для OpenAI.
    
    - keywords: исходная строка от пользователя (все слова, включая короткие)
    - language: код языка (ru/en/zh/ja/tr)
    - sharpness: 0–4
    
    Возвращает строку промта.
    """
```

### Структура промта

```text
You are a master of haiku poetry.
Write ONE haiku (3 lines) strictly following the 5-7-5 syllabic structure.
Language: {language_name}

Keywords to include: {keywords}

{sharpness_instruction}

Return ONLY the 3 lines of the haiku, each on its own line.
No titles, no punctuation marks that aren't part of the poem, no explanations, no translations.
```

### Sharpness instructions (0–4)

| Уровень | Инструкция |
|---------|------------|
| 0 | The haiku must be calm, contemplative, about nature and the transient beauty of the moment. Traditional Japanese aesthetic. |
| 1 | A light, quiet sketch with a gentle contemporary mood. |
| 2 | Slightly unexpected — include subtle irony or a quiet modern twist. |
| 3 | Bold and playful — use humor and a surprising, almost absurd image. |
| 4 | Chaotic, surreal, maximum heat — absurd imagery, dark humor, internet-era chaos. Still three lines. |

### Language name mapping

```python
LANGUAGE_NAMES = {
    "ru": "Russian",
    "en": "English",
    "zh": "Chinese",
    "ja": "Japanese",
    "tr": "Turkish",
}
```

## 6. services/moderation.py

```python
async def check_moderation(text: str) -> bool:
    """
    Проверяет текст через OpenAI Moderation API.
    Возвращает True, если контент допустим.
    Возвращает False, если контент нарушает политики.
    Поднимает исключение, если API недоступен.
    """
```

- Использует `client.moderations.create(input=text)`
- Проверяет `response.results[0].flagged`
- Таймаут: 10 секунд
- При сетевой ошибке/5xx — поднимает `ModerationUnavailableError`

## 7. services/haiku_generator.py

```python
async def generate_haiku(prompt: str) -> str:
    """
    Вызывает OpenAI gpt-4o-mini с промтом.
    Таймаут: 30 секунд (из OPENAI_TIMEOUT).
    Возвращает сырой текст ответа.
    Поднимает исключение при ошибке/таймауте.
    """
```

- Использует `client.chat.completions.create(model=openai_model, messages=[{"role": "user", "content": prompt}])`
- Модель берётся из переменной окружения `OPENAI_MODEL` (по умолчанию `gpt-4o-mini`)
- При ошибке/таймауте — поднимает `OpenAIError`
- Извлекает `response.choices[0].message.content`

## 8. main.py — Точка входа

```python
from contextlib import asynccontextmanager
from fastapi import FastAPI
from fastapi.staticfiles import StaticFiles

@asynccontextmanager
async def lifespan(app: FastAPI):
    # Инициализация: проверить наличие OPENAI_API_KEY
    # Вывести в лог: "Haiku50 backend started"
    yield
    # shutdown

app = FastAPI(title="Haiku50", version="1.0.0", lifespan=lifespan)

# Статика
app.mount("/", StaticFiles(directory="../frontend", html=True), name="frontend")

# Роуты
app.include_router(router)
```

## 9. Обработка ошибок — полная таблица

| HTTP | code | Условие | detail |
|------|------|---------|--------|
| 422 | too_few_keywords | < 3 значимых слова | «Введите минимум 3 слова» |
| 422 | too_many_keywords | > 7 значимых слов | «Максимум 7 слов» |
| 422 | invalid_language | language не из списка | «Выберите язык из списка» |
| 422 | invalid_sharpness | sharpness не 0–4 | «Острота должна быть от 0 до 4» |
| 400 | content_policy_violation | Moderation API flagged | «Текст содержит недопустимый контент. Уберите оскорбления и попробуйте снова» |
| 502 | moderation_unavailable | Moderation API 5xx/таймаут | «Сервер модерации временно недоступен. Попробуйте позже» |
| 502 | openai_api_error | OpenAI 5xx/таймаут/пустой ответ | «Сервер генерации временно недоступен. Попробуйте позже» |
| 500 | internal_error | Всё остальное | «Что-то пошло не так. Попробуйте ещё раз» |

## 10. Логирование

- Стандартные логи uvicorn
- На каждый запрос к OpenAI: `[HAIKU] Generating haiku...` / `[HAIKU] Haiku generated in X.XXs`
- На каждый запрос модерации: `[MODERATION] Checking...` / `[MODERATION] Passed/Blocked in X.XXs`
- Ошибки: `[ERROR] {code}: {detail}`

## 11. Конфигурация

Переменные окружения (`.env`):

```env
OPENAI_API_KEY=sk-...
OPENAI_MODEL=gpt-4o-mini
OPENAI_TIMEOUT=30
MODERATION_TIMEOUT=10
```

## 12. Тесты

### test_api.py

- `test_generate_success` — мок OpenAI, проверка ответа 200 с хайку
- `test_generate_too_few_keywords` — 1 слово → 422
- `test_generate_too_many_keywords` — 10 слов → 422
- `test_generate_invalid_language` — "fr" → 422
- `test_generate_invalid_sharpness` -1 или 5 → 422
- `test_generate_moderation_blocked` — flagged → 400
- `test_generate_openai_error` — OpenAI 5xx → 502
- `test_health` — GET /health → 200

### test_prompts.py

- `test_build_prompt_contains_keywords` — проверка, что ключевые слова есть в промте
- `test_build_prompt_language_instruction` — проверка, что инструкция на нужном языке
- `test_build_prompt_sharpness_instruction` — проверка, что инструкция остроты соответствует уровню

### test_moderation.py

- `test_check_moderation_clean` — мок: flagged=False → True
- `test_check_moderation_flagged` — мок: flagged=True → False
- `test_check_moderation_error` — мок: 5xx → исключение

## 13. Зависимости (requirements.txt)

```
fastapi>=0.115.0
uvicorn[standard]>=0.32.0
openai>=1.55.0
python-dotenv>=1.0.0
pydantic>=2.0.0
httpx>=0.27.0

# Dev
pytest>=8.0.0
pytest-asyncio>=0.24.0
```
