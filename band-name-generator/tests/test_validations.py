import types
import pytest
from services import generative


def test_sanitization_and_limits(monkeypatch):
    # Mock _call_model to return names including invalid long ones and duplicates
    def fake_call(prompt, api_key):
        return '["One Two Three", "Too Many Words In This Name", "One Two Three", "Short Name"]'

    monkeypatch.setattr(generative, '_call_model', fake_call)

    names = generative.generate_band_names('theme', 'genre', 3, api_key='dummy')
    assert len(names) == 3
    # All names have at most MAX_NAME_WORDS words
    for n in names:
        assert len(n.split()) <= generative.MAX_NAME_WORDS

    # Ensure uniqueness
    assert len(names) == len(set(names))


def test_fill_from_fallback_when_model_invalid(monkeypatch):
    # Model returns only invalid names
    def fake_call(prompt, api_key):
        return '["This name has way too many words to be valid indeed", "Another invalid long name over limit"]'

    monkeypatch.setattr(generative, '_call_model', fake_call)
    # Provide a deterministic fallback
    monkeypatch.setattr(generative, '_fallback_generate', lambda theme, genre, count, seed=None: ["Neon Echo", "Velvet Drive", "Crimson Sky"])

    names = generative.generate_band_names('theme', 'genre', 3, api_key='dummy')
    assert len(names) == 3
    assert all(len(n.split()) <= generative.MAX_NAME_WORDS for n in names)
