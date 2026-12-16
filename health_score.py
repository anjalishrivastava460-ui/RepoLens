
def calculate_health_score(quality):

    score = 100

    # Deduct points for complex functions
    score -= quality["complex_functions"] * 3

    # Deduct points for excessively long functions
    score -= quality["long_functions"] * 2

    # Deduct points for missing documentation
    score -= quality["missing_docstrings"] * 1

    # Deduct points for files that failed analysis
    score -= quality["files_failed"] * 5

    # Keep score between 0 and 100
    score = max(0, min(100, score))

    if score >= 85:
        status = "Excellent"
    elif score >= 70:
        status = "Good"
    elif score >= 50:
        status = "Needs Improvement"
    else:
        status = "Poor"

    return {
        "health_score": score,
        "status": status,
        "issues": {
            "complex_functions": quality["complex_functions"],
            "long_functions": quality["long_functions"],
            "missing_docstrings": quality["missing_docstrings"],
            "failed_files": quality["files_failed"]
        }
    }
