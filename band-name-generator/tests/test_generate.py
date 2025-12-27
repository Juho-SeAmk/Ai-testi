import os
import pytest
from services.generative import _fallback_generate, _parse_names_from_model_output


def test_fallback_generate_length():
    names = _fallback_generate('space', 'synthwave', 5)
    assert len(names) == 5
    assert len(set(names)) == 5


def test_parse_json_output():
    text = '["Galactic Echo", "Neon Drive"]'
    names = _parse_names_from_model_output(text)
    assert names == ["Galactic Echo", "Neon Drive"]


def test_parse_plain_text_output():
    text = "1. Galactic Echo\n2. Neon Drive"
    names = _parse_names_from_model_output(text)
    assert "Galactic Echo" in names
    assert "Neon Drive" in names
