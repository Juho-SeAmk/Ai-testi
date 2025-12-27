import os
import json
from typing import List, Optional

# Try importing Google Generative AI client if available
try:
    import google.generativeai as genai
    HAS_GENAI = True
except Exception:
    genai = None
    HAS_GENAI = False

API_KEY_ENV = "GOOGLE_AI_API_KEY"

ADJECTIVES = ["Neon", "Broken", "Silent", "Crimson", "Electric", "Astral", "Velvet", "Frozen", "Golden"]
NOUNS = ["Ritual", "Sky", "Echo", "Rangers", "Union", "Signals", "Drive", "Engine", "Voyage"]


import random


def _fallback_generate(theme: str, genre: str, count: int = 10, seed: Optional[int] = None) -> List[str]:
    """Generate simple but varied fallback names.

    Uses a local Random instance so behavior can be deterministic when a seed is provided (useful for tests).
    The generator mixes adjectives, nouns, and infuses parts of theme/genre to increase variety.
    """
    rnd = random.Random(seed)

    theme_tokens = [t for t in ''.join(c if c.isalnum() else ' ' for c in (theme or '')).split() if t]
    genre_tokens = [t for t in ''.join(c if c.isalnum() else ' ' for c in (genre or '')).split() if t]

    pool_adj = ADJECTIVES[:]
    pool_noun = NOUNS[:]

    # Expand pools slightly with theme/genre tokens
    for t in theme_tokens + genre_tokens:
        cap = t.capitalize()
        if cap not in pool_adj:
            pool_adj.append(cap)
        if cap not in pool_noun:
            pool_noun.append(cap)

    names = set()
    attempts = 0
    while len(names) < count and attempts < count * 20:
        # pick pattern
        pattern = rnd.choice(['A N', 'A N', 'N', 'A N N', 'A'])
        parts = []
        for tok in pattern.split():
            if tok == 'A':
                parts.append(rnd.choice(pool_adj))
            elif tok == 'N':
                parts.append(rnd.choice(pool_noun))
        candidate = ' '.join(parts)

        # optionally append a short numeric or roman suffix with low probability
        if rnd.random() < 0.08:
            candidate = f"{candidate} {rnd.randint(2, 99)}"

        # sanitize & validate
        candidate = _sanitize_name(candidate)
        if _is_valid_name(candidate):
            names.add(candidate)
        attempts += 1

    # If not enough unique names, fall back to deterministic filler
    if len(names) < count:
        i = 0
        while len(names) < count and i < 500:
            a = ADJECTIVES[i % len(ADJECTIVES)]
            n = NOUNS[(i * 7) % len(NOUNS)]
            candidate = _sanitize_name(f"{a} {n}")
            if _is_valid_name(candidate):
                names.add(candidate)
            i += 1

    return list(names)[:count]


def _parse_names_from_model_output(text: str) -> List[str]:
    """Try to extract a list of names from model output.

    Handles JSON arrays, numbered lists, or newline-separated lists.
    """
    # Try JSON parse first
    try:
        parsed = json.loads(text)
        if isinstance(parsed, list):
            return [str(x) for x in parsed]
    except Exception:
        pass
    # Fallback: split by newlines and commas
    parts = [p.strip(' "').strip() for p in text.replace('\r', '').split('\n') if p.strip()]
    names = []
    for p in parts:
        # remove leading numbering like "1. Name"
        p = p.split('.', 1)[-1].strip() if p and p[0].isdigit() and '.' in p else p
        if p and p not in names:
            names.append(p)
    return names


def _call_model(prompt: str, api_key: Optional[str]):
    if not HAS_GENAI or not api_key:
        raise RuntimeError("Google Generative AI client not installed or API key missing")

    genai.configure(api_key=api_key)
    # Note: API shape may vary between client versions; attempt several common attributes
    response = genai.generate_text(model="text-bison-001", prompt=prompt, temperature=0.8, max_output_tokens=400)

    text = ""
    if hasattr(response, "candidates") and response.candidates:
        text = response.candidates[0].content
    elif hasattr(response, "text"):
        text = response.text
    else:
        text = str(response)
    return text


MAX_NAME_WORDS = 3
MAX_NAME_LEN = 30
MAX_COUNT = 20


def _sanitize_name(name: str) -> str:
    """Clean up whitespace and trim to maximum length."""
    if not name:
        return ''
    # Normalize whitespace and strip punctuation at ends
    s = ' '.join(name.split()).strip()
    s = s.strip(' .,-_')
    if len(s) > MAX_NAME_LEN:
        s = s[:MAX_NAME_LEN].rstrip()
    return s


def _is_valid_name(name: str) -> bool:
    if not name:
        return False
    if len(name.split()) > MAX_NAME_WORDS:
        return False
    if len(name) > MAX_NAME_LEN:
        return False
    return True


def generate_band_names(theme: str, genre: str, count: int = 6, api_key: Optional[str] = None, allow_fallback: bool = True, seed: Optional[int] = None) -> List[str]:
    """Generate band names using Google Generative API or fallback with validation.

    Ensures names are unique, <= MAX_NAME_WORDS words, and max length. Will attempt to fill
    from fallback generator if the model output does not provide enough valid names.
    """
    api_key = api_key or os.environ.get(API_KEY_ENV)
    # Clamp count to reasonable bounds
    count = max(1, min(count, MAX_COUNT))

    prompt = (f"Generate {count} short, memorable band names inspired by the theme '{theme}' "
              f"and genre '{genre}'. Keep names ≤ {MAX_NAME_WORDS} words, avoid profanity, ensure uniqueness. "
              "Return as a JSON array of strings. Example: [\"X\", \"Y\"]")

    # Try the model first
    try:
        text = _call_model(prompt, api_key)
        raw_names = _parse_names_from_model_output(text)
    except Exception:
        raw_names = []

    processed: List[str] = []
    for n in raw_names:
        s = _sanitize_name(n)
        if _is_valid_name(s) and s not in processed:
            processed.append(s)
        if len(processed) >= count:
            break

    # If not enough valid names, try to fill with fallback
    if len(processed) < count and allow_fallback:
        fallback_candidates = _fallback_generate(theme, genre, count * 3, seed=seed)
        for f in fallback_candidates:
            s = _sanitize_name(f)
            if _is_valid_name(s) and s not in processed:
                processed.append(s)
            if len(processed) >= count:
                break

    # If still not enough names, raise or return what we have depending on allow_fallback
    if len(processed) < count:
        if allow_fallback:
            return processed
        raise ValueError("Could not generate enough valid names")

    return processed[:count]
