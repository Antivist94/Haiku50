"""Unit tests for build_prompt()."""

import pytest
from app.prompts import build_prompt, LANGUAGE_NAMES, SHARPNESS_INSTRUCTIONS

ALL_LANGUAGES = list(LANGUAGE_NAMES.keys())
ALL_SHARPNESS = list(SHARPNESS_INSTRUCTIONS.keys())


class TestBuildPrompt:
    @pytest.mark.parametrize("lang", ALL_LANGUAGES)
    def test_language_name_present(self, lang):
        """Prompt contains the full language name for every supported language."""
        prompt = build_prompt("test word here", lang, 0)
        assert LANGUAGE_NAMES[lang] in prompt

    @pytest.mark.parametrize("sharpness", ALL_SHARPNESS)
    def test_sharpness_instruction_present(self, sharpness):
        """Prompt contains the sharpness instruction for every level."""
        prompt = build_prompt("test word here", "en", sharpness)
        instruction = SHARPNESS_INSTRUCTIONS[sharpness]
        # Check a distinctive prefix (first 40 chars) to avoid quote/whitespace issues
        assert instruction[:40] in prompt

    def test_keywords_present(self):
        """All user keywords appear verbatim in the prompt."""
        keywords = "moon silence snow wind"
        prompt = build_prompt(keywords, "en", 0)
        assert keywords in prompt

    def test_keywords_with_short_words(self):
        """Short words (prepositions) are also forwarded to the prompt."""
        keywords = "и в на луна тишина снег"
        prompt = build_prompt(keywords, "ru", 0)
        for w in keywords.split():
            assert w in prompt

    @pytest.mark.parametrize("lang,sharpness", [
        (lang, s) for lang in ALL_LANGUAGES for s in ALL_SHARPNESS
    ])
    def test_all_combinations(self, lang, sharpness):
        """Smoke test: every (language, sharpness) pair produces a valid prompt."""
        prompt = build_prompt("test word here", lang, sharpness)
        assert prompt
        assert LANGUAGE_NAMES[lang] in prompt
        assert SHARPNESS_INSTRUCTIONS[sharpness][:40] in prompt

    def test_traditional_aesthetic_for_level_0(self):
        prompt = build_prompt("moon", "en", 0)
        assert "nature" in prompt.lower() or "transient" in prompt.lower()
