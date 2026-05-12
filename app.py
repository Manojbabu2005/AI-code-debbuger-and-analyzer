"""
Flask API Server — Main entry point for the AI Code Reviewer & Debugger.
Serves the frontend and provides REST API endpoints for all features.
"""

from flask import Flask, render_template, request, jsonify
from flask_cors import CORS
from reviewer import review_code
from code_formatter import format_code
from config import GEMINI_API_KEY

app = Flask(__name__)
CORS(app)

# ─── Page Routes ─────────────────────────────────────────────────────────────

@app.route('/')
def index():
    return render_template('index.html')


# ─── API: Full Code Analysis ────────────────────────────────────────────────

@app.route('/api/analyze', methods=['POST'])
def api_analyze():
    data = request.get_json()
    code = data.get('code', '')
    language = data.get('language', None)

    if not code.strip():
        return jsonify({"error": "No code provided"}), 400

    # Try AI first, fall back to rule-based
    if GEMINI_API_KEY:
        try:
            from ai_engine import ai_analyze
            result = ai_analyze(code, language)
            if "error" not in result:
                return jsonify(result)
        except Exception:
            pass

    # Fallback to rule-based review
    result = review_code(code, language)
    return jsonify(result)


# ─── API: AI Chat ───────────────────────────────────────────────────────────

@app.route('/api/chat', methods=['POST'])
def api_chat():
    data = request.get_json()
    code = data.get('code', '')
    question = data.get('question', '')
    history = data.get('history', '')
    language = data.get('language', None)

    if not question.strip():
        return jsonify({"error": "No question provided"}), 400

    if GEMINI_API_KEY:
        try:
            from ai_engine import ai_chat
            return jsonify(ai_chat(code, question, history, language))
        except Exception as e:
            return jsonify({"error": str(e), "ai_powered": False})

    return jsonify({"error": "AI not configured. Set GEMINI_API_KEY.", "ai_powered": False})


# ─── API: Language Conversion ───────────────────────────────────────────────

@app.route('/api/convert', methods=['POST'])
def api_convert():
    data = request.get_json()
    code = data.get('code', '')
    source_lang = data.get('source_lang', 'python')
    target_lang = data.get('target_lang', 'java')

    if not code.strip():
        return jsonify({"error": "No code provided"}), 400

    if GEMINI_API_KEY:
        try:
            from ai_engine import ai_convert
            return jsonify(ai_convert(code, source_lang, target_lang))
        except Exception as e:
            return jsonify({"error": str(e), "ai_powered": False})

    return jsonify({"error": "AI not configured. Set GEMINI_API_KEY.", "ai_powered": False})


# ─── API: Code Explanation ──────────────────────────────────────────────────

@app.route('/api/explain', methods=['POST'])
def api_explain():
    data = request.get_json()
    code = data.get('code', '')
    language = data.get('language', None)

    if not code.strip():
        return jsonify({"error": "No code provided"}), 400

    if GEMINI_API_KEY:
        try:
            from ai_engine import ai_explain
            return jsonify(ai_explain(code, language))
        except Exception as e:
            return jsonify({"error": str(e), "ai_powered": False})

    return jsonify({"error": "AI not configured. Set GEMINI_API_KEY.", "ai_powered": False})


# ─── API: Code Formatting ──────────────────────────────────────────────────

@app.route('/api/format', methods=['POST'])
def api_format():
    data = request.get_json()
    code = data.get('code', '')
    language = data.get('language', None)

    if not code.strip():
        return jsonify({"error": "No code provided"}), 400

    result = format_code(code, language)
    return jsonify(result)


# ─── API: Test Case Generation ──────────────────────────────────────────────

@app.route('/api/testcases', methods=['POST'])
def api_testcases():
    data = request.get_json()
    code = data.get('code', '')
    language = data.get('language', None)

    if not code.strip():
        return jsonify({"error": "No code provided"}), 400

    if GEMINI_API_KEY:
        try:
            from ai_engine import ai_testcases
            return jsonify(ai_testcases(code, language))
        except Exception as e:
            return jsonify({"error": str(e), "ai_powered": False})

    return jsonify({"error": "AI not configured. Set GEMINI_API_KEY.", "ai_powered": False})


# ─── API: Debug Mode ────────────────────────────────────────────────────────

@app.route('/api/debug', methods=['POST'])
def api_debug():
    data = request.get_json()
    code = data.get('code', '')
    language = data.get('language', None)

    if not code.strip():
        return jsonify({"error": "No code provided"}), 400

    if GEMINI_API_KEY:
        try:
            from ai_engine import ai_debug
            return jsonify(ai_debug(code, language))
        except Exception as e:
            return jsonify({"error": str(e), "ai_powered": False})

    return jsonify({"error": "AI not configured. Set GEMINI_API_KEY.", "ai_powered": False})


# ─── API: Interview Mode ────────────────────────────────────────────────────

@app.route('/api/interview', methods=['POST'])
def api_interview():
    data = request.get_json()
    code = data.get('code', '')
    language = data.get('language', None)

    if not code.strip():
        return jsonify({"error": "No code provided"}), 400

    if GEMINI_API_KEY:
        try:
            from ai_engine import ai_interview
            return jsonify(ai_interview(code, language))
        except Exception as e:
            return jsonify({"error": str(e), "ai_powered": False})

    return jsonify({"error": "AI not configured. Set GEMINI_API_KEY.", "ai_powered": False})


# ─── API: Plagiarism Check ──────────────────────────────────────────────────

@app.route('/api/plagiarism', methods=['POST'])
def api_plagiarism():
    data = request.get_json()
    code = data.get('code', '')
    language = data.get('language', None)

    if not code.strip():
        return jsonify({"error": "No code provided"}), 400

    if GEMINI_API_KEY:
        try:
            from ai_engine import ai_plagiarism
            return jsonify(ai_plagiarism(code, language))
        except Exception as e:
            return jsonify({"error": str(e), "ai_powered": False})

    return jsonify({"error": "AI not configured. Set GEMINI_API_KEY.", "ai_powered": False})


# ─── API: Status Check ──────────────────────────────────────────────────────

@app.route('/api/status', methods=['GET'])
def api_status():
    return jsonify({
        "status": "running",
        "ai_enabled": bool(GEMINI_API_KEY),
        "supported_languages": ["python", "java", "cpp"]
    })


# ─── API: Set API Key (runtime) ─────────────────────────────────────────────

@app.route('/api/set-key', methods=['POST'])
def api_set_key():
    import config
    data = request.get_json()
    key = data.get('key', '')
    if key:
        config.GEMINI_API_KEY = key
        import os
        os.environ["GEMINI_API_KEY"] = key
        return jsonify({"status": "ok", "message": "API key set successfully"})
    return jsonify({"error": "No key provided"}), 400


if __name__ == '__main__':
    app.run(debug=True, port=5001)