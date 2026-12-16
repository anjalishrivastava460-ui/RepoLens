
import argparse
from pathlib import Path

from scanner import scan_repository
from tech_detector import detect_tech_stack
from code_analyzer import analyze_repository_code
from code_quality import analyze_code_quality
from anomaly_detector import detect_anomalies
from code_review import generate_code_review
from health_score import calculate_health_score
from dependency_analyzer import analyze_dependencies
from report_generator import generate_json_report
from html_report import generate_html_report
from ai_reviewer import generate_ai_review


def main():
    parser = argparse.ArgumentParser(
        description="RepoLens - Repository Analysis Tool"
    )

    parser.add_argument(
        "path",
        help="Path of the repository to analyse"
    )

    args = parser.parse_args()

    try:
        # 1. Repository scanning
        result = scan_repository(args.path)

        print("\n========== REPOLENS ==========")
        print("Repository:", result["repository_name"])
        print("Total Files:", result["total_files"])
        print("Total Directories:", result["total_directories"])
        print("Total Lines:", result["total_lines"])

        # 2. Technology detection
        tech_stack = detect_tech_stack(args.path, result)

        print("\n========== TECH STACK ==========")

        print("\nProgramming Languages:")
        for language, count in tech_stack["languages"].items():
            print(f"{language}: {count} files")

        print("\nDetected Technologies:")
        for technology in tech_stack["technologies"]:
            print(technology)

        print("\nPackage Managers:")
        for manager in tech_stack["package_managers"]:
            print(manager)

        # 3. Repository code analysis
        code_analysis = analyze_repository_code(args.path, result)

        print("\n========== CODE ANALYSIS ==========")
        print("Python Files Analyzed:", code_analysis["analyzed_files"])
        print("Successfully Analyzed:", code_analysis["successful_files"])
        print("Failed Files:", code_analysis["failed_files"])
        print("Total Functions:", code_analysis["total_functions"])
        print("Total Classes:", code_analysis["total_classes"])
        print("Total Imports:", code_analysis["total_imports"])
        print("TODO/FIXME Comments:", code_analysis["total_todos"])

        # 4. Code quality analysis
        quality = analyze_code_quality(args.path, result)

        print("\n========== CODE QUALITY ANALYSIS ==========")
        print("Files Analyzed:", quality["files_analyzed"])
        print("Files Failed:", quality["files_failed"])
        print("Total Functions:", quality["total_functions"])
        print("Long Functions:", quality["long_functions"])
        print("Complex Functions:", quality["complex_functions"])
        print("Missing Docstrings:", quality["missing_docstrings"])

        # 5. ML anomaly detection
        anomaly_report = detect_anomalies(quality)

        print("\n========== ML ANOMALY DETECTION ==========")
        print("Method:", anomaly_report.get("method", "Unknown"))
        print("Files Analyzed:", anomaly_report.get("total_files", 0))
        print(
            "Anomalies Detected:",
            anomaly_report.get("anomalies_detected", 0)
        )

        # 6. Static code review
        review_report = generate_code_review(quality)

        print("\n========== CODE REVIEW ==========")
        print("Total Issues:", review_report["total_issues"])
        print("High Priority:", review_report["high_issues"])
        print("Medium Priority:", review_report["medium_issues"])
        print("Low Priority:", review_report["low_issues"])

        # 7. Repository health
        health = calculate_health_score(quality)

        print("\n========== REPOSITORY HEALTH ==========")
        print("Health Score:", health["health_score"], "/100")
        print("Repository Status:", health["status"])

        print("\nIssues Detected:")
        for issue, count in health["issues"].items():
            print(f"{issue}: {count}")

        # 8. Dependency analysis
        dependency_report = analyze_dependencies(args.path)

        print("\n========== DEPENDENCY ANALYSIS ==========")
        print(
            "Total Dependencies:",
            dependency_report["total_dependencies"]
        )

        for dependency in dependency_report["dependencies"]:
            print("\nPackage:", dependency["name"])
            print("Version:", dependency["version"])
            print("Ecosystem:", dependency["ecosystem"])
            print("Type:", dependency["type"])

        # 9. Prepare complete context for GenAI review
        ai_context = {
            "project": result["repository_name"],
            "repository_summary": result,
            "technology_stack": tech_stack,
            "code_analysis": code_analysis,
            "code_quality": quality,
            "anomaly_detection": anomaly_report,
            "repository_health": health,
            "dependency_analysis": dependency_report,
            "code_review": review_report
        }

        # 10. Generate advanced AI review
        print("\n========== ADVANCED GENAI CODE REVIEW ==========")

        ai_review = generate_ai_review(ai_context)

        print("AI Review Status:", ai_review.get("status", "unknown"))
        print(ai_review.get("analysis", "No AI analysis available."))

        # 11. Assemble complete report
        report_data = {
            **ai_context,
            "ai_review": ai_review
        }

        # 12. Generate JSON report
        repo_path = Path(args.path).resolve()

        output_path = (
            repo_path.parent /
            f"{repo_path.name}_repolens_report.json"
        )

        generated_file = generate_json_report(
            report_data,
            output_path
        )

        print("\n========== REPORT GENERATION ==========")
        print("JSON Report Generated Successfully!")
        print("Report Location:", generated_file)

        # 13. Generate HTML dashboard
        html_output_path = output_path.with_suffix(".html")

        html_file = generate_html_report(
            report_data,
            html_output_path
        )

        print("HTML Report Generated:", html_file)

    except (FileNotFoundError, NotADirectoryError) as error:
        print("Error:", error)


if __name__ == "__main__":
    main()
