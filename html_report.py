import html
import json
from datetime import datetime
from pathlib import Path


def safe(value):
    """Convert a value into HTML-safe text."""
    return html.escape(str(value))


def metric_card(label, value, note=""):
    return f"""
    <div class="metric-card">
        <span class="metric-label">{safe(label)}</span>
        <strong class="metric-value">{safe(value)}</strong>
        <span class="metric-note">{safe(note)}</span>
    </div>
    """


def json_for_script(value):
    """Serialize data safely for embedding inside a JavaScript script."""
    return (
        json.dumps(value, ensure_ascii=False, default=str)
        .replace("</", "<\\/")
        .replace("\u2028", "\\u2028")
        .replace("\u2029", "\\u2029")
    )


def generate_html_report(report_data, output_path):
    """Generate an interactive RepoLens repository intelligence dashboard."""

    output_path = Path(output_path)
    output_path.parent.mkdir(parents=True, exist_ok=True)

    project = safe(report_data.get("project", "Unknown"))
    summary = report_data.get("repository_summary", {}) or {}
    tech = report_data.get("technology_stack", {}) or {}
    analysis = report_data.get("code_analysis", {}) or {}
    quality = report_data.get("code_quality", {}) or {}
    health = report_data.get("repository_health", {}) or {}
    dependencies = report_data.get("dependency_analysis", {}) or {}
    review = report_data.get("code_review", {}) or {}
    ai_review = report_data.get("ai_review", {}) or {}
    anomaly_data = report_data.get("anomaly_detection", {}) or {}

    try:
        score = max(0.0, min(100.0, float(health.get("health_score", 0))))
    except (TypeError, ValueError):
        score = 0.0

    score_display = int(score) if score.is_integer() else score
    status = safe(health.get("status", "Unknown"))

    # Code review findings
    findings = review.get("findings", []) or []
    findings_html = ""

    for index, finding in enumerate(findings):
        severity = str(finding.get("severity", "Low")).lower()
        if severity not in ("high", "medium", "low"):
            severity = "low"

        findings_html += f"""
        <article class="finding-card" data-severity="{severity}">
            <div class="finding-header">
                <div>
                    <span class="severity {severity}">{safe(severity.upper())}</span>
                    <h3>{safe(finding.get("issue", "Code issue"))}</h3>
                </div>
                <button class="expand-btn" onclick="toggleFinding({index})">
                    View details +
                </button>
            </div>
            <div class="finding-meta">
                <span>File: {safe(finding.get("file", "Unknown"))}</span>
                <span>Function: {safe(finding.get("function", "Unknown"))}</span>
                <span>Line: {safe(finding.get("line", 0))}</span>
            </div>
            <div class="finding-details" id="finding-{index}">
                <p>{safe(finding.get("details", "No details available."))}</p>
                <div class="recommendation">
                    <strong>Recommended improvement</strong>
                    <p>{safe(finding.get("recommendation", "No recommendation available."))}</p>
                </div>
            </div>
        </article>
        """

    if not findings_html:
        findings_html = """
        <div class="empty-state">
            <h3>No code review issues found</h3>
            <p>Your code review did not report any findings.</p>
        </div>
        """

    # Technology stack
    languages = tech.get("languages", {}) or {}

    def make_list(items):
        if not items:
            return "<li>None detected</li>"
        return "".join(f"<li>{safe(item)}</li>" for item in items)

    languages_html = "".join(
        f"""
        <div class="stack-item">
            <span>{safe(language)}</span>
            <strong>{safe(count)} files</strong>
        </div>
        """
        for language, count in languages.items()
    ) or "<p class='muted'>No languages detected.</p>"

    technologies_html = make_list(tech.get("technologies", []) or [])
    managers_html = make_list(tech.get("package_managers", []) or [])

    # File-level analysis table
    file_details = analysis.get("file_details", []) or []
    file_rows = ""

    for file_info in file_details:
        error = file_info.get("error")
        file_rows += f"""
        <tr>
            <td>{safe(Path(str(file_info.get("file", "Unknown"))).name)}</td>
            <td>{safe(file_info.get("functions", 0))}</td>
            <td>{safe(file_info.get("classes", 0))}</td>
            <td>{safe(file_info.get("imports", 0))}</td>
            <td>{safe(file_info.get("todos", 0))}</td>
            <td><span class="status-tag {'failed' if error else 'analyzed'}">
                {"Failed" if error else "Analyzed"}
            </span></td>
        </tr>
        """

    if not file_rows:
        file_rows = '<tr><td colspan="6">No file details available.</td></tr>'

    # Dependency table
    dependency_items = dependencies.get("dependencies", []) or []
    dependency_rows = ""

    for dependency in dependency_items:
        dependency_rows += f"""
        <tr>
            <td>{safe(dependency.get("name", "Unknown"))}</td>
            <td>{safe(dependency.get("version") or "Not specified")}</td>
            <td>{safe(dependency.get("ecosystem", "Unknown"))}</td>
            <td>{safe(dependency.get("type", "Unknown"))}</td>
        </tr>
        """

    if not dependency_rows:
        dependency_rows = '<tr><td colspan="4">No dependencies detected.</td></tr>'

    # Anomaly detection results
    anomaly_files = anomaly_data.get("files", []) or []
    anomaly_count = anomaly_data.get(
        "anomalies_detected",
        sum(1 for item in anomaly_files if item.get("is_anomaly"))
    )
    anomaly_total = anomaly_data.get("total_files", len(anomaly_files))
    anomaly_method = anomaly_data.get("method", "Not available")
    anomaly_model_used = bool(anomaly_data.get("model_used", False))

    anomaly_rows = ""
    normal_count = 0
    high_anomalies = 0
    medium_anomalies = 0
    low_anomalies = 0

    for item in anomaly_files:
        is_anomaly = bool(item.get("is_anomaly", False))
        status_text = item.get("status", "Anomaly" if is_anomaly else "Normal")
        severity_text = item.get("severity", "High" if is_anomaly else "Normal")
        severity_class = str(severity_text).lower()

        if severity_class not in ("high", "medium", "low", "normal"):
            severity_class = "high" if is_anomaly else "normal"

        if is_anomaly:
            if severity_class == "high":
                high_anomalies += 1
            elif severity_class == "medium":
                medium_anomalies += 1
            else:
                low_anomalies += 1
        else:
            normal_count += 1

        raw_score = item.get("anomaly_score", "—")
        try:
            score_text = f"{float(raw_score):.4f}"
        except (TypeError, ValueError):
            score_text = str(raw_score)

        reasons = item.get("reasons", []) or []
        if isinstance(reasons, (list, tuple)):
            reason_text = "; ".join(str(reason) for reason in reasons) if reasons else "No explanation provided"
        else:
            reason_text = str(reasons)

        anomaly_rows += f"""
        <tr>
            <td>{safe(Path(str(item.get("file", "Unknown"))).name)}</td>
            <td><span class="anomaly-status {severity_class}">{safe(status_text)}</span></td>
            <td>{safe(severity_text)}</td>
            <td>{safe(score_text)}</td>
            <td>{safe(reason_text)}</td>
        </tr>
        """

    if not anomaly_rows:
        anomaly_rows = '<tr><td colspan="5">No file-level anomaly results are available.</td></tr>'

    anomaly_metrics = "".join([
        metric_card("Files Analyzed", anomaly_total, "Files evaluated by the detector"),
        metric_card("Anomalies Detected", anomaly_count, "Files flagged as unusual"),
        metric_card("Detection Method", anomaly_method, "Anomaly detection algorithm"),
        metric_card("ML Model", "Enabled" if anomaly_model_used else "Not used", "Model execution status"),
    ])

    # Quality metrics and chart data
    total_functions = int(quality.get("total_functions", 0) or 0)
    long_functions = int(quality.get("long_functions", 0) or 0)
    complex_functions = int(quality.get("complex_functions", 0) or 0)
    missing_docstrings = int(quality.get("missing_docstrings", 0) or 0)

    quality_metrics = "".join([
        metric_card("Functions", total_functions, "Functions analyzed"),
        metric_card("Complex Functions", complex_functions, "Need attention"),
        metric_card("Long Functions", long_functions, "Potential refactoring"),
        metric_card("Missing Docstrings", missing_docstrings, "Documentation gaps"),
    ])

    # Aggregate file-level metrics from the quality analyzer.
    quality_files = quality.get("file_details", []) or []
    file_labels = []
    file_complexity = []
    file_long_functions = []
    file_missing_docs = []

    for file_info in quality_files:
        functions = file_info.get("functions", []) or []
        complexity_total = sum(
            int(function.get("complexity", 0) or 0)
            for function in functions
        )
        file_name = Path(str(file_info.get("file", "Unknown"))).name
        if functions:
            file_labels.append(file_name)
            file_complexity.append(complexity_total)
            file_long_functions.append(int(file_info.get("long_functions", 0) or 0))
            file_missing_docs.append(int(file_info.get("missing_docstrings", 0) or 0))

    # Keep the most complex files visible without overwhelming the chart.
    ranked_files = sorted(
        zip(file_labels, file_complexity),
        key=lambda item: item[1],
        reverse=True
    )[:8]

    # Severity counts from actual code-review findings.
    severity_counts = {
        "High": int(review.get("high_issues", 0) or 0),
        "Medium": int(review.get("medium_issues", 0) or 0),
        "Low": int(review.get("low_issues", 0) or 0),
    }

    # Summary metrics
    overview_metrics = "".join([
        metric_card("Total Files", summary.get("total_files", 0), "Files discovered"),
        metric_card("Directories", summary.get("total_directories", 0), "Project folders"),
        metric_card("Lines of Code", summary.get("total_lines", 0), "Lines counted"),
        metric_card("Dependencies", dependencies.get("total_dependencies", 0), "Detected packages"),
    ])

    generated_time = datetime.now().strftime("%d %B %Y, %I:%M %p")

    chart_data = {
        "quality": {
            "labels": ["Long functions", "Complex functions", "Missing docstrings"],
            "values": [long_functions, complex_functions, missing_docstrings],
        },
        "severity": {
            "labels": list(severity_counts.keys()),
            "values": list(severity_counts.values()),
        },
        "files": {
            "labels": [item[0] for item in ranked_files],
            "values": [item[1] for item in ranked_files],
        },
        "anomalies": {
            "labels": ["Normal files", "Anomalous files"],
            "values": [normal_count, int(anomaly_count or 0)],
        },
        "languages": {
            "labels": list(languages.keys()),
            "values": [int(value or 0) for value in languages.values()],
        },
    }

    chart_json = json_for_script(chart_data)

    html_content = r"""
<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<title>__PROJECT__ | RepoLens</title>
<script src="https://cdn.jsdelivr.net/npm/chart.js"></script>
<style>
:root {
    --bg:#0b1120; --surface:#131d30; --surface2:#1b2940;
    --border:#293851; --text:#edf2fa; --muted:#94a3b8;
    --accent:#8b7cff; --cyan:#38bdf8; --green:#34d399;
    --red:#fb7185; --yellow:#fbbf24; --sidebar:#0d1729;
    --shadow:0 12px 32px rgba(0,0,0,.12);
}
body.light {
    --bg:#f3f5fa; --surface:#fff; --surface2:#f0f3f9;
    --border:#e0e6ef; --text:#172238; --muted:#667085;
    --accent:#6958df; --cyan:#0284c7; --green:#059669;
    --red:#e11d48; --yellow:#d97706; --sidebar:#fff;
    --shadow:0 12px 32px rgba(30,50,90,.07);
}
*{box-sizing:border-box;margin:0;padding:0}
html{scroll-behavior:smooth;scroll-padding-top:24px}
body{background:var(--bg);color:var(--text);font-family:Inter,"Segoe UI",sans-serif;transition:.25s}
button,input,select{font:inherit}
.layout{display:grid;grid-template-columns:245px minmax(0,1fr);min-height:100vh}
.sidebar{background:var(--sidebar);border-right:1px solid var(--border);padding:27px 18px;position:sticky;top:0;height:100vh}
.brand{display:flex;align-items:center;gap:12px;margin-bottom:42px;padding-left:8px}
.brand-icon{width:40px;height:40px;display:grid;place-items:center;border-radius:12px;background:linear-gradient(135deg,#7665f5,#38bdf8);font-weight:800;font-size:21px;color:#fff}
.brand h2{font-size:20px}.brand p{color:var(--muted);font-size:11px;margin-top:3px}
.nav-label{color:var(--muted);font-size:10px;font-weight:700;letter-spacing:1.5px;padding:0 10px;margin-bottom:12px}
.nav-links{display:flex;flex-direction:column;gap:7px}
.nav-links a{text-decoration:none;color:var(--muted);padding:12px;border-radius:9px;font-size:13px;transition:.2s}
.nav-links a:hover,.nav-links a.active{background:var(--surface2);color:var(--text)}
.sidebar-footer{position:absolute;bottom:25px;left:22px;color:var(--muted);font-size:11px}
.main{padding:30px 38px;min-width:0;max-width:1650px;width:100%}
.topbar{display:flex;justify-content:space-between;align-items:center;gap:15px;margin-bottom:35px}
.topbar p{color:var(--muted);font-size:12px}
.theme-btn,.action-btn{border:1px solid var(--border);color:var(--text);background:var(--surface);border-radius:9px;padding:10px 15px;cursor:pointer}
.theme-btn:hover,.action-btn:hover{border-color:var(--accent)}
.hero{margin-bottom:30px}.eyebrow{color:var(--accent);font-size:11px;font-weight:700;letter-spacing:2px;margin-bottom:10px}
.hero h1{font-size:clamp(27px,4vw,38px);letter-spacing:-1px;margin-bottom:9px;overflow-wrap:anywhere}
.subtitle{color:var(--muted);font-size:13px}
.section{margin-bottom:27px;scroll-margin-top:25px}
.section-heading{display:flex;justify-content:space-between;align-items:center;gap:12px;margin-bottom:16px}
.section-heading h2{font-size:18px}.section-heading p{color:var(--muted);font-size:12px;margin-top:5px}
.panel{background:var(--surface);border:1px solid var(--border);border-radius:14px;padding:23px;box-shadow:var(--shadow)}
.metrics-grid{display:grid;grid-template-columns:repeat(4,minmax(0,1fr));gap:14px}
.metric-card{background:var(--surface2);border:1px solid var(--border);padding:19px;border-radius:12px;min-width:0;transition:transform .2s,border-color .2s}
.metric-card:hover{transform:translateY(-3px);border-color:var(--accent)}
.metric-label{display:block;font-size:12px;color:var(--muted);margin-bottom:13px}
.metric-value{display:block;font-size:27px;letter-spacing:-1px;overflow-wrap:anywhere}
.metric-note{display:block;color:var(--muted);font-size:11px;margin-top:7px}
.health-layout{display:grid;grid-template-columns:180px minmax(0,1fr);align-items:center;gap:28px}
.score-ring{width:155px;height:155px;border-radius:50%;display:grid;place-items:center;background:conic-gradient(var(--accent) __SCORE__%,var(--border) 0)}
.score-inner{width:128px;height:128px;border-radius:50%;background:var(--surface);display:flex;align-items:center;justify-content:center;flex-direction:column}
.score-inner strong{font-size:36px}.score-inner span{font-size:10px;color:var(--muted)}
.health-info h3{font-size:22px;margin-bottom:10px}.health-info p{color:var(--muted);line-height:1.7;font-size:13px;max-width:600px}
.two-columns{display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:20px}
.three-columns{display:grid;grid-template-columns:repeat(3,minmax(0,1fr));gap:16px}
.subheading{font-size:14px;margin-bottom:17px}
.chart-grid{display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:18px}
.chart-panel{min-width:0;min-height:320px}
.chart-title{display:flex;justify-content:space-between;align-items:flex-start;gap:12px;margin-bottom:18px}
.chart-title h3{font-size:14px}.chart-title p{color:var(--muted);font-size:11px;margin-top:5px}
.chart-wrap{height:245px;position:relative}
.chart-wrap canvas{max-width:100%}
.chart-note{font-size:11px;color:var(--muted);margin-top:12px;line-height:1.5}
.priority-row{display:flex;flex-wrap:wrap;gap:9px;margin-bottom:20px}
.priority{background:var(--surface2);border:1px solid var(--border);border-radius:8px;padding:9px 12px;font-size:12px}
.priority strong{margin-left:6px}
.finding-tools{display:flex;gap:10px;flex-wrap:wrap;margin-bottom:18px}
.finding-tools input,.finding-tools select{background:var(--surface2);border:1px solid var(--border);color:var(--text);padding:11px;border-radius:8px;outline:none}
.finding-tools input{flex:1;min-width:180px}.finding-tools select{min-width:130px}
.finding-card{background:var(--surface2);border:1px solid var(--border);border-radius:11px;padding:17px;margin-bottom:12px;overflow-wrap:anywhere}
.finding-header{display:flex;justify-content:space-between;align-items:center;gap:12px}
.finding-header h3{font-size:14px;margin-top:10px}
.severity{font-size:10px;font-weight:800;padding:5px 8px;border-radius:5px}
.severity.high{color:var(--red);background:#fb71851a}.severity.medium{color:var(--yellow);background:#fbbf241a}.severity.low{color:var(--green);background:#34d3991a}
.finding-meta{display:flex;flex-wrap:wrap;gap:14px;margin-top:13px;color:var(--muted);font-size:11px}
.expand-btn{border:1px solid var(--border);background:transparent;color:var(--accent);border-radius:7px;padding:8px 10px;cursor:pointer;font-size:11px;flex-shrink:0}
.finding-details{display:none;border-top:1px solid var(--border);margin-top:16px;padding-top:15px}
.finding-details.open{display:block}.finding-details p{font-size:13px;line-height:1.7;color:var(--muted)}
.recommendation{background:var(--surface);padding:14px;border-radius:8px;margin-top:14px}
.recommendation strong{display:block;font-size:12px;margin-bottom:8px}
.table-wrapper{overflow-x:auto}
table{border-collapse:collapse;width:100%;min-width:570px;font-size:12px}
th,td{padding:14px;border-bottom:1px solid var(--border);text-align:left;overflow-wrap:anywhere}
th{color:var(--muted);font-weight:600}td{color:var(--text)}
.status-tag{font-size:11px}.status-tag.analyzed{color:var(--green)}.status-tag.failed{color:var(--red)}
.anomaly-status{display:inline-block;border-radius:6px;padding:5px 8px;font-size:10px;font-weight:700}
.anomaly-status.high{color:var(--red);background:#fb71851a}.anomaly-status.medium{color:var(--yellow);background:#fbbf241a}
.anomaly-status.low,.anomaly-status.normal{color:var(--green);background:#34d3991a}
.stack-item{display:flex;justify-content:space-between;gap:12px;padding:12px 0;border-bottom:1px solid var(--border);font-size:12px}
.stack-item span{color:var(--muted);overflow-wrap:anywhere}.stack-item strong{white-space:nowrap}
.stack-list{padding-left:18px}.stack-list li{color:var(--muted);font-size:12px;margin:11px 0;overflow-wrap:anywhere}
.ai-analysis{background:var(--surface2);border:1px solid var(--border);border-radius:10px;padding:20px;font-size:13px;line-height:1.8;white-space:pre-wrap;overflow-wrap:anywhere;max-height:520px;overflow-y:auto}
.empty-state{color:var(--muted);text-align:center;padding:35px 10px;font-size:13px}
.empty-state h3{color:var(--text);margin-bottom:8px}
.muted{color:var(--muted);font-size:12px}
.footer{text-align:center;color:var(--muted);font-size:11px;padding:30px 0 15px}
@media(max-width:1150px){.metrics-grid{grid-template-columns:repeat(2,minmax(0,1fr))}.three-columns{grid-template-columns:1fr}}
@media(max-width:900px){.chart-grid{grid-template-columns:1fr}.layout{grid-template-columns:1fr}.sidebar{position:relative;height:auto;padding:17px}
.brand{margin-bottom:18px}.nav-links{flex-direction:row;flex-wrap:wrap}.nav-links a{padding:9px}.nav-label,.sidebar-footer{display:none}
.main{padding:22px 18px}}
@media(max-width:600px){.two-columns,.health-layout{grid-template-columns:1fr}.health-layout{justify-items:center;text-align:center}
.metrics-grid{grid-template-columns:repeat(2,minmax(0,1fr))}.panel{padding:16px}.topbar{align-items:flex-start}.finding-header{align-items:flex-start}}
@media(max-width:380px){.metrics-grid{grid-template-columns:1fr}}
</style>
</head>
<body>
<div class="layout">
<aside class="sidebar">
    <div class="brand"><div class="brand-icon">R</div><div><h2>RepoLens</h2><p>Repository Intelligence</p></div></div>
    <div class="nav-label">WORKSPACE</div>
    <nav class="nav-links">
        <a href="#overview">▦ Dashboard Overview</a>
        <a href="#health">◉ Repository Health</a>
        <a href="#analytics">▥ Visual Analytics</a>
        <a href="#quality">▤ Code Quality</a>
        <a href="#anomalies">◈ ML Anomaly Detection</a>
        <a href="#findings">⚠ Code Review</a>
        <a href="#files">▣ File Explorer</a>
        <a href="#dependencies">◇ Dependencies</a>
        <a href="#technology">⌘ Technology Stack</a>
        <a href="#ai-review">✧ AI Insights</a>
    </nav>
    <div class="sidebar-footer">RepoLens · AI Repository Analysis</div>
</aside>

<main class="main">
<header class="topbar">
    <p>Repository Intelligence / Dashboard</p>
    <button class="theme-btn" onclick="toggleTheme()">◐ Change Theme</button>
</header>

<section class="hero">
    <div class="eyebrow">REPOSITORY ANALYSIS</div>
    <h1>__PROJECT__</h1>
    <p class="subtitle">Analysis generated on __DATE__</p>
</section>

<section class="section" id="overview">
    <div class="section-heading"><div><h2>Dashboard Overview</h2><p>A high-level view of your repository's structure and analysis.</p></div></div>
    <div class="metrics-grid">__OVERVIEW_METRICS__</div>
</section>

<section class="section" id="health">
    <div class="section-heading"><div><h2>Repository Health</h2><p>Overall repository quality assessment.</p></div></div>
    <div class="panel"><div class="health-layout">
        <div class="score-ring"><div class="score-inner"><strong>__SCORE_DISPLAY__</strong><span>OUT OF 100</span></div></div>
        <div class="health-info"><h3>__STATUS__</h3>
            <p>Your repository health score is based on code quality checks performed by RepoLens. Review the analytics and findings below to identify areas that need improvement.</p>
        </div>
    </div></div>
</section>

<section class="section" id="analytics">
    <div class="section-heading"><div><h2>Repository Visual Analytics</h2><p>Interactive charts generated from the current repository scan.</p></div></div>
    <div class="chart-grid">
        <div class="panel chart-panel"><div class="chart-title"><div><h3>Code Quality Distribution</h3><p>Detected maintainability indicators</p></div></div>
            <div class="chart-wrap"><canvas id="qualityChart"></canvas></div>
            <p class="chart-note">These counts can overlap: one function may be both long and complex, or lack a docstring.</p>
        </div>
        <div class="panel chart-panel"><div class="chart-title"><div><h3>Code Review Severity</h3><p>Findings grouped by priority</p></div></div>
            <div class="chart-wrap"><canvas id="severityChart"></canvas></div>
        </div>
        <div class="panel chart-panel"><div class="chart-title"><div><h3>Most Complex Files</h3><p>Sum of function complexity scores by file</p></div></div>
            <div class="chart-wrap"><canvas id="complexityChart"></canvas></div>
        </div>
        <div class="panel chart-panel"><div class="chart-title"><div><h3>Anomaly Distribution</h3><p>Normal files compared with ML-flagged files</p></div></div>
            <div class="chart-wrap"><canvas id="anomalyChart"></canvas></div>
            <p class="chart-note">An anomaly is an unusual metric pattern, not automatically a confirmed defect.</p>
        </div>
        <div class="panel chart-panel"><div class="chart-title"><div><h3>Programming Language Mix</h3><p>Files grouped by detected language</p></div></div>
            <div class="chart-wrap"><canvas id="languageChart"></canvas></div>
        </div>
        <div class="panel chart-panel"><div class="chart-title"><div><h3>Documentation Coverage</h3><p>Functions with and without docstrings</p></div></div>
            <div class="chart-wrap"><canvas id="documentationChart"></canvas></div>
        </div>
    </div>
</section>

<section class="section" id="quality">
    <div class="section-heading"><div><h2>Code Quality Analysis</h2><p>Understand function complexity and maintainability.</p></div></div>
    <div class="metrics-grid">__QUALITY_METRICS__</div>
</section>

<section class="section" id="anomalies">
    <div class="section-heading"><div><h2>ML Anomaly Detection</h2><p>Machine-learning analysis highlighting files with unusual patterns.</p></div></div>
    <div class="metrics-grid" style="margin-bottom:16px">__ANOMALY_METRICS__</div>
    <div class="panel">
        <div class="priority-row">
            <div class="priority">Detection method <strong>__ANOMALY_METHOD__</strong></div>
            <div class="priority">Model <strong>__ANOMALY_MODEL__</strong></div>
        </div>
        <div class="table-wrapper"><table>
            <thead><tr><th>File</th><th>Status</th><th>Severity</th><th>Anomaly Score</th><th>Reasons</th></tr></thead>
            <tbody>__ANOMALY_ROWS__</tbody>
        </table></div>
    </div>
</section>

<section class="section" id="findings">
    <div class="section-heading"><div><h2>Code Review Findings</h2><p>Explore detected issues and recommended improvements.</p></div></div>
    <div class="panel">
        <div class="priority-row">
            <div class="priority">Total <strong>__TOTAL_ISSUES__</strong></div>
            <div class="priority">High <strong>__HIGH_ISSUES__</strong></div>
            <div class="priority">Medium <strong>__MEDIUM_ISSUES__</strong></div>
            <div class="priority">Low <strong>__LOW_ISSUES__</strong></div>
        </div>
        <div class="finding-tools">
            <input type="search" id="findingSearch" placeholder="Search issues, files or functions..." oninput="filterFindings()">
            <select id="severityFilter" onchange="filterFindings()">
                <option value="all">All Severities</option><option value="high">High</option>
                <option value="medium">Medium</option><option value="low">Low</option>
            </select>
        </div>
        <div id="findingsContainer">__FINDINGS__</div>
        <p id="noResults" class="empty-state" hidden>No matching findings found.</p>
    </div>
</section>

<section class="section" id="files">
    <div class="section-heading"><div><h2>Repository File Analysis</h2><p>Inspect individual files and their code statistics.</p></div></div>
    <div class="panel"><div class="table-wrapper"><table>
        <thead><tr><th>File</th><th>Functions</th><th>Classes</th><th>Imports</th><th>TODOs</th><th>Status</th></tr></thead>
        <tbody>__FILE_ROWS__</tbody>
    </table></div></div>
</section>

<section class="section" id="dependencies">
    <div class="section-heading"><div><h2>Dependency Analysis</h2><p>Inspect packages detected in your repository.</p></div></div>
    <div class="panel"><div class="table-wrapper"><table>
        <thead><tr><th>Package</th><th>Version</th><th>Ecosystem</th><th>Type</th></tr></thead>
        <tbody>__DEPENDENCY_ROWS__</tbody>
    </table></div></div>
</section>

<section class="section" id="technology">
    <div class="section-heading"><div><h2>Technology Stack</h2><p>Languages, frameworks and package managers.</p></div></div>
    <div class="two-columns">
        <div class="panel"><h3 class="subheading">Programming Languages</h3>__LANGUAGES__</div>
        <div class="panel">
            <h3 class="subheading">Frameworks & Libraries</h3>
            <ul class="stack-list">__TECHNOLOGIES__</ul>
            <h3 class="subheading" style="margin-top:25px">Package Managers</h3>
            <ul class="stack-list">__MANAGERS__</ul>
        </div>
    </div>
</section>

<section class="section" id="ai-review">
    <div class="section-heading"><div><h2>AI-Powered Code Review</h2><p>Repository-level insights generated by the AI review engine.</p></div></div>
    <div class="panel"><div class="ai-analysis">__AI_ANALYSIS__</div></div>
</section>

<footer class="footer">RepoLens · Repository Intelligence & AI Code Review<br><br>Generated automatically by RepoLens</footer>
</main>
</div>

<script>
const chartData = __CHART_DATA__;

function getThemeText() {
    return getComputedStyle(document.body).getPropertyValue("--text").trim() || "#edf2fa";
}
function getThemeMuted() {
    return getComputedStyle(document.body).getPropertyValue("--muted").trim() || "#94a3b8";
}

const chartColors = ["#8b7cff", "#38bdf8", "#34d399", "#fbbf24", "#fb7185", "#a78bfa", "#22d3ee", "#f97316"];
const chartInstances = [];

function commonOptions() {
    return {
        responsive: true,
        maintainAspectRatio: false,
        plugins: {
            legend: { labels: { color: getThemeMuted(), usePointStyle: true, boxWidth: 8, padding: 16 } },
            tooltip: { enabled: true }
        }
    };
}

function createDoughnut(id, labels, values, legendPosition = "bottom") {
    const canvas = document.getElementById(id);
    if (!canvas) return;
    const hasValues = values.some(value => Number(value) > 0);
    const chart = new Chart(canvas, {
        type: "doughnut",
        data: {
            labels: hasValues ? labels : ["No recorded data"],
            datasets: [{
                data: hasValues ? values : [1],
                backgroundColor: hasValues ? chartColors : ["#64748b"],
                borderColor: "transparent",
                hoverOffset: 8
            }]
        },
        options: {
            ...commonOptions(),
            cutout: "68%",
            plugins: {
                ...commonOptions().plugins,
                legend: { position: legendPosition, labels: { color: getThemeMuted(), usePointStyle: true, boxWidth: 8, padding: 14 } }
            }
        }
    });
    chartInstances.push(chart);
}

function createBar(id, labels, values, horizontal = false) {
    const canvas = document.getElementById(id);
    if (!canvas) return;
    const chart = new Chart(canvas, {
        type: "bar",
        data: {
            labels: labels.length ? labels : ["No file metrics"],
            datasets: [{
                label: horizontal ? "Complexity score" : "Findings",
                data: values.length ? values : [0],
                backgroundColor: chartColors,
                borderRadius: 7,
                maxBarThickness: 38
            }]
        },
        options: {
            ...commonOptions(),
            indexAxis: horizontal ? "y" : "x",
            scales: {
                x: { beginAtZero: true, ticks: { color: getThemeMuted() }, grid: { color: "rgba(148,163,184,.12)" } },
                y: { beginAtZero: true, ticks: { color: getThemeMuted() }, grid: { color: "rgba(148,163,184,.12)" } }
            },
            plugins: { ...commonOptions().plugins, legend: { display: false } }
        }
    });
    chartInstances.push(chart);
}

function renderCharts() {
    createDoughnut("qualityChart", chartData.quality.labels, chartData.quality.values);
    createBar("severityChart", chartData.severity.labels, chartData.severity.values);
    createBar("complexityChart", chartData.files.labels, chartData.files.values, true);
    createDoughnut("anomalyChart", chartData.anomalies.labels, chartData.anomalies.values);
    createDoughnut("languageChart", chartData.languages.labels, chartData.languages.values);
    const documented = Math.max(0, Number(__TOTAL_FUNCTIONS__) - Number(__MISSING_DOCSTRINGS__));
    createDoughnut("documentationChart", ["Documented functions", "Missing docstrings"], [documented, Number(__MISSING_DOCSTRINGS__)]);
}
renderCharts();

function toggleTheme() {
    document.body.classList.toggle("light");
    const theme = document.body.classList.contains("light") ? "light" : "dark";
    try { localStorage.setItem("repolens-theme", theme); } catch (error) {}
    // Rebuild charts so labels remain readable after a theme change.
    chartInstances.forEach(chart => chart.destroy());
    chartInstances.length = 0;
    renderCharts();
}
try {
    if (localStorage.getItem("repolens-theme") === "light") document.body.classList.add("light");
} catch (error) {}

function toggleFinding(index) {
    const details = document.getElementById("finding-" + index);
    if (!details) return;
    details.classList.toggle("open");
    const card = details.closest(".finding-card");
    const button = card ? card.querySelector(".expand-btn") : null;
    if (button) button.textContent = details.classList.contains("open") ? "Hide details −" : "View details +";
}

function filterFindings() {
    const search = document.getElementById("findingSearch").value.toLowerCase();
    const severity = document.getElementById("severityFilter").value;
    const cards = document.querySelectorAll(".finding-card");
    let visibleCount = 0;
    cards.forEach(card => {
        const matchesSearch = card.textContent.toLowerCase().includes(search);
        const matchesSeverity = severity === "all" || card.dataset.severity === severity;
        const visible = matchesSearch && matchesSeverity;
        card.style.display = visible ? "" : "none";
        if (visible) visibleCount++;
    });
    document.getElementById("noResults").hidden = visibleCount !== 0;
}

// Highlight the sidebar item for the section currently being viewed.
const sections = document.querySelectorAll("main section[id]");
const navLinks = document.querySelectorAll(".nav-links a");
if ("IntersectionObserver" in window) {
    const observer = new IntersectionObserver(entries => {
        entries.forEach(entry => {
            if (entry.isIntersecting) {
                navLinks.forEach(link => {
                    link.classList.toggle("active", link.getAttribute("href") === "#" + entry.target.id);
                });
            }
        });
    }, { rootMargin: "-20% 0px -70% 0px" });
    sections.forEach(section => observer.observe(section));
}
</script>
</body>
</html>
"""

    replacements = {
        "__PROJECT__": project,
        "__DATE__": safe(generated_time),
        "__SCORE__": str(score),
        "__SCORE_DISPLAY__": safe(score_display),
        "__STATUS__": status,
        "__OVERVIEW_METRICS__": overview_metrics,
        "__QUALITY_METRICS__": quality_metrics,
        "__ANOMALY_METRICS__": anomaly_metrics,
        "__ANOMALY_METHOD__": safe(anomaly_method),
        "__ANOMALY_MODEL__": "Enabled" if anomaly_model_used else "Not used",
        "__ANOMALY_ROWS__": anomaly_rows,
        "__TOTAL_ISSUES__": safe(review.get("total_issues", len(findings))),
        "__HIGH_ISSUES__": safe(review.get("high_issues", 0)),
        "__MEDIUM_ISSUES__": safe(review.get("medium_issues", 0)),
        "__LOW_ISSUES__": safe(review.get("low_issues", 0)),
        "__FINDINGS__": findings_html,
        "__FILE_ROWS__": file_rows,
        "__DEPENDENCY_ROWS__": dependency_rows,
        "__LANGUAGES__": languages_html,
        "__TECHNOLOGIES__": technologies_html,
        "__MANAGERS__": managers_html,
        "__AI_ANALYSIS__": safe(ai_review.get("analysis", "No AI analysis available.")),
        "__CHART_DATA__": chart_json,
        "__TOTAL_FUNCTIONS__": str(total_functions),
        "__MISSING_DOCSTRINGS__": str(missing_docstrings),
    }

    for placeholder, value in replacements.items():
        html_content = html_content.replace(placeholder, value)

    output_path.write_text(html_content, encoding="utf-8")
    return output_path
