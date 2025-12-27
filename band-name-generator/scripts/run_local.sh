#!/usr/bin/env bash
set -euo pipefail
venv=.venv
python3 -m venv "$venv"
source "$venv/bin/activate"
python -m pip install --upgrade pip
pip install -r requirements.txt

echo "Running tests..."
python -m pytest -q

echo "Starting Flask (fallback used if GOOGLE_AI_API_KEY is not set)"
export FLASK_APP=app.py
export FLASK_ENV=development
flask run --host=127.0.0.1 --port=5000
