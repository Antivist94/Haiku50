import os

os.environ["OPENAI_API_KEY"] = "sk-test-fake-key"

import pytest
from unittest.mock import patch
from fastapi.testclient import TestClient

from app.main import app
from app.services.moderation import ModerationUnavailableError


client = TestClient(app)


class TestHealth:
    def test_health(self):
        response = client.get("/health")
        assert response.status_code == 200
        assert response.json() == {"status": "ok"}


class TestGenerate:
    @patch("app.routes.check_moderation")
    @patch("app.routes.generate_haiku")
    def test_generate_success(self, mock_generate, mock_moderation):
        mock_moderation.return_value = True
        mock_generate.return_value = "Тихий снегопад...\nЛуна в ночи застыла\nВетер молчит"

        response = client.post(
            "/api/generate",
            json={"keywords": "луна тишина снег", "language": "ru", "sharpness": 0},
        )

        assert response.status_code == 200
        data = response.json()
        assert data["haiku"] == "Тихий снегопад...\nЛуна в ночи застыла\nВетер молчит"
        assert data["language"] == "ru"
        assert data["sharpness"] == 0

    def test_generate_too_few_keywords(self):
        response = client.post(
            "/api/generate",
            json={"keywords": "луна", "language": "ru", "sharpness": 0},
        )
        assert response.status_code == 422
        assert response.json()["code"] == "too_few_keywords"

    def test_generate_too_many_keywords(self):
        response = client.post(
            "/api/generate",
            json={
                "keywords": "один два три четыре пять шесть семь восемь девять",
                "language": "ru",
                "sharpness": 0,
            },
        )
        assert response.status_code == 422
        assert response.json()["code"] == "too_many_keywords"

    def test_generate_invalid_language(self):
        response = client.post(
            "/api/generate",
            json={"keywords": "moon silence snow", "language": "fr", "sharpness": 0},
        )
        assert response.status_code == 422
        assert response.json()["code"] == "invalid_language"

    @pytest.mark.parametrize("sharpness", [-1, 5])
    def test_generate_invalid_sharpness(self, sharpness):
        response = client.post(
            "/api/generate",
            json={"keywords": "moon silence snow", "language": "en", "sharpness": sharpness},
        )
        assert response.status_code == 422

    @patch("app.routes.check_moderation")
    def test_generate_moderation_blocked(self, mock_moderation):
        mock_moderation.return_value = False

        response = client.post(
            "/api/generate",
            json={"keywords": "moon silence snow", "language": "en", "sharpness": 0},
        )
        assert response.status_code == 400
        assert response.json()["code"] == "content_policy_violation"

    @patch("app.routes.check_moderation")
    def test_generate_moderation_unavailable(self, mock_moderation):
        mock_moderation.side_effect = ModerationUnavailableError()

        response = client.post(
            "/api/generate",
            json={"keywords": "moon silence snow", "language": "en", "sharpness": 0},
        )
        assert response.status_code == 502
        assert response.json()["code"] == "moderation_unavailable"

    @patch("app.routes.check_moderation")
    @patch("app.routes.generate_haiku")
    def test_generate_openai_error(self, mock_generate, mock_moderation):
        mock_moderation.return_value = True
        mock_generate.side_effect = Exception("OpenAI error")

        response = client.post(
            "/api/generate",
            json={"keywords": "moon silence snow", "language": "en", "sharpness": 0},
        )
        assert response.status_code == 502
        assert response.json()["code"] == "openai_api_error"
