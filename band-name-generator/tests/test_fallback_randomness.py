import services.generative as g


def test_fallback_varies_between_calls():
    a = g._fallback_generate('space', 'synthwave', 6)
    b = g._fallback_generate('space', 'synthwave', 6)
    # There is a small chance they match, but with the random generator it's extremely unlikely
    assert a != b


def test_fallback_is_deterministic_with_seed():
    a = g._fallback_generate('space', 'synthwave', 6, seed=42)
    b = g._fallback_generate('space', 'synthwave', 6, seed=42)
    assert a == b


def test_generate_band_names_seed_passthrough():
    a = g.generate_band_names('ocean', 'indie', 5, api_key=None, seed=123)
    b = g.generate_band_names('ocean', 'indie', 5, api_key=None, seed=123)
    assert a == b
