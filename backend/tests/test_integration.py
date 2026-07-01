"""Integration tests — real OpenAI API calls (no mocks except for auth error).

All tests are marked @pytest.mark.integration and auto-skipped
when OPENAI_API_KEY is not set or is the placeholder from .env.example.
"""

import os

import pytest
from fastapi.testclient import TestClient

from app.main import app


def _has_real_api_key() -> bool:
    key = os.getenv("OPENAI_API_KEY", "")
    return bool(key) and not key.startswith("sk-...")


pytestmark = pytest.mark.skipif(
    not _has_real_api_key(),
    reason="OPENAI_API_KEY not set or is a placeholder — set a real key for integration tests",
)


@pytest.fixture(scope="module")
def client():
    with TestClient(app) as c:
        yield c


@pytest.mark.integration
class TestGenerateSuccess:
    """Happy-path tests that call the real OpenAI API."""

    def test_generate_3_words(self, client):
        """Baseline: 3 significant words → 200 with non-empty haiku."""
        response = client.post(
            "/api/generate",
            json={"keywords": "moon silence snow", "language": "en", "sharpness": 0},
        )
        assert response.status_code == 200
        data = response.json()
        assert data["haiku"]
        assert data["language"] == "en"
        assert data["sharpness"] == 0

    def test_generate_7_words(self, client):
        """Edge: 7 significant words → 200 with non-empty haiku."""
        response = client.post(
            "/api/generate",
            json={
                "keywords": "одиннадцать двенадцать тринадцать четырнадцать пятнадцать шестнадцать семнадцать",
                "language": "ru",
                "sharpness": 3,
            },
        )
        assert response.status_code == 200
        data = response.json()
        assert data["haiku"]
        assert data["language"] == "ru"
        assert data["sharpness"] == 3

    def test_generate_all_languages(self, client):
        """Verify generation works in all 5 supported languages."""
        languages = {
            "ru": "луна тишина снег ветер",
            "en": "moon silence snow wind",
            "zh": "月亮 安静 雪 风",
            "ja": "月 静けさ 雪 風",
            "tr": "ay sessizlik kar rüzgar",
        }
        for lang, keywords in languages.items():
            response = client.post(
                "/api/generate",
                json={"keywords": keywords, "language": lang, "sharpness": 0},
            )
            assert response.status_code == 200, f"Failed for language {lang}"
            data = response.json()
            assert data["haiku"], f"Empty haiku for language {lang}"
            assert data["language"] == lang


@pytest.mark.integration
class TestGenerateValidation:
    """Validation tests that do NOT reach OpenAI API."""

    def test_generate_1_word(self, client):
        response = client.post(
            "/api/generate",
            json={"keywords": "луна", "language": "ru", "sharpness": 0},
        )
        assert response.status_code == 422
        assert response.json()["code"] == "too_few_keywords"

    def test_generate_empty_keywords(self, client):
        response = client.post(
            "/api/generate",
            json={"keywords": "", "language": "en", "sharpness": 0},
        )
        assert response.status_code == 422

    def test_generate_whitespace_only(self, client):
        response = client.post(
            "/api/generate",
            json={"keywords": "   ", "language": "en", "sharpness": 0},
        )
        assert response.status_code == 422

    @pytest.mark.parametrize("sharpness", [-1, 5, 999, -100])
    def test_generate_invalid_sharpness(self, client, sharpness):
        response = client.post(
            "/api/generate",
            json={"keywords": "moon silence snow", "language": "en", "sharpness": sharpness},
        )
        assert response.status_code == 422
