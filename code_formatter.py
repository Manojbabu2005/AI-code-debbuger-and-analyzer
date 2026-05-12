"""
Code Formatter — Auto-format code using black/autopep8 for Python
and regex-based formatting for Java/C++.
"""

import re


def format_code(code, language=None):
    """Format code based on language."""
    if not language:
        language = _detect_lang(code)

    if language == "python":
        return _format_python(code)
    elif language == "java":
        return _format_java(code)
    elif language == "cpp":
        return _format_cpp(code)
    return {"formatted_code": code, "changes": [], "language": language}


def _detect_lang(code):
    c = code.lower()
    if "public class" in c or "system.out" in c:
        return "java"
    if "#include" in c and ("iostream" in c or "stdio" in c):
        return "cpp"
    return "python"


def _format_python(code):
    """Format Python code using black, with autopep8 fallback."""
    changes = []
    try:
        import black
        formatted = black.format_str(code, mode=black.Mode(line_length=88))
        if formatted != code:
            changes.append("Formatted with Black (PEP 8 compliant)")
        return {"formatted_code": formatted, "changes": changes, "language": "python"}
    except Exception:
        pass

    try:
        import autopep8
        formatted = autopep8.fix_code(code)
        if formatted != code:
            changes.append("Formatted with autopep8 (PEP 8 compliant)")
        return {"formatted_code": formatted, "changes": changes, "language": "python"}
    except Exception:
        pass

    # Manual fallback
    lines = code.split("\n")
    formatted_lines = []
    for line in lines:
        # Fix trailing whitespace
        cleaned = line.rstrip()
        if cleaned != line:
            changes.append("Removed trailing whitespace")
        formatted_lines.append(cleaned)
    return {"formatted_code": "\n".join(formatted_lines), "changes": changes or ["No changes needed"], "language": "python"}


def _format_java(code):
    """Format Java code with proper indentation."""
    changes = []
    lines = code.split("\n")
    formatted = []
    indent = 0

    for line in lines:
        stripped = line.strip()
        if not stripped:
            formatted.append("")
            continue

        if stripped.startswith("}"):
            indent = max(0, indent - 1)

        new_line = "    " * indent + stripped
        if new_line != line:
            changes.append(f"Fixed indentation")
        formatted.append(new_line)

        if stripped.endswith("{"):
            indent += 1

    if changes:
        changes = list(set(changes))
    else:
        changes = ["No changes needed"]

    return {"formatted_code": "\n".join(formatted), "changes": changes, "language": "java"}


def _format_cpp(code):
    """Format C++ code with proper indentation."""
    changes = []
    lines = code.split("\n")
    formatted = []
    indent = 0

    for line in lines:
        stripped = line.strip()
        if not stripped:
            formatted.append("")
            continue

        if stripped.startswith("}"):
            indent = max(0, indent - 1)

        new_line = "    " * indent + stripped
        if new_line != line:
            changes.append("Fixed indentation")
        formatted.append(new_line)

        if stripped.endswith("{"):
            indent += 1

    if changes:
        changes = list(set(changes))
    else:
        changes = ["No changes needed"]

    return {"formatted_code": "\n".join(formatted), "changes": changes, "language": "cpp"}
