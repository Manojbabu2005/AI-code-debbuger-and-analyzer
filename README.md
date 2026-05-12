# 🤖 CodeSense AI — Code Reviewer & Debugger

An intelligent AI-powered system that analyzes, debugs, optimizes, explains, and converts code across multiple programming languages.

## ✨ Features

### Core Analysis
- **Syntax & Error Detection** — Missing semicolons, incorrect operators, undefined variables with line numbers
- **Logical Bug Detection** — Infinite loops, off-by-one errors, incorrect conditions
- **Auto-Fix Engine** — Automatically suggests corrected code
- **Code Quality Score** — SonarQube-style analysis (score out of 10)
- **Complexity Analysis** — Time and space complexity estimation
- **Test Case Generator** — Edge cases, boundary conditions, random tests

### AI-Powered Features
- **Natural Language Explanation** — Convert code to human-readable explanations
- **AI Chat Assistant** — Ask questions about your code
- **Language Converter** — Convert between Python, Java, and C++
- **Plagiarism Checker** — Originality and similarity analysis
- **Debug Mode** — Step-by-step execution trace with variable tracking
- **Interview Mode** — Conceptual questions about your code

### UI/UX
- **VS Code-style Editor** — Syntax highlighting, line numbers, keyboard shortcuts
- **Premium Dark Theme** — Glassmorphism, smooth animations
- **Dashboard** — Track your progress over time
- **Code Formatter** — Auto-format with Black/autopep8

## 🚀 Quick Start

### 1. Install Dependencies
```bash
pip install -r requirement.txt
```
AIzaSyBUUPVD0lQHRW3UABPYvLjVA5QvLLKAkXI

### 2. Set AI API Key (Optional — enables AI features)
Get a free key at [aistudio.google.com](https://aistudio.google.com/apikey)
```bash
set GEMINI_API_KEY=your_key_here
```
Or set it in the UI via the "Set API Key" button.

### 3. Run
```bash
python app.py
```

### 4. Open Browser
```
http://127.0.0.1:5001
```

## 📁 Project Structure
```
AIcode/
├── app.py                 # Flask API server
├── ai_engine.py           # Gemini API integration
├── reviewer.py            # Rule-based code analysis (fallback)
├── code_formatter.py      # Code formatting utilities
├── config.py              # Configuration & prompts
├── requirement.txt        # Dependencies
├── templates/
│   └── index.html         # Single-page application
└── static/
    ├── style.css           # Premium dark theme
    └── app.js              # Frontend logic
```

## 🛠 Tech Stack
- **Backend**: Python, Flask
- **AI**: Google Gemini API
- **Frontend**: HTML, CSS, JavaScript
- **Formatting**: Black, autopep8

## 📝 Notes
- Without an API key, the system uses rule-based analysis (basic but functional)
- With a Gemini API key, all 18 AI-powered features are unlocked
- Supports Python, Java, and C++

