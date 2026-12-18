# RepoLens — AI-Powered Repository Intelligence

RepoLens is a Python-based repository analysis tool that examines source code, evaluates code quality, detects potential anomalies, and generates AI-powered code review insights. It converts repository analysis results into JSON reports and an interactive HTML dashboard.

## Features

- **Repository Scanning:** Scans a target repository and collects file, directory, extension, and line-count information.
- **Technology Stack Detection:** Identifies programming languages, technologies, and package managers.
- **Code Analysis:** Uses Python AST-based analysis to inspect functions, classes, imports, and TODO comments.
- **Code Quality Analysis:** Identifies long functions, high-complexity functions, and missing docstrings.
- **Repository Health Score:** Calculates an overall repository health score and status.
- **Dependency Analysis:** Examines detected project dependencies.
- **ML-Based Anomaly Detection:** Identifies potentially unusual code-quality patterns.
- **AI-Powered Code Review:** Uses the Google Gemini API to generate repository-level review insights and refactoring recommendations.
- **Interactive HTML Dashboard:** Displays repository metrics, charts, code-quality findings, anomaly information, technology stack details, and AI review insights.
- **JSON Reporting:** Exports structured analysis results for further use.

## Technology Stack

| Technology | Purpose |
|---|---|
| Python | Core implementation |
| Python AST | Source-code analysis |
| Scikit-learn | Machine-learning-based anomaly detection |
| Google Gemini API | AI-powered code review |
| python-dotenv | Environment variable management |
| HTML, CSS and JavaScript | Interactive dashboard |
| Chart.js | Dashboard visualizations |

## Project Structure

```text
RepoLens/
│
├── main.py
├── scanner.py
├── tech_detector.py
├── code_analyzer.py
├── code_quality.py
├── code_review.py
├── health_score.py
├── dependency_analyzer.py
├── anomaly_detector.py
├── ai_reviewer.py
├── report_generator.py
├── html_report.py
├── __init__.py
│
├── requirements.txt
├── .env.example
├── .gitignore
└── README.md
```

## Installation and Setup

### 1. Clone the repository

```bash
git clone https://github.com/anjalishrivastava460-ui/RepoLens.git
cd RepoLens
```

### 2. Create a virtual environment

```bash
python -m venv .venv
```

Activate it on Windows:

```powershell
.venv\Scripts\Activate
```

### 3. Install dependencies

```bash
pip install -r requirements.txt
```

### 4. Configure the Gemini API key

Create a `.env` file in the project root:

```env
GEMINI_API_KEY=your_gemini_api_key
```

The API key is used for AI-powered code review. Keep your `.env` file private and never commit it to GitHub.

### 5. Run RepoLens

Provide the local path of the repository you want to analyze:

```bash
python main.py "C:\path\to\your\repository"
```

Replace the example path with the actual repository path on your computer.

## Generated Reports

After analysis, RepoLens generates:

- **JSON Report:** Structured repository analysis data.
- **HTML Dashboard:** An interactive visual report containing repository metrics, code-quality analysis, anomaly information, dependency details, and AI-generated insights.

Check the terminal output for the exact report locations.

The dashboard uses Chart.js for visualizations, so an internet connection is required to load the chart library.

## Dashboard

The HTML dashboard provides visual insights into repository health, code quality, review severity, complex files, anomaly distribution, and technology usage.

## Security

- Store API credentials in a local `.env` file.
- Never publish API keys, passwords, or other secrets.
- Use `.env.example` to document required environment variables without exposing private values.

## Future Improvements

- Support for additional programming languages.
- More detailed dependency vulnerability analysis.
- Automated code-quality recommendations.
- Expanded repository comparison and historical analysis.
- Additional static-analysis integrations.

## Author

**Anjali Shrivastava**  
B.Tech — Computer Science (Artificial Intelligence and Machine Learning)

---

*RepoLens — Turning code repositories into actionable intelligence.*
## Dashboard Preview

### Repository Overview

![RepoLens Dashboard](screenshots/dashboard-overview.png)

### Visual Analytics

![Visual Analytics](screenshots/analytics.png)

### Code Quality and Anomaly Detection

![Code Quality](screenshots/code-quality.png)

### Code Review

![Code Review](screenshots/code-review.png)

### AI-Powered Insights

![AI Insights](screenshots/ai-insights.png)
