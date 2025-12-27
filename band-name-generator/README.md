# Band Name Generator (Flask) 🎸 — v1.0.0

A small Flask app that generates creative band names from a **Theme** and **Genre** using Google AI Studio (Generative models). This repository was created as a course exercise to demonstrate prompt design, safe API integration, and validation of generated outputs.

---

## ✅ Features
- Simple web UI to choose **Theme** and **Genre**, request 1–20 names
- Backend API that calls Google AI Studio (if API key & client available) and robust local fallback
- Prompt design and validation: ensures names ≤ 3 words, max length, uniqueness
- Unit tests including mocked model responses
- Dockerfile for easy deployment

---

## 🔧 Architecture & files
- `app.py` — Flask app and endpoints
- `services/generative.py` — core generation and validation logic
- `templates/index.html` — minimal web UI
- `tests/` — unit tests (10 tests, all pass)
- `Dockerfile` — container image build
- `README.md`, `REPORT.md` — documentation and report

---

## ⚠️ Security: API key handling (IMPORTANT)
You shared an API key earlier in chat. **Revoke that key immediately** in Google Cloud Console and create a new one. Do **not** commit keys to source control and do **not** paste keys into chats.

How to revoke and rotate a key (short):
1. Open Google Cloud Console → APIs & Services → Credentials.
2. Find the API key and **Delete** or **Restrict** it (set referrers or IP restrictions).
3. Create a new API key, restrict it, and store it in your local `.env` or a secrets manager.
4. Set the key locally as `GOOGLE_AI_API_KEY` (see `.env.example`).

---

## Prompt design & behavior
The server constructs a prompt like:

```
Generate {count} short, memorable band names inspired by the theme '{theme}' and genre '{genre}'. Keep names ≤ 3 words, avoid profanity, ensure uniqueness. Return as a JSON array of strings. Example: ["X", "Y"]
```

Validation rules applied:
- Max 3 words per name
- Max length 30 characters
- Unique names only
- Count is clamped to 1..20

These rules are enforced in `services/generative.py`.

---

## Usage — local (quick)
1. Create virtualenv and install:

```bash
python -m venv .venv
.venv\Scripts\activate  # Windows
pip install -r requirements.txt
```

2. Copy `.env.example` to `.env` and set `GOOGLE_AI_API_KEY` if you have a key

3. Run locally:

```bash
flask run
```

4. Open http://127.0.0.1:5000/

If you don't set the key or the client package isn't installed, the app will use a deterministic fallback generator.

---

## Tests
Run the test suite:

```bash
pytest -q
```

All tests currently pass (10 tests): endpoint behavior, parsing, fallback, validation, and mocked model responses.

---

## Deployment
The repo includes a `Dockerfile`. Example build & run:

```bash
docker build -t band-name-generator .
docker run -p 5000:5000 --env GOOGLE_AI_API_KEY=your_key band-name-generator
```

For production use, prefer Cloud Run / GCP with secrets manager to store the API key.

---

## Report & Submission
See `REPORT.md` for a short PDF-ready report that summarizes the prompt experiments, evaluation, and conclusions for course submission. A PDF version `report.pdf` is included in the repository.

If you want to regenerate the PDF locally you can convert with pandoc if installed:

```bash
pandoc REPORT.md -o report.pdf
```

## For instructors
There's a short one-page guide `INSTRUCTOR.md` with step-by-step instructions to run and test the app locally (no API key required — the app uses a fallback generator for offline testing). There are also convenience scripts in `scripts/`:
- `scripts/run_local.ps1` — PowerShell helper (Windows)
- `scripts/run_local.sh` — Bash helper (macOS / Linux)

Use these tools to make the app testing and grading quick and simple.
---

## Next steps (optional)
- Improve UI (copy-to-clipboard, name copy/download) — **Done**
- Add options for including a one-line description for each name
- Add rate limiting and caching for model calls

---

## License & credits
MIT — use and adapt for your course project.

---

If you'd like, I can also generate a PDF `report.pdf` from `REPORT.md` for direct upload to your course platform.