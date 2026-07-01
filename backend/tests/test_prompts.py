import pytest
from app.prompts import build_prompt, LANGUAGE_NAMES, SHARPNESS_INSTRUCTIONS


class TestBuildPrompt:
    def test_build_prompt_contains_keywords(self):
        prompt = build_prompt("луна тишина снег", "ru", 0)
        assert "луна тишина снег" in prompt

    def test_build_prompt_language_instruction(self):
        prompt = build_prompt("moon silence", "en", 0)
        assert "Language: English" in prompt

    def test_build_prompt_sharpness_instruction(self):
        prompt = build_prompt("test", "en", 4)
        for instruction in SHARPNESS_INSTRUCTIONS[4].split(". "):
            if instruction:
                assert instruction[:30] in prompt

    def test_language_name_exists_for_all_languages(self):
        for lang in LANGUAGE_NAMES:
            prompt = build_prompt("word", lang, 0)
            assert LANGUAGE_NAMES[lang] in prompt

    def test_sharpness_instruction_for_level_0(self):
        prompt = build_prompt("moon", "en", 0)
        assert "nature" in prompt.lower() or "transient" in prompt.lower()
