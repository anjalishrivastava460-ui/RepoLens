
import os
import json

from dotenv import load_dotenv
from google import genai
from google.genai import types

load_dotenv()


# Primary and fallback Gemini models.
PRIMARY_MODEL = os.getenv(
    "GEMINI_MODEL",
    "gemini-3.8-flash"
)

FALLBACK_MODEL = os.getenv(
    "GEMINI_FALLBACK_MODEL",
    "gemini-3.5-flash-lite"
)


def prepare_ai_context(report_data):
    """
    Build a compact repository context for the Gemini API.
    """

    repository = report_data.get("repository_summary", {})
    quality = report_data.get("code_quality", {})
    code_analysis = report_data.get("code_analysis", {})
    anomaly = report_data.get("anomaly_detection", {})
    review = report_data.get("code_review", {})
    dependencies = report_data.get("dependency_analysis", {})
    health = report_data.get("repository_health", {})
    tech_stack = report_data.get("technology_stack", {})

    repository_summary = {
        "repository_name": repository.get("repository_name"),
        "total_files": repository.get("total_files"),
        "total_directories": repository.get("total_directories"),
        "total_lines": repository.get("total_lines")
    }

    file_summaries = []

    for file in quality.get("file_details", []):
        if "error" in file:
            continue

        functions = file.get("functions", [])

        problematic_functions = [
            {
                "name": function.get("name"),
                "line": function.get("line"),
                "length": function.get("length"),
                "complexity": function.get("complexity"),
                "missing_docstring": function.get(
                    "missing_docstring"
                )
            }
            for function in functions
            if (
                function.get("is_long")
                or function.get("is_complex")
                or function.get("missing_docstring")
            )
        ]

        if problematic_functions:
            file_summaries.append({
                "file": file.get("file"),
                "function_count": file.get("function_count"),
                "long_functions": file.get("long_functions"),
                "complex_functions": file.get("complex_functions"),
                "missing_docstrings": file.get("missing_docstrings"),
                "problematic_functions": problematic_functions[:10]
            })

    anomaly_files = anomaly.get("files", [])

    if isinstance(anomaly_files, list):
        anomaly_files = anomaly_files[:30]
    else:
        anomaly_files = []

    context = {
        "project": report_data.get("project"),

        "repository_summary": repository_summary,

        "technology_stack": {
            "languages": tech_stack.get("languages", {}),
            "technologies": tech_stack.get("technologies", []),
            "package_managers": tech_stack.get("package_managers", [])
        },

        "code_analysis": {
            "analyzed_files": code_analysis.get("analyzed_files"),
            "successful_files": code_analysis.get("successful_files"),
            "failed_files": code_analysis.get("failed_files"),
            "total_functions": code_analysis.get("total_functions"),
            "total_classes": code_analysis.get("total_classes"),
            "total_imports": code_analysis.get("total_imports"),
            "total_todos": code_analysis.get("total_todos")
        },

        "code_quality": {
            "files_analyzed": quality.get("files_analyzed"),
            "files_failed": quality.get("files_failed"),
            "total_functions": quality.get("total_functions"),
            "long_functions": quality.get("long_functions"),
            "complex_functions": quality.get("complex_functions"),
            "missing_docstrings": quality.get("missing_docstrings"),
            "problematic_files": file_summaries[:30]
        },

        "anomaly_detection": {
            "method": anomaly.get("method"),
            "model_used": anomaly.get("model_used"),
            "total_files": anomaly.get("total_files"),
            "anomalies_detected": anomaly.get("anomalies_detected"),
            "files": anomaly_files
        },

        "repository_health": health,

        "dependency_analysis": {
            "total_dependencies": dependencies.get(
                "total_dependencies"
            ),
            "dependencies": dependencies.get("dependencies", [])[:50]
        },

        "code_review": {
            "total_issues": review.get("total_issues"),
            "high_issues": review.get("high_issues"),
            "medium_issues": review.get("medium_issues"),
            "low_issues": review.get("low_issues"),
            "findings": review.get("findings", [])[:30]
        }
    }

    return context


def build_review_prompt(context):
    """
    Create the advanced repository-level review prompt.
    """

    context_text = json.dumps(
        context,
        indent=2,
        default=str
    )

    return f"""
You are a senior software engineer and repository architecture reviewer.

You are working as the GenAI review engine of RepoLens,
an AI-powered repository intelligence platform.

Analyze the repository information provided below.

Produce a detailed but practical engineering report using
the following sections.

1. REPOSITORY OVERVIEW
- Explain the repository's purpose based only on available evidence.
- Summarize its technology stack and structure.
- Describe its overall code quality.

2. IMPORTANT CODE QUALITY ISSUES
- Explain the most important detected problems.
- Explain why each problem matters.
- Discuss potential maintainability or reliability impacts.
- Prioritize high-severity findings.

3. FILE-SPECIFIC IMPROVEMENTS
- Identify files that need attention.
- Explain the metrics or findings that justify each recommendation.
- Suggest practical improvements for those files.

4. ML ANOMALY INSIGHTS
- Explain the anomalies detected by the ML system.
- Mention the affected files and available reasons.
- Do not treat every anomaly as a confirmed software defect.

5. REFACTORING PRIORITIES
- Provide an ordered list of improvements.
- Start with the most important issues.
- Explain what developers should do and why.

6. FINAL ENGINEERING ASSESSMENT
- Summarize the repository's strengths.
- Identify its main weaknesses.
- Give a practical improvement strategy.

IMPORTANT RULES:
- Use only the supplied repository analysis.
- Do not invent source code, functions, dependencies, or defects.
- Do not claim to have inspected raw source code.
- Distinguish measured findings from your own recommendations.
- If information is insufficient, explicitly say so.
- Keep recommendations actionable and technically realistic.

REPOSITORY ANALYSIS DATA:

{context_text}
"""


def generate_with_model(client, model, prompt):
    """
    Generate a review with explicitly configured retry handling.
    """

    retry_options = types.HttpRetryOptions(
        attempts=4,
        initial_delay=1.0,
        max_delay=8.0,
        exp_base=2,
        jitter=1.0,
        http_status_codes=[
            408,
            429,
            500,
            502,
            503,
            504,
            529
        ]
    )

    config = types.GenerateContentConfig(
        temperature=0.3,
        max_output_tokens=6000,
        http_options=types.HttpOptions(
            retry_options=retry_options,
            timeout=120000
        )
    )

    response = client.models.generate_content(
        model=model,
        contents=prompt,
        config=config
    )

    analysis = response.text

    if not analysis or not analysis.strip():
        raise ValueError(
            "Gemini returned an empty response."
        )

    return analysis


def is_temporary_api_error(error):
    """
    Identify errors for which trying another model may help.
    """

    error_text = str(error).lower()

    status_code = (
        getattr(error, "code", None)
        or getattr(error, "status_code", None)
    )

    if status_code in (408, 429, 500, 502, 503, 504, 529):
        return True

    temporary_indicators = [
        "503",
        "unavailable",
        "resource_exhausted",
        "429",
        "500",
        "502",
        "504",
        "529",
        "overloaded",
        "deadline exceeded",
        "timed out"
    ]

    return any(
        indicator in error_text
        for indicator in temporary_indicators
    )


def generate_ai_review(report_data):
    """
    Generate an advanced repository-level AI code review.
    Uses a fallback model if the primary model encounters
    a temporary service error.
    """

    api_key = os.getenv("GEMINI_API_KEY")

    if not api_key:
        return {
            "status": "unavailable",
            "analysis": (
                "AI review could not be generated because "
                "GEMINI_API_KEY was not found. "
                "Other RepoLens analysis results are available."
            )
        }

    try:
        context = prepare_ai_context(report_data)
        prompt = build_review_prompt(context)

        client = genai.Client(api_key=api_key)

        models_to_try = [PRIMARY_MODEL]

        if FALLBACK_MODEL != PRIMARY_MODEL:
            models_to_try.append(FALLBACK_MODEL)

        errors = []

        for index, model in enumerate(models_to_try):

            try:
                print(
                    f"\nGenerating AI review using: {model}"
                )

                analysis = generate_with_model(
                    client,
                    model,
                    prompt
                )

                return {
                    "status": "success",
                    "model_used": model,
                    "analysis": analysis
                }

            except Exception as error:

                errors.append(
                    f"{model}: {str(error)}"
                )

                print(
                    f"\nGemini model {model} failed: {error}"
                )

                # Only try the fallback for temporary errors.
                if not is_temporary_api_error(error):
                    break

                if index < len(models_to_try) - 1:
                    print(
                        "\nTrying the fallback Gemini model..."
                    )

        return {
            "status": "unavailable",
            "model_used": None,
            "analysis": (
                "The advanced AI review could not be generated "
                "because the available Gemini models returned "
                "errors. Static code review, ML anomaly detection, "
                "and repository reports remain available. "
                "Please try again later."
            ),
            "error": "\n".join(errors)
        }

    except Exception as error:

        print("\nAI review error:", str(error))

        return {
            "status": "unavailable",
            "model_used": None,
            "analysis": (
                "AI review could not be generated. "
                "The remaining RepoLens analysis and reports "
                "are still available."
            ),
            "error": str(error)
        }
