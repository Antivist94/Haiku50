import pytest
from unittest.mock import AsyncMock, MagicMock, patch

from app.services.moderation import check_moderation, ModerationUnavailableError


@pytest.fixture
def mock_openai_client():
    """Return a mock AsyncOpenAI instance, patched at the service level."""
    with patch("app.services.moderation.AsyncOpenAI") as mock_cls:
        mock_client = AsyncMock()
        mock_cls.return_value = mock_client
        yield mock_client


class TestCheckModeration:
    @pytest.mark.asyncio
    async def test_check_moderation_clean(self, mock_openai_client):
        mock_result = MagicMock()
        mock_result.flagged = False
        mock_openai_client.moderations.create = AsyncMock(return_value=MagicMock(results=[mock_result]))

        result = await check_moderation("clean text")

        assert result is True
        mock_openai_client.moderations.create.assert_called_once_with(input="clean text")

    @pytest.mark.asyncio
    async def test_check_moderation_flagged(self, mock_openai_client):
        mock_result = MagicMock()
        mock_result.flagged = True
        mock_openai_client.moderations.create = AsyncMock(return_value=MagicMock(results=[mock_result]))

        result = await check_moderation("bad words")

        assert result is False

    @pytest.mark.asyncio
    async def test_check_moderation_error(self, mock_openai_client):
        mock_openai_client.moderations.create = AsyncMock(side_effect=Exception("API unavailable"))

        with pytest.raises(ModerationUnavailableError):
            await check_moderation("text")

    @pytest.mark.asyncio
    @pytest.mark.parametrize("text", [
        "violence content",
        "hate speech",
        "self-harm content",
    ])
    async def test_check_moderation_various_flagged_inputs(self, mock_openai_client, text):
        mock_result = MagicMock()
        mock_result.flagged = True
        mock_openai_client.moderations.create = AsyncMock(return_value=MagicMock(results=[mock_result]))

        result = await check_moderation(text)

        assert result is False
