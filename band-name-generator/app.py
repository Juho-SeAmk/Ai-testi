import os
import json
from flask import Flask, request, render_template, jsonify
from dotenv import load_dotenv

load_dotenv()

app = Flask(__name__)

from services.generative import generate_band_names

API_KEY = os.environ.get("GOOGLE_AI_API_KEY")


@app.route('/')
def index():
    return render_template('index.html')


@app.route('/generate', methods=['POST'])
def generate():
    data = request.get_json() or request.form
    theme = data.get('theme', '').strip()
    genre = data.get('genre', '').strip()
    count = int(data.get('count', 6))
    # Clamp count to 1..20
    count = max(1, min(count, 20))

    if not theme and not genre:
        return jsonify({'error': 'Provide at least a theme or a genre'}), 400

    prompt = (f"Generate {count} short, memorable band names inspired by the theme '{theme}' "
              f"and genre '{genre}'. Keep names ≤ 3 words, avoid profanity, ensure uniqueness. "
              "Return as a JSON array of strings. Example: [\"X\", \"Y\"]")

    try:
        names = generate_band_names(theme, genre, count, api_key=API_KEY)
    except Exception:
        # As a last resort, return a simple fallback built into the service
        names = generate_band_names(theme, genre, count, api_key=None)

    return jsonify({'names': names[:count]})


if __name__ == '__main__':
    app.run(debug=True)
