"""Unit tests for utility functions (count_significant_words, clean_haiku_response)."""

import pytest
from app.routes import count_significant_words, clean_haiku_response


class TestCountSignificantWords:
    """count_significant_words: words >3 chars are significant."""

    def test_zero_significant(self):
        assert count_significant_words("") == 0
        assert count_significant_words("a be ce") == 0
        assert count_significant_words("и в на") == 0

    def test_two_significant(self):
        assert count_significant_words("moon sun") == 0  # all ≤3
        assert count_significant_words("луна мир") == 1   # луна=4 → 1
        assert count_significant_words("a bc def ghij") == 1
        assert count_significant_words("word") == 1

    def test_exactly_three_significant(self):
        assert count_significant_words("луна тишина снег") == 3
        assert count_significant_words("moon silence snow") == 3
        assert count_significant_words("один два три четыре") == 1  # only четыре ≥4

    def test_exactly_seven_significant(self):
        text = "одиннадцать двенадцать тринадцать четырнадцать пятнадцать шестнадцать семнадцать"
        assert count_significant_words(text) == 7

    def test_eight_significant(self):
        text = "одиннадцать двенадцать тринадцать четырнадцать пятнадцать шестнадцать семнадцать восемнадцать"
        assert count_significant_words(text) == 8

    def test_newline_separated(self):
        assert count_significant_words("луна\nтишина\nснег") == 3

    def test_short_words_filtered(self):
        """Prepositions/particles ≤3 are ignored in count."""
        text = "и в на луна тишина снег под"
        assert count_significant_words(text) == 3  # луна, тишина, снег


class TestCleanHaikuResponse:
    """clean_haiku_response: strip quotes, limit to 3 non-empty lines."""

    def test_three_lines(self):
        raw = "line one\nline two\nline three"
        assert clean_haiku_response(raw) == "line one\nline two\nline three"

    def test_more_than_three_lines(self):
        raw = "line 1\nline 2\nline 3\nline 4\nline 5"
        result = clean_haiku_response(raw)
        lines = result.split("\n")
        assert len(lines) == 3

    def test_leading_trailing_whitespace(self):
        raw = "  line one  \n  line two  \n  line three  "
        assert clean_haiku_response(raw) == "line one\nline two\nline three"

    def test_empty_lines_removed(self):
        raw = "line one\n\n\nline two\nline three"
        assert clean_haiku_response(raw) == "line one\nline two\nline three"

    def test_all_empty_lines(self):
        assert clean_haiku_response("\n\n\n") == ""

    def test_quotes_stripped(self):
        raw = '"line one"\n"line two"\n"line three"'
        assert clean_haiku_response(raw) == "line one\nline two\nline three"

    def test_mixed_quotes(self):
        raw = "«line one»\n„line two“\n'line three'"
        assert clean_haiku_response(raw) == "line one\nline two\nline three"
