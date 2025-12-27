# Band Name Generator — Project Report

## Objective
Build a small web application that demonstrates practical use of generative models (LLMs) by producing band names based on user-provided *theme* and *genre*. The project should show prompt design, input sanitization, testing and secure API usage.

## Design
- Backend: Flask app exposes `/generate` endpoint. Core logic in `services/generative.py`.
- Frontend: Minimal single-page HTML that posts theme/genre to backend.
- Integration: Google AI Studio generative model (optional, via `GOOGLE_AI_API_KEY`). Local fallback implemented for offline/testing.
- Validation: Names restricted to ≤ 3 words and ≤ 30 characters and must be unique.

## Prompt engineering
Tried a concise instruction style asking for JSON array of strings. Example prompt:

```
Generate 6 short, memorable band names inspired by the theme 'space' and genre 'synthwave'. Keep names ≤ 3 words, avoid profanity, ensure uniqueness. Return as a JSON array of strings. Example: ["X", "Y"]
```

Rationale: Asking for JSON makes parsing reliable and explicit constraints (word count, profanity) reduce post-processing.

## Experiments
- Mocked model outputs were tested (JSON candidate, `text` field, newline lists). The parsing logic handles these formats.
- When the model output contains invalid names (too long or too many words), fallback generation fills the remainder.

## Tests and results
- Unit tests cover: fallback behavior, parsing logic, validation & sanitation, endpoint behavior, and mocked model responses.
- Current test suite: 10 tests, all passing locally.

## Limitations
- The project uses a simple deterministic fallback generator; future work could use more sophisticated grammar-based generation.
- No rate-limiting or quotas implemented; in production you should add caching and request throttling.

## Security and ethics
- API key must be stored securely (environment variables or secret manager).
- Avoid sending private or sensitive data to generative services.

## How to generate a PDF for submission
If your course requires a PDF report, convert with pandoc:

```bash
pandoc REPORT.md -o report.pdf
```

---

## Files to submit
- `app.py`, `services/generative.py`, `templates/index.html`, `tests/`, `Dockerfile`, `README.md`, `REPORT.md` (or PDF)

---

## Conclusions
The project demonstrates practical prompt engineering, safe API integration and validation techniques appropriate for a short course assignment. It is ready to be pushed to GitHub and submitted with `.md` or PDF report files.