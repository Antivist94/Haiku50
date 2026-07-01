import os
from pathlib import Path
from unittest.mock import AsyncMock, patch

import pytest
from dotenv import load_dotenv
from fastapi.testclient import TestClient

# Load .env from the project root so a real key is available for integration tests
_env_path = Path(__file__).resolve().parent.parent.parent / ".env"
load_dotenv(_env_path)

# Ensure a test API key exists before importing app.main (lifespan checks it)
os.environ.setdefault("OPENAI_API_KEY", "sk-test-fake-key")

from app.main import app
from app.services.moderation import ModerationUnavailableError


# ── App client ──────────────────────────────────────────────────────────────

@pytest.fixture
def client():
    with TestClient(app) as c:
        yield c


@pytest.fixture
def valid_request() -> dict:
    """Base valid request body. Tests can override fields via dict merge."""
    return {"keywords": "moon silence snow", "language": "en", "sharpness": 0}


# ── Route-level mocks (for API tests) ───────────────────────────────────────

@pytest.fixture
def mock_moderation_pass():
    with patch("app.routes.check_moderation", new_callable=AsyncMock, return_value=True) as m:
        yield m


@pytest.fixture
def mock_moderation_block():
    with patch("app.routes.check_moderation", new_callable=AsyncMock, return_value=False) as m:
        yield m


@pytest.fixture
def mock_moderation_unavailable():
    with patch("app.routes.check_moderation", new_callable=AsyncMock, side_effect=ModerationUnavailableError()) as m:
        yield m


@pytest.fixture
def mock_openai_success():
    haiku = "haiku line one\nhaiku line two\nhaiku line three"
    with patch("app.routes.generate_haiku", new_callable=AsyncMock, return_value=haiku) as m:
        yield m


@pytest.fixture
def mock_openai_error():
    with patch("app.routes.generate_haiku", new_callable=AsyncMock, side_effect=Exception("OpenAI error")) as m:
        yield m
