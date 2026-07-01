"""Unit tests for /api/generate endpoint with mocked dependencies."""

import pytest
from fastapi.testclient import TestClient

from app.services.moderation import ModerationUnavailableError


class TestHealth:
    def test_health(self, client):
        response = client.get("/health")
        assert response.status_code == 200
        assert response.json() == {"status": "ok"}


class TestGenerateSuccess:
    def test_generate_success(self, client, valid_request, mock_moderation_pass, mock_openai_success):
        response = client.post("/api/generate", json=valid_request)
        assert response.status_code == 200
        data = response.json()
        assert data["haiku"] == "haiku line one\nhaiku line two\nhaiku line three"
        assert data["language"] == "en"
        assert data["sharpness"] == 0


class TestGenerateValidation:
    def test_generate_too_few_keywords(self, client):
        response = client.post(
            "/api/generate",
            json={"keywords": "луна", "language": "ru", "sharpness": 0},
        )
        assert response.status_code == 422
        assert response.json()["code"] == "too_few_keywords"

    def test_generate_too_many_keywords(self, client):
        response = client.post(
            "/api/generate",
            json={
                "keywords": "одиннадцать двенадцать тринадцать четырнадцать пятнадцать шестнадцать семнадцать восемнадцать девятнадцать",
                "language": "ru",
                "sharpness": 0,
            },
        )
        assert response.status_code == 422
        assert response.json()["code"] == "too_many_keywords"

    @pytest.mark.parametrize("language,code", [
        ("fr", "invalid_language"),
        ("de", "invalid_language"),
        ("", "invalid_language"),
        ("ru ", "invalid_language"),  # trailing space not in VALID_LANGUAGES
    ])
    def test_generate_invalid_language(self, client, language, code):
        response = client.post(
            "/api/generate",
            json={"keywords": "moon silence snow", "language": language, "sharpness": 0},
        )
        assert response.status_code == 422
        assert response.json()["code"] == code

    @pytest.mark.parametrize("sharpness", [-1, 5, 999, -100])
    def test_generate_invalid_sharpness(self, client, sharpness):
        response = client.post(
            "/api/generate",
            json={"keywords": "moon silence snow", "language": "en", "sharpness": sharpness},
        )
        assert response.status_code == 422


class TestGenerateModeration:
    def test_generate_moderation_blocked(self, client, valid_request, mock_moderation_block):
        response = client.post("/api/generate", json=valid_request)
        assert response.status_code == 400
        assert response.json()["code"] == "content_policy_violation"

    def test_generate_moderation_unavailable(self, client, valid_request, mock_moderation_unavailable):
        response = client.post("/api/generate", json=valid_request)
        assert response.status_code == 502
        assert response.json()["code"] == "moderation_unavailable"


class TestGenerateOpenAIError:
    def test_generate_openai_error(self, client, valid_request, mock_moderation_pass, mock_openai_error):
        response = client.post("/api/generate", json=valid_request)
        assert response.status_code == 502
        assert response.json()["code"] == "openai_api_error"
