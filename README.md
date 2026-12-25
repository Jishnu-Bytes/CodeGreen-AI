# CodeGreen AI 🌱

### AI-Powered Code Analysis, Debugging & Optimization Platform

CodeGreen AI is a Python-based code analysis platform designed to help developers identify potential code issues, detect inefficient patterns, analyze project dependencies, and improve code quality.

It combines multiple static analysis techniques and rule-based detection engines into a unified backend API, providing structured diagnostics, optimization suggestions, runtime-risk indicators, and code quality metrics.

**Current Status:** Backend MVP implemented  
**Version:** 0.9.0  
**Primary Language:** Python  
**Framework:** FastAPI

---

## 🚀 Key Features

### 1. Code Analysis
- Python syntax error detection.
- Structured diagnostic reporting.
- Error identification with line information.
- Language support validation.

### 2. Runtime Risk Detection
- Potential division-by-zero detection.
- Identification of suspicious runtime patterns.
- Rule-based runtime risk analysis.

### 3. Code Optimization
- Duplicate function detection.
- Duplicate code block detection.
- Inefficient coding pattern identification.
- Nested-loop complexity warnings.
- Unused variable detection.
- Unused function detection.
- Unreachable code detection.
- Exception handling issue detection.
- Possible infinite-loop detection.

### 4. Code Quality Scoring
- Automated code quality score.
- Quality rating.
- Finding severity breakdown.
- Consolidated optimization diagnostics.

### 5. Multi-File Project Analysis
- Upload and analyze multiple Python files.
- Project-level metrics aggregation.
- Internal module dependency detection.
- Unresolved import identification.
- Cross-file unused-function analysis.

### 6. REST API Integration
- FastAPI-powered backend.
- Interactive Swagger documentation.
- Structured JSON responses.
- File upload support.

---

## 🏗️ System Architecture

CodeGreen AI follows a modular architecture in which individual analyzers perform specialized analysis tasks.

```text
                 CLIENT / DEVELOPER
                         |
                         v
                  FASTAPI BACKEND
                         |
             +-----------+-----------+
             |           |           |
             v           v           v
          Syntax      Runtime    Optimization
         Analyzer     Analyzer     Analyzer
             |           |           |
             |           |     +-----+------+
             |           |     |     |      |
             |           |     v     v      v
             |           |  Duplicate Unused Complexity
             |           |  Detection Detection Analysis
             |           |     |
             |           |     v
             |           |  Other Detection Engines
             |           |
             +-----------+-----------+
                         |
                         v
                DIAGNOSTIC ENGINE
                         |
                         v
                 QUALITY SCORER
                         |
                         v
                 JSON API RESPONSE
```

### Project Structure

```text
CodeGreen-AI/
│
├── analyzers/
│   ├── code_normalizer.py
│   ├── complexity_analyzer.py
│   ├── diagnostic_engine.py
│   ├── duplicate_block_detector.py
│   ├── exception_handler_detector.py
│   ├── inefficient_pattern_detector.py
│   ├── infinite_loop_detector.py
│   ├── optimization_analyzer.py
│   ├── project_dependency_analyzer.py
│   ├── quality_scorer.py
│   ├── runtime_analyzer.py
│   ├── syntax_analyzer.py
│   ├── unreachable_code_detector.py
│   ├── unused_function_detector.py
│   └── unused_variable_detector.py
│
├── tests/
│   ├── test_analyzer.py
│   ├── test_api.py
│   ├── test_optimization_analyzer.py
│   ├── test_project_analysis.py
│   ├── test_runtime_checks.py
│   └── ... 
│
├── test_project/
│   ├── main.py
│   └── utils.py
│
├── analyzer.py
├── main.py
├── runtime_checks.py
├── .gitignore
└── README.md
```

---

## 🛠️ Technology Stack

| Technology | Purpose |
|---|---|
| Python | Core development |
| FastAPI | Backend REST API |
| Pydantic | Request validation |
| Python AST | Source-code analysis |
| Pytest | Automated testing |
| Uvicorn | ASGI server |

---

## ⚙️ Installation & Setup

### Prerequisites

- Python 3.11 or later (Python 3.14.11 used during development).
- Git.
- pip.

### 1. Clone the repository

```bash
git clone https://github.com/Jishnu-Bytes/CodeGreen-AI.git
```

### 2. Navigate to the project

```bash
cd CodeGreen-AI
```

### 3. Create a virtual environment

```bash
python -m venv .venv
```

### 4. Activate the environment

**Windows PowerShell:**

```powershell
.\.venv\Scripts\Activate.ps1
```

**Linux / macOS:**

```bash
source .venv/bin/activate
```

### 5. Install dependencies

```bash
pip install fastapi uvicorn python-multipart pytest
```

### 6. Start the backend

```bash
uvicorn main:app --reload
```

The backend will be available at:

```text
http://127.0.0.1:8000
```

### 7. Open Swagger documentation

```text
http://127.0.0.1:8000/docs
```

---

## 🔌 API Endpoints

| Method | Endpoint | Description |
|---|---|---|
| GET | `/` | Backend health and project information |
| POST | `/analyze` | Analyze submitted code |
| POST | `/runtime-check` | Detect potential runtime risks |
| POST | `/optimize` | Analyze code for optimization opportunities |
| POST | `/analyze-file` | Analyze an uploaded source file |
| POST | `/analyze-project` | Analyze a multi-file Python project |

### Example: Code Analysis

**Endpoint:**

```http
POST /analyze
```

**Request:**

```json
{
  "code": "result = 10 + 20",
  "language": "python"
}
```

**Example response:**

```json
{
  "status": "success",
  "language": "python",
  "diagnostics": []
}
```

The exact response fields depend on the analysis result.

### Example: Optimization Analysis

**Endpoint:**

```http
POST /optimize
```

**Request:**

```json
{
  "code": "def helper():\n    return 'Hello'",
  "language": "python"
}
```

The response includes optimization metrics, quality scoring, diagnostics, and suggestions.

### Example: Multi-File Project Analysis

**Endpoint:**

```http
POST /analyze-project
```

Upload multiple Python files using the `files` multipart form-data field.

The response provides individual file analysis results and aggregated project-level information, including dependency metrics.

---

## 🧪 Testing

CodeGreen AI uses Pytest for automated testing.

Run the complete test suite:

```bash
python -m pytest -v
```

### Current Test Results

**154 tests passed** in the latest verified full test run.

The test suite covers:

- Syntax analysis.
- Runtime risk detection.
- Optimization analysis.
- Duplicate code detection.
- Complexity analysis.
- Unused variable and function detection.
- Exception handling detection.
- Infinite-loop detection.
- Unreachable code detection.
- API endpoints.
- File upload functionality.
- Multi-file project analysis.
- Project dependency analysis.
- Quality scoring.

---

## ⚠️ Current Scope & Limitations

CodeGreen AI is currently a rule-based and static-analysis-driven backend.

- Python is the currently implemented analysis language.
- Runtime checks identify potential risks through analysis rules; they do not execute arbitrary user code.
- Optimization recommendations are based on implemented detection rules.
- Quality scores are heuristic indicators, not formal guarantees of code quality.
- Detection results depend on the coverage and accuracy of the current analysis rules.
- Machine learning-based analysis is planned for future development.

---

## 🗺️ Roadmap

### Phase 1 — Backend MVP
- [x] FastAPI backend.
- [x] Modular analyzer architecture.
- [x] Syntax analysis.
- [x] Runtime risk detection.
- [x] Code optimization analysis.
- [x] Quality scoring.
- [x] File upload support.
- [x] Multi-file project analysis.
- [x] Project dependency analysis.
- [x] Automated test suite.

### Phase 2 — Advanced Analysis
- [ ] Improved cross-file analysis.
- [ ] More advanced optimization rules.
- [ ] Expanded language support.
- [ ] Better project-wide diagnostics.

### Phase 3 — Machine Learning Integration
- [ ] Explore ML-assisted code analysis.
- [ ] Intelligent debugging recommendations.
- [ ] Context-aware optimization suggestions.
- [ ] Experimental code improvement models.

### Phase 4 — Platform Development
- [ ] Web-based user interface.
- [ ] Interactive code analysis dashboard.
- [ ] Project-level visualization.
- [ ] Analysis history and reporting.

---

## 🎯 Project Vision

The long-term vision of CodeGreen AI is to create an intelligent code analysis platform that goes beyond conventional syntax checking.

By combining static analysis, optimization techniques, project-level understanding, and future machine learning capabilities, CodeGreen AI aims to help developers write more reliable, efficient, maintainable, and reusable software.

---

## 👨‍💻 Author

**Jishnu Bytes**

GitHub: [@Jishnu-Bytes](https://github.com/Jishnu-Bytes)

Project Repository: [CodeGreen AI](https://github.com/Jishnu-Bytes/CodeGreen-AI)

---

## 📄 License

License information will be added once the project license is selected.

---


**CodeGreen AI — Analyze Better. Optimize Smarter. Build Greener. 🌱**

<img width="560" height="380" alt="image" src="https://github.com/user-attachments/assets/f2b4ca04-a0d3-4eb3-9af7-98f53865d491" />

