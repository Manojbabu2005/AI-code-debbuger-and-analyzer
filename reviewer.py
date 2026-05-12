"""
Enhanced rule-based code reviewer — fallback when AI is unavailable.
Supports Python, Java, and C++ with pattern-based error detection.
"""

import re


def _detect_language(code):
    c = code.lower().strip()
    if "public class" in c or "public static void main" in c or "system.out.print" in c:
        return "java"
    if "#include" in c and ("<iostream>" in c or "<stdio.h>" in c):
        return "cpp"
    if "std::" in c or "cout <<" in c:
        return "cpp"
    return "python"


def review_code(code, language=None):
    if not language:
        language = _detect_language(code)

    response = {
        "errors": [],
        "suggestions": [],
        "fixed_code": code,
        "quality": {"score": 7.0, "duplication": "Not analyzed", "naming": "Not analyzed",
                     "structure": "Not analyzed", "maintainability": "Not analyzed"},
        "complexity": {"time": "Unknown", "space": "Unknown", "explanation": "Rule-based analysis limited"},
        "summary": {"total_errors": 0, "total_warnings": 0, "total_suggestions": 0, "overall_assessment": ""},
        "language": language,
        "ai_powered": False
    }

    lines = code.split("\n")
    fixed_lines = list(lines)

    if language == "python":
        _review_python(lines, fixed_lines, response)
    elif language == "java":
        _review_java(lines, fixed_lines, response)
    elif language == "cpp":
        _review_cpp(lines, fixed_lines, response)

    response["fixed_code"] = "\n".join(fixed_lines)
    response["summary"]["total_errors"] = len([e for e in response["errors"] if e.get("severity") == "error"])
    response["summary"]["total_warnings"] = len([e for e in response["errors"] if e.get("severity") == "warning"])
    response["summary"]["total_suggestions"] = len(response["suggestions"])
    total_issues = response["summary"]["total_errors"] + response["summary"]["total_warnings"]
    response["quality"]["score"] = max(1.0, 10.0 - total_issues * 1.5)
    response["summary"]["overall_assessment"] = (
        "Code looks good!" if total_issues == 0
        else f"Found {total_issues} issue(s) that need attention."
    )

    return response


def _review_python(lines, fixed_lines, response):
    """Review Python code for common issues."""
    import ast
    code = "\n".join(lines)

    # Syntax check
    try:
        ast.parse(code)
    except SyntaxError as e:
        response["errors"].append({
            "line": e.lineno or 1,
            "type": "syntax",
            "severity": "error",
            "message": f"Syntax Error: {e.msg}",
            "fix": "Check syntax at the indicated line"
        })

    for i, line in enumerate(lines, 1):
        stripped = line.strip()
        if not stripped or stripped.startswith("#"):
            continue

        # Missing colon after control statements
        if re.match(r'^(for |if |elif |while |else|def |class |try|except|finally)', stripped):
            if not stripped.endswith(":") and not stripped.endswith(":\\"):
                response["errors"].append({
                    "line": i, "type": "syntax", "severity": "error",
                    "message": f"Missing ':' at end of statement",
                    "fix": f"{stripped}:"
                })
                fixed_lines[i-1] = line + ":"

        # Assignment in condition (== vs =)
        if_match = re.match(r'if\s+(\w+)\s*=\s*(?!=)', stripped)
        if if_match and "==" not in stripped and "!=" not in stripped:
            response["errors"].append({
                "line": i, "type": "logical", "severity": "warning",
                "message": "Possible assignment in condition — did you mean '=='?",
                "fix": stripped.replace("=", "==", 1)
            })

        # Infinite loop detection
        if stripped == "while True:" and i < len(lines):
            has_break = any("break" in lines[j] for j in range(i, min(i+20, len(lines))))
            if not has_break:
                response["errors"].append({
                    "line": i, "type": "logical", "severity": "warning",
                    "message": "Potential infinite loop — no 'break' found",
                    "fix": "Add a break condition inside the loop"
                })

        # Unused variable detection (simple)
        var_match = re.match(r'^(\w+)\s*=\s*.+', stripped)
        if var_match and not stripped.startswith("def ") and not stripped.startswith("class "):
            var_name = var_match.group(1)
            rest = "\n".join(lines[i:])
            if var_name not in rest and var_name != "_":
                response["suggestions"].append({
                    "line": i, "category": "readability",
                    "message": f"Variable '{var_name}' appears unused after assignment",
                    "improved_code": ""
                })

    # Complexity estimation
    loop_count = sum(1 for l in lines if re.match(r'\s*(for |while )', l.strip()))
    nested = _count_nesting(lines)
    if nested >= 2:
        response["complexity"]["time"] = f"O(n^{nested})"
    elif loop_count > 0:
        response["complexity"]["time"] = "O(n)"
    else:
        response["complexity"]["time"] = "O(1)"
    response["complexity"]["space"] = "O(n)" if any("[]" in l or "list(" in l or "{}" in l for l in lines) else "O(1)"


def _review_java(lines, fixed_lines, response):
    """Review Java code for common issues."""
    open_braces = 0
    close_braces = 0

    for i, line in enumerate(lines, 1):
        stripped = line.strip()
        if not stripped or stripped.startswith("//") or stripped.startswith("/*"):
            continue

        # Missing semicolon
        if (stripped and not stripped.endswith(";") and not stripped.endswith("{")
                and not stripped.endswith("}") and not stripped.endswith("*/")
                and "class " not in stripped and "if" not in stripped.split("(")[0]
                and "for" not in stripped.split("(")[0] and "while" not in stripped.split("(")[0]
                and "else" not in stripped and not stripped.startswith("@")
                and not stripped.startswith("import") == False):
            if not stripped.startswith("import") or not stripped.endswith(";"):
                if "=" in stripped or "return" in stripped or "System." in stripped or stripped.startswith("int ") or stripped.startswith("String "):
                    fixed_lines[i-1] = line.rstrip() + ";"
                    response["errors"].append({
                        "line": i, "type": "syntax", "severity": "error",
                        "message": "Missing semicolon",
                        "fix": stripped + ";"
                    })

        # Fix common typos
        if "printn(" in stripped or "pringln(" in stripped:
            fixed_lines[i-1] = line.replace("printn(", "println(").replace("pringln(", "println(")
            response["errors"].append({
                "line": i, "type": "syntax", "severity": "error",
                "message": "Typo in method name",
                "fix": "Use 'println' instead"
            })

        # == vs = in conditions
        if re.match(r'\s*if\s*\(.*[^!=<>]=[^=].*\)', stripped):
            response["errors"].append({
                "line": i, "type": "logical", "severity": "warning",
                "message": "Assignment in condition — did you mean '=='?",
                "fix": "Use '==' for comparison"
            })

        open_braces += stripped.count("{")
        close_braces += stripped.count("}")

    # Fix missing closing braces
    while close_braces < open_braces:
        fixed_lines.append("}")
        close_braces += 1
        response["errors"].append({
            "line": len(lines), "type": "syntax", "severity": "error",
            "message": "Missing closing '}'",
            "fix": "Add closing brace"
        })

    loop_count = sum(1 for l in lines if re.match(r'\s*(for|while)\s*\(', l.strip()))
    nested = _count_nesting(lines)
    response["complexity"]["time"] = f"O(n^{nested})" if nested >= 2 else ("O(n)" if loop_count else "O(1)")
    response["complexity"]["space"] = "O(n)" if any("[]" in l or "ArrayList" in l or "new " in l for l in lines) else "O(1)"


def _review_cpp(lines, fixed_lines, response):
    """Review C++ code for common issues."""
    open_braces = 0
    close_braces = 0

    for i, line in enumerate(lines, 1):
        stripped = line.strip()
        if not stripped or stripped.startswith("//") or stripped.startswith("#"):
            continue

        # Missing semicolon
        if (stripped and not stripped.endswith(";") and not stripped.endswith("{")
                and not stripped.endswith("}") and "if" not in stripped.split("(")[0]
                and "for" not in stripped.split("(")[0] and "while" not in stripped.split("(")[0]
                and "else" not in stripped and "class" not in stripped
                and "struct" not in stripped):
            if "return" in stripped or "cout" in stripped or "cin" in stripped or "=" in stripped:
                fixed_lines[i-1] = line.rstrip() + ";"
                response["errors"].append({
                    "line": i, "type": "syntax", "severity": "error",
                    "message": "Missing semicolon",
                    "fix": stripped + ";"
                })

        # Missing #include
        if "cout" in stripped or "cin" in stripped:
            if not any("#include <iostream>" in l or "#include<iostream>" in l for l in lines):
                response["suggestions"].append({
                    "line": 1, "category": "best_practice",
                    "message": "Missing '#include <iostream>' for cout/cin usage",
                    "improved_code": "#include <iostream>"
                })

        # using namespace std check
        if "std::cout" not in "\n".join(lines) and "using namespace std" not in "\n".join(lines):
            if "cout" in stripped:
                response["suggestions"].append({
                    "line": 1, "category": "best_practice",
                    "message": "Add 'using namespace std;' or use 'std::cout'",
                    "improved_code": "using namespace std;"
                })

        open_braces += stripped.count("{")
        close_braces += stripped.count("}")

    while close_braces < open_braces:
        fixed_lines.append("}")
        close_braces += 1
        response["errors"].append({
            "line": len(lines), "type": "syntax", "severity": "error",
            "message": "Missing closing '}'",
            "fix": "Add closing brace"
        })

    loop_count = sum(1 for l in lines if re.match(r'\s*(for|while)\s*\(', l.strip()))
    nested = _count_nesting(lines)
    response["complexity"]["time"] = f"O(n^{nested})" if nested >= 2 else ("O(n)" if loop_count else "O(1)")
    response["complexity"]["space"] = "O(n)" if any("[]" in l or "vector" in l or "new " in l for l in lines) else "O(1)"


def _count_nesting(lines):
    """Count maximum nesting depth of loops."""
    max_depth = 0
    current_depth = 0
    for line in lines:
        stripped = line.strip()
        if re.match(r'(for |while )', stripped):
            current_depth += 1
            max_depth = max(max_depth, current_depth)
        if "}" in stripped or (stripped and not stripped.endswith(":") and current_depth > 0):
            pass
    # Simple indent-based nesting for Python
    indent_depths = []
    for line in lines:
        if re.match(r'\s*(for |while )', line):
            indent = len(line) - len(line.lstrip())
            indent_depths.append(indent)
    if indent_depths:
        unique_indents = len(set(indent_depths))
        return min(unique_indents, 3)
    return max_depth if max_depth > 0 else (1 if any(re.match(r'\s*(for|while)', l.strip()) for l in lines) else 0)