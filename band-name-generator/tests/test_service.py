import os
import pytest
import types
from services import generative


def test_fallback_when_no_key():
    # Ensure no API key in environment
    if 'GOOGLE_AI_API_KEY' in os.environ:
        del os.environ['GOOGLE_AI_API_KEY']
    names = generative.generate_band_names('space', 'synthwave', 5, api_key=None)
    assert len(names) == 5


class DummyResponse:
    def __init__(self, text=None, candidates=None):
        self.text = text
        self.candidates = candidates


def test_parse_model_json_candidate(monkeypatch):
    # Mock the genai module and its generate_text function
    fake_genai = types.SimpleNamespace()

    def fake_configure(api_key=None):
        assert api_key == 'dummy'

    def fake_generate_text(model=None, prompt=None, temperature=None, max_output_tokens=None):
        return DummyResponse(candidates=[types.SimpleNamespace(content='["Alpha","Beta"]')])

    fake_genai.configure = fake_configure
    fake_genai.generate_text = fake_generate_text

    monkeypatch.setattr(generative, 'genai', fake_genai)
    monkeypatch.setattr(generative, 'HAS_GENAI', True)

    names = generative.generate_band_names('ocean', 'indie', 4, api_key='dummy')
    assert 'Alpha' in names
    assert 'Beta' in names


def test_parse_model_text_field(monkeypatch):
    fake_genai = types.SimpleNamespace()

    def fake_configure(api_key=None):
        assert api_key == 'dummy'

    def fake_generate_text(model=None, prompt=None, temperature=None, max_output_tokens=None):
        return DummyResponse(text='1. Solar Tide\n2. Moon Signal')

    fake_genai.configure = fake_configure
    fake_genai.generate_text = fake_generate_text

    monkeypatch.setattr(generative, 'genai', fake_genai)
    monkeypatch.setattr(generative, 'HAS_GENAI', True)

    names = generative.generate_band_names('space', 'ambient', 2, api_key='dummy')
    assert 'Solar Tide' in names
    assert 'Moon Signal' in names
