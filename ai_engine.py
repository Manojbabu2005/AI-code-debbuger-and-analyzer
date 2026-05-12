"""
AI Engine — Google Gemini API integration for intelligent code analysis.
"""

import json
import re
import google.generativeai as genai
from config import (
    GEMINI_API_KEY, GEMINI_MODEL,
    ANALYZE_PROMPT, CHAT_PROMPT, CONVERT_PROMPT, EXPLAIN_PROMPT,
    TESTCASE_PROMPT, DEBUG_PROMPT, INTERVIEW_PROMPT, PLAGIARISM_PROMPT,
    FORMAT_PROMPT
)


def _get_model():
    if not GEMINI_API_KEY:
        raise ValueError("GEMINI_API_KEY not set. Set it as an environment variable.")
    genai.configure(api_key=GEMINI_API_KEY)
    return genai.GenerativeModel(GEMINI_MODEL)


def _parse_json_response(text):
    text = text.strip()
    if text.startswith("```"):
        text = re.sub(r'^```\w*\n?', '', text)
        text = re.sub(r'\n?```$', '', text)
        text = text.strip()
    try:
        return json.loads(text)
    except json.JSONDecodeError:
        pass
    match = re.search(r'\{[\s\S]*\}', text)
    if match:
        try:
            return json.loads(match.group())
        except json.JSONDecodeError:
            pass
    return {"raw_response": text, "parse_error": True}


def _detect_language(code):
    c = code.lower().strip()
    if "public class" in c or "public static void main" in c or "system.out.print" in c:
        return "java"
    if "#include" in c and ("<iostream>" in c or "<stdio.h>" in c or "cout" in c):
        return "cpp"
    if "std::" in c or "cout <<" in c or "cin >>" in c:
        return "cpp"
    return "python"


def _call_ai(prompt_template, code, language=None, **kwargs):
    if not language:
        language = _detect_language(code)
    try:
        model = _get_model()
        prompt = prompt_template.format(language=language, code=code, **kwargs)
        response = model.generate_content(prompt)
        return response.text, language
    except ValueError as e:
        return None, str(e)
    except Exception as e:
        return None, f"AI request failed: {str(e)}"


def ai_analyze(code, language=None):
    text, lang = _call_ai(ANALYZE_PROMPT, code, language)
    if text is None:
        return {"error": lang, "ai_powered": False}
    result = _parse_json_response(text)
    result["language"] = lang
    result["ai_powered"] = True
    return result


def ai_chat(code, question, history="", language=None):
    if not language:
        language = _detect_language(code)
    try:
        model = _get_model()
        prompt = CHAT_PROMPT.format(language=language, code=code, question=question, history=history)
        response = model.generate_content(prompt)
        return {"response": response.text, "ai_powered": True}
    except Exception as e:
        return {"error": str(e), "ai_powered": False}


def ai_convert(code, source_lang, target_lang):
    try:
        model = _get_model()
        prompt = CONVERT_PROMPT.format(source_lang=source_lang, target_lang=target_lang, code=code)
        response = model.generate_content(prompt)
        result = _parse_json_response(response.text)
        result["source_lang"] = source_lang
        result["target_lang"] = target_lang
        result["ai_powered"] = True
        return result
    except Exception as e:
        return {"error": str(e), "ai_powered": False}


def ai_explain(code, language=None):
    text, lang = _call_ai(EXPLAIN_PROMPT, code, language)
    if text is None:
        return {"error": lang, "ai_powered": False}
    return {"explanation": text, "language": lang, "ai_powered": True}


def ai_testcases(code, language=None):
    text, lang = _call_ai(TESTCASE_PROMPT, code, language)
    if text is None:
        return {"error": lang, "ai_powered": False}
    result = _parse_json_response(text)
    result["language"] = lang
    result["ai_powered"] = True
    return result


def ai_debug(code, language=None):
    text, lang = _call_ai(DEBUG_PROMPT, code, language)
    if text is None:
        return {"error": lang, "ai_powered": False}
    result = _parse_json_response(text)
    result["language"] = lang
    result["ai_powered"] = True
    return result


def ai_interview(code, language=None):
    text, lang = _call_ai(INTERVIEW_PROMPT, code, language)
    if text is None:
        return {"error": lang, "ai_powered": False}
    result = _parse_json_response(text)
    result["language"] = lang
    result["ai_powered"] = True
    return result


def ai_plagiarism(code, language=None):
    text, lang = _call_ai(PLAGIARISM_PROMPT, code, language)
    if text is None:
        return {"error": lang, "ai_powered": False}
    result = _parse_json_response(text)
    result["language"] = lang
    result["ai_powered"] = True
    return result


def ai_format(code, language=None):
    text, lang = _call_ai(FORMAT_PROMPT, code, language)
    if text is None:
        return {"error": lang, "ai_powered": False}
    result = _parse_json_response(text)
    result["language"] = lang
    result["ai_powered"] = True
    return result
