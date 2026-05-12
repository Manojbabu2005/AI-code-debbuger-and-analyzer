"""
Configuration module for AI Code Reviewer & Debugger.
Handles API keys, model settings, and application configuration.
"""

import os

# ─── Gemini API Configuration ───────────────────────────────────────────────
GEMINI_API_KEY = os.environ.get("AIzaSyBUUPVD0lQHRW3UABPYvLjVA5QvLLKAkXI", "")
GEMINI_MODEL = "gemini-2.0-flash"

# ─── Application Settings ───────────────────────────────────────────────────
APP_HOST = "0.0.0.0"
APP_PORT = 5001
DEBUG_MODE = True

# ─── Supported Languages ────────────────────────────────────────────────────
SUPPORTED_LANGUAGES = ["python", "java", "cpp"]

LANGUAGE_EXTENSIONS = {
    "python": ".py",
    "java": ".java",
    "cpp": ".cpp",
}

LANGUAGE_DISPLAY_NAMES = {
    "python": "Python",
    "java": "Java",
    "cpp": "C++",
}

# ─── AI Prompt Templates ────────────────────────────────────────────────────

ANALYZE_PROMPT = """You are an expert code reviewer. Analyze the following {language} code and return a JSON response with this EXACT structure (no markdown, no code fences, just raw JSON):

{{
  "errors": [
    {{
      "line": <line_number>,
      "type": "syntax|logical|runtime",
      "severity": "error|warning|info",
      "message": "<clear description of the issue>",
      "fix": "<suggested fix for this specific error>"
    }}
  ],
  "suggestions": [
    {{
      "line": <line_number_or_null>,
      "category": "performance|readability|best_practice|security",
      "message": "<suggestion description>",
      "improved_code": "<improved code snippet if applicable>"
    }}
  ],
  "fixed_code": "<complete corrected version of the code>",
  "quality": {{
    "score": <number_0_to_10>,
    "duplication": "<assessment of code duplication>",
    "naming": "<assessment of naming conventions>",
    "structure": "<assessment of code structure>",
    "maintainability": "<assessment of maintainability>"
  }},
  "complexity": {{
    "time": "<Big-O time complexity>",
    "space": "<Big-O space complexity>",
    "explanation": "<brief explanation of complexity analysis>"
  }},
  "summary": {{
    "total_errors": <count>,
    "total_warnings": <count>,
    "total_suggestions": <count>,
    "overall_assessment": "<1-2 sentence summary>"
  }}
}}

CODE:
```
{code}
```

Be thorough. Identify ALL syntax errors, logical bugs (infinite loops, off-by-one, wrong conditions), and improvement opportunities. Always provide the complete fixed_code."""

CHAT_PROMPT = """You are an expert AI coding assistant. The user is working with the following {language} code:

```
{code}
```

Previous conversation:
{history}

User question: {question}

Provide a helpful, concise response. If suggesting code changes, show the specific code. Use markdown formatting for clarity."""

CONVERT_PROMPT = """You are an expert code converter. Convert the following {source_lang} code to {target_lang}.

Return a JSON response with this EXACT structure (no markdown, no code fences, just raw JSON):

{{
  "converted_code": "<the converted code>",
  "notes": [
    "<conversion note or warning about differences>"
  ],
  "explanation": "<explanation of how the conversion was done and key differences between languages>"
}}

SOURCE CODE ({source_lang}):
```
{code}
```

Ensure:
1. Proper syntax conversion (loops, functions, classes, data types)
2. Idiomatic code for the target language
3. Optimize according to target language best practices
4. Handle type system differences (static vs dynamic typing)
5. Convert standard library calls to equivalents"""

EXPLAIN_PROMPT = """You are an expert programming teacher. Explain the following {language} code in simple, human-readable language that a beginner could understand.

Break down:
1. What the code does overall
2. Step by step, what each section/function does
3. Any important concepts used (algorithms, patterns, etc.)
4. Input/output behavior

CODE:
```
{code}
```

Use clear language, avoid jargon where possible, and use analogies when helpful."""

TESTCASE_PROMPT = """You are an expert software tester. Generate test cases for the following {language} code.

Return a JSON response with this EXACT structure (no markdown, no code fences, just raw JSON):

{{
  "test_cases": [
    {{
      "name": "<descriptive test name>",
      "type": "normal|edge|boundary|error",
      "input": "<input description or values>",
      "expected_output": "<expected output>",
      "reasoning": "<why this test case is important>"
    }}
  ],
  "test_code": "<complete runnable test code in {language}>"
}}

CODE:
```
{code}
```

Generate at least 5 test cases including: normal cases, edge cases, boundary conditions, and error cases."""

DEBUG_PROMPT = """You are an expert debugger. Simulate step-by-step execution of the following {language} code.

Return a JSON response with this EXACT structure (no markdown, no code fences, just raw JSON):

{{
  "steps": [
    {{
      "step": <step_number>,
      "line": <line_number>,
      "action": "<what happens at this step>",
      "variables": {{
        "<var_name>": "<current_value>"
      }},
      "output": "<any output produced at this step or null>"
    }}
  ],
  "final_output": "<complete program output>",
  "notes": "<any important observations about the execution>"
}}

CODE:
```
{code}
```

Trace through the code carefully, showing how variables change at each step. Include loop iterations."""

INTERVIEW_PROMPT = """You are a senior technical interviewer. Analyze the following {language} code and generate conceptual interview questions.

Return a JSON response with this EXACT structure (no markdown, no code fences, just raw JSON):

{{
  "questions": [
    {{
      "question": "<the interview question>",
      "difficulty": "easy|medium|hard",
      "topic": "<relevant CS topic>",
      "hint": "<a subtle hint>",
      "answer": "<the expected answer>"
    }}
  ]
}}

CODE:
```
{code}
```

Generate 5 questions covering: correctness, optimization, edge cases, language concepts, and design patterns."""

PLAGIARISM_PROMPT = """You are a code plagiarism detection expert. Analyze the following {language} code for originality.

Return a JSON response with this EXACT structure (no markdown, no code fences, just raw JSON):

{{
  "similarity_score": <percentage_0_to_100>,
  "assessment": "<overall originality assessment>",
  "common_patterns": [
    {{
      "pattern": "<identified common pattern or boilerplate>",
      "source": "<likely source or common usage>",
      "lines": "<line range>"
    }}
  ],
  "unique_elements": ["<list of unique/original aspects>"],
  "recommendation": "<recommendation about code originality>"
}}

CODE:
```
{code}
```

Assess whether this code appears to be original, a common solution, or potentially copied from known sources/tutorials."""

FORMAT_PROMPT = """Format the following {language} code according to best practices and style guidelines.

Return a JSON response with this EXACT structure (no markdown, no code fences, just raw JSON):

{{
  "formatted_code": "<the beautifully formatted code>",
  "changes": [
    "<description of formatting change made>"
  ]
}}

CODE:
```
{code}
```

Apply:
1. Proper indentation
2. Consistent spacing
3. Line length limits
4. Proper naming conventions where applicable
5. Organized imports/includes"""
