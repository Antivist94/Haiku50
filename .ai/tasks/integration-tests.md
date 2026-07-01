# TASK SPEC: Integration Tests & Unit Test Enrichment

## 1. Цель

Добавить интеграционные тесты с реальным вызовом OpenAI API и обогатить существующие юнит-тесты пайтестовыми фичами.

---

## 2. Integration Tests (`test_integration.py`)

Новый файл `backend/tests/test_integration.py`. Тесты, которые реально дёргают OpenAI API (не моки).

### 2.1. Скип при отсутствии ключа

Все тесты помечены `@pytest.mark.integration`.  
Автоматический скип, если `OPENAI_API_KEY` не установлен или равен `sk-...` (заглушка из `.env.example`):

```python
pytestmark = pytest.mark.skipif(
    not _has_real_api_key(),
    reason="OPENAI_API_KEY not set or is a placeholder",
)

def _has_real_api_key() -> bool:
    key = os.getenv("OPENAI_API_KEY", "")
    return bool(key) and not key.startswith("sk-...")
```

### 2.2. Сценарии

| # | Тест | Что проверяем | Ожидание |
|---|------|---------------|----------|
| 1 | `test_generate_1_word` | 1 значимое слово (фронт-тест → валидация, API не дёргается) | 422 `too_few_keywords` |
| 2 | `test_generate_7_words` | 7 значимых слов (реальный вызов OpenAI) | 200, `haiku` непустая, правильные `language`/`sharpness` |
| 3 | `test_generate_empty_keywords` | Пустая строка (пусто после strip) | 422 |
| 4 | `test_generate_no_token` | `OPENAI_API_KEY` не установлен (на уровне теста — временно очистить) | 502 `openai_api_error` или 500 |

### 2.3. Требования к реализации

- **test_generate_7_words**: реально вызывает OpenAI. Проверить, что ответ 200, тело содержит `haiku` (непустая строка), `language`, `sharpness` совпадают с запросом.
- **test_generate_1_word / test_generate_empty_keywords**: НЕ дёргают OpenAI — валидация на уровне Pydantic/routes, отрабатывает до вызова moderation.
- **test_generate_no_token**: временно убирает ключ из `os.environ` на время теста (через `monkeypatch`). Проверяет, что при старте без ключа приложение отдаёт ошибку (502/500), либо ловить ошибку при старте через lifespan.
- **clean_haiku_response** должна быть протестирована отдельно в юнит-тестах (добавить в `test_api.py` или новый файл `test_utils.py`).

---

## 3. Unit Test Enrichment

Обогатить существующие юнит-тесты (`test_api.py`, `test_moderation.py`, `test_prompts.py`) пайтестовыми фичами:

### 3.1. Fixtures

- Вынести создание `TestClient(app)` в фикстуру `client`
- Вынести `valid_request` в фикстуру (dict с базовыми полями)
- Вынести `mock_moderation` / `mock_generate` в фикстуры с `autouse` где применимо
- Вынести `mock_openai_client` в фикстуру для `test_moderation.py`

### 3.2. Parametrize

Там, где сейчас тесты дублируются с разными значениями, использовать `@pytest.mark.parametrize`:

- `test_generate_invalid_language` — пройти по списку `["fr", "de", "", "ru " (с пробелом)]`
- `test_generate_invalid_sharpness` — расширить до `[-1, 5, 999, -100]`
- `test_build_prompt` для всех 5 языков (уже есть, но можно улучшить data-driven стиль)

### 3.3. Conftest

Создать `backend/tests/conftest.py` с общими фикстурами. Содержимое:

- `client` — `TestClient(app)`
- `valid_request` — базовый JSON для `/api/generate`
- `mock_moderation_pass` — автопатч `check_moderation` → True
- `mock_moderation_block` — автопатч `check_moderation` → False
- `mock_openai_success` — автопатч `generate_haiku` → строка хайку
- `mock_openai_error` — автопатч `generate_haiku` → Exception

### 3.4. Проверка coverage

Добавить проверку покрытия для ключевых функций:

- `count_significant_words` — граничные значения: 0, 2, 3, 7, 8 слов
- `clean_haiku_response` — лишние символы, пустые строки, больше 3 строк, кавычки
- `build_prompt` — все 5 языков × 5 уровней остроты (25 комбинаций через parametrize)

---

## 4. Структура изменений

```
backend/tests/
├── conftest.py                        # NEW — общие фикстуры
├── test_api.py                        # MODIFY — использовать фикстуры, parametrize
├── test_integration.py                # NEW — интеграционные тесты
├── test_moderation.py                 # MODIFY — фикстуры, parametrize
├── test_prompts.py                    # MODIFY — parametrize по всем комбинациям
├── test_utils.py                      # NEW — юнит-тесты для count_significant_words, clean_haiku_response
```

---

## 5. Зависимости

Новых зависимостей не требуется. Integration tests используют `httpx` (уже есть через FastAPI TestClient) и `openai` (уже есть).

Для запуска интеграционных тестов:

```bash
# Только юниты
pytest backend/tests/ -v -m "not integration"

# Только интеграционные (требуют реальный OPENAI_API_KEY)
OPENAI_API_KEY=sk-real-key... pytest backend/tests/test_integration.py -v -m integration

# Всё вместе
pytest backend/tests/ -v
```

---

## 6. Критерии готовности

1. `pytest backend/tests/ -v -m "not integration"` — все юнит-тесты зелёные
2. `pytest backend/tests/test_integration.py -v -m integration` — интеграционные тесты зелёные (с реальным ключом)
3. `test_generate_no_token` корректно обрабатывает отсутствие ключа
4. Фикстуры из `conftest.py` используются минимум в 2 тестовых файлах
5. Параметризация покрывает граничные значения для валидации
6. `test_utils.py` покрывает `count_significant_words` и `clean_haiku_response`
