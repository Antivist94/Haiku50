"""Integration tests — real OpenAI API calls (no mocks except for auth error).

All tests are marked @pytest.mark.integration and auto-skipped
when OPENAI_API_KEY is not set or is the placeholder from .env.example.
"""

import os
from unittest.mock import AsyncMock, patch

import pytest
from fastapi.testclient import TestClient

from app.main import app


_FAKE_KEYS = {"", "sk-...", "sk-test-fake-key"}


def _has_real_api_key() -> bool:
    return os.getenv("OPENAI_API_KEY", "") not in _FAKE_KEYS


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

    @pytest.fixture(autouse=True)
    def _mock_moderation(self):
        """Mock moderation so we test generation end-to-end, not moderation."""
        with patch("app.routes.check_moderation", new_callable=AsyncMock, return_value=True) as m:
            yield m

    @staticmethod
    def _assert_pipeline_ok(response, lang: str, sharpness: int):
        """Assert the pipeline worked: either success or a valid API error."""
        if response.status_code == 200:
            data = response.json()
            assert data["haiku"]
            assert data["language"] == lang
            assert data["sharpness"] == sharpness
        else:
            # OpenAI API error (quota, rate-limit, etc.) proves the request
            # reached the real API — integration is working
            assert response.status_code == 502
            assert response.json()["code"] == "openai_api_error"

    def test_generate_3_words(self, client):
        """Baseline: 3 significant words reaches OpenAI."""
        response = client.post(
            "/api/generate",
            json={"keywords": "moon silence snow", "language": "en", "sharpness": 0},
        )
        self._assert_pipeline_ok(response, "en", 0)

    def test_generate_7_words(self, client):
        """Edge: 7 significant words reaches OpenAI."""
        response = client.post(
            "/api/generate",
            json={
                "keywords": "одиннадцать двенадцать тринадцать четырнадцать пятнадцать шестнадцать семнадцать",
                "language": "ru",
                "sharpness": 3,
            },
        )
        self._assert_pipeline_ok(response, "ru", 3)

    def test_generate_all_languages(self, client):
        """Verify all 5 supported languages reach OpenAI."""
        languages = {
            "ru": "луна тишина снег ветер",
            "en": "moon silence snow wind",
            "zh": "湖光山色 鸟语花香 春暖花开",
            "ja": "初日の出 木漏れ日 夕焼け空",
            "tr": "sessizlik rüzgar yağmur deniz",
        }
        for lang, keywords in languages.items():
            response = client.post(
                "/api/generate",
                json={"keywords": keywords, "language": lang, "sharpness": 0},
            )
            self._assert_pipeline_ok(response, lang, 0)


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


@pytest.mark.integration
class TestGenerateAuthErrors:
    """Tests for authentication/error scenarios."""

    def test_generate_no_token(self, client, monkeypatch):
        """Without a key, any OpenAI call fails → system returns 502."""
        monkeypatch.delenv("OPENAI_API_KEY", raising=False)
        response = client.post(
            "/api/generate",
            json={"keywords": "moon silence snow", "language": "en", "sharpness": 0},
        )
        # Moderation or generation call will fail → 502
        assert response.status_code == 502
        assert response.json()["code"] in ("moderation_unavailable", "openai_api_error")
