# Haiku 50

Веб-приложение для генерации хайку через OpenAI API (gpt-4o-mini).  
Настраивается язык, острота, ключевые слова — и нейросеть пишет трёхстишие.

---

> **Vibecoding**: этот проект написан через Claude Code в диалоговом режиме.  
> Код, тесты, спецификации — всё создавалось итеративно через промпты.
> Основной эксперимент — работа с task-спеками (`.ai/tasks/`) и последовательным выполнением задач вместо одной большой инструкции.

---

## Как это работает

1. Введи 3–7 значимых слов (односимвольные токены не учитываются)
2. Выбери язык: русский, английский, китайский, японский, турецкий
3. Настрой остроту: от классического дзена (0) до абсурда и хаоса (4)
4. Нажми «Generate» — ключевые слова не сбрасываются
5. Получи хайку — последние 100 сохраняются в истории браузера

## Технологии

| Компонент | Стек |
|-----------|------|
| Backend   | Python 3.12+, FastAPI, OpenAI SDK |
| Frontend  | HTML + Vanilla CSS + Vanilla JS (ES6 modules) |
| AI        | gpt-4o-mini (генерация), OpenAI Moderation API (фильтрация) |
| Тесты     | pytest + pytest-asyncio, 84 тестов (73 unit + 11 integration) |

## Быстрый старт

```bash
# 1. Клонировать
git clone <repo>
cd Haiku50

# 2. Настроить виртуальное окружение
python3 -m venv .venv
source .venv/bin/activate

# 3. Установить зависимости
pip install -r backend/requirements.txt

# 4. Указать API-ключ OpenAI
cp .env.example .env
# Отредактировать .env: OPENAI_API_KEY=sk-...

# 5. Запустить
cd backend
uvicorn app.main:app --reload

# 6. Открыть браузер
open http://127.0.0.1:8000
```

## API

### POST /api/generate

```json
{
  "keywords": "луна тишина снег",
  "language": "ru",
  "sharpness": 0
}
```

```json
{
  "haiku": "Тихий снегопад...\nЛуна в ночи застыла\nВетер молчит",
  "language": "ru",
  "sharpness": 0
}
```

### GET /health

```json
{"status": "ok"}
```

### Коды ошибок

| HTTP | code | Причина |
|------|------|---------|
| 422 | `too_few_keywords` | Меньше 3 значимых слов |
| 422 | `too_many_keywords` | Больше 7 значимых слов |
| 422 | `invalid_language` | Язык не из списка |
| 422 | `invalid_sharpness` | Острота вне 0–4 |
| 400 | `content_policy_violation` | Модерация не пропустила |
| 502 | `moderation_unavailable` | Moderation API недоступен |
| 502 | `openai_api_error` | OpenAI API ошибка/таймаут |
| 500 | `internal_error` | Непредвиденная ошибка |

## Структура проекта

```
haiku50/
├── backend/
│   ├── app/
│   │   ├── main.py                # FastAPI app
│   │   ├── routes.py              # POST /api/generate + GET /health
│   │   ├── schemas.py             # Pydantic модели
│   │   ├── prompts.py             # Prompt-шаблоны (5 языков × 5 уровней)
│   │   └── services/
│   │       ├── haiku_generator.py # Вызов gpt-4o-mini
│   │       └── moderation.py      # OpenAI Moderation API
│   ├── tests/
│   │   ├── conftest.py            # Фикстуры для pytest
│   │   ├── test_api.py            # Юнит-тесты API (15)
│   │   ├── test_integration.py    # Интеграционные тесты (11)
│   │   ├── test_moderation.py     # Тесты модерации (7)
│   │   ├── test_prompts.py        # Тесты промтов (33)
│   │   └── test_utils.py          # Тесты утилит (18)
│   ├── pyproject.toml
│   └── requirements.txt
├── frontend/
│   ├── index.html
│   ├── css/style.css
│   ├── js/
│   │   ├── app.js                 # UI, render-цикл
│   │   ├── api.js                 # fetch /api/generate
│   │   └── storage.js             # localStorage (100 записей)
│   └── bg.svg
├── .env.example
├── CLAUDE.md                      # Контекст для Claude Code
└── README.md
```

## Тестирование

```bash
# Все юнит-тесты
pytest backend/tests/ -v -m "not integration"

# Только интеграционные (требуют реальный OPENAI_API_KEY)
pytest backend/tests/test_integration.py -v -m integration

# Всё сразу
pytest backend/tests/ -v
```

## Переменные окружения

```env
OPENAI_API_KEY=sk-...          # Обязательно
OPENAI_MODEL=gpt-4o-mini       # Опционально
OPENAI_TIMEOUT=30               # Опционально (сек)
MODERATION_TIMEOUT=10           # Опционально (сек)
```

## Лицензия

MIT
