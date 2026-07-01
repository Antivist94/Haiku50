import pytest
from unittest.mock import patch, MagicMock

from app.services.moderation import check_moderation, ModerationUnavailableError


class TestCheckModeration:
    @patch("app.services.moderation.OpenAI")
    def test_check_moderation_clean(self, mock_openai):
        mock_client = MagicMock()
        mock_openai.return_value = mock_client
        mock_result = MagicMock()
        mock_result.flagged = False
        mock_client.moderations.create.return_value = MagicMock(results=[mock_result])

        result = check_moderation("clean text")

        assert result is True
        mock_client.moderations.create.assert_called_once_with(input="clean text")

    @patch("app.services.moderation.OpenAI")
    def test_check_moderation_flagged(self, mock_openai):
        mock_client = MagicMock()
        mock_openai.return_value = mock_client
        mock_result = MagicMock()
        mock_result.flagged = True
        mock_client.moderations.create.return_value = MagicMock(results=[mock_result])

        result = check_moderation("bad words")

        assert result is False

    @patch("app.services.moderation.OpenAI")
    def test_check_moderation_error(self, mock_openai):
        mock_client = MagicMock()
        mock_openai.return_value = mock_client
        mock_client.moderations.create.side_effect = Exception("API unavailable")

        with pytest.raises(ModerationUnavailableError):
            check_moderation("text")
