
from pathlib import Path
from statistics import median

from sklearn.ensemble import IsolationForest


def extract_file_features(file_details):
    """
    Convert code-quality analysis into numerical features
    that can be used by the Isolation Forest model.
    """

    features = []
    valid_files = []

    for file_data in file_details:

        if "error" in file_data:
            continue

        functions = file_data.get("functions", [])

        function_lengths = [
            function.get("length", 0)
            for function in functions
        ]

        function_complexities = [
            function.get("complexity", 1)
            for function in functions
        ]

        function_count = file_data.get("function_count", 0)

        average_length = (
            sum(function_lengths) / len(function_lengths)
            if function_lengths else 0
        )

        average_complexity = (
            sum(function_complexities) / len(function_complexities)
            if function_complexities else 0
        )

        feature_row = [
            function_count,
            file_data.get("long_functions", 0),
            file_data.get("complex_functions", 0),
            file_data.get("missing_docstrings", 0),
            average_length,
            max(function_lengths, default=0),
            average_complexity,
            max(function_complexities, default=0)
        ]

        features.append(feature_row)
        valid_files.append(file_data)

    return features, valid_files


def get_anomaly_reasons(file_data, repository_medians):
    """
    Explain which code-quality metrics stand out
    compared with the repository's median values.
    """

    metrics = {
        "function_count": file_data.get("function_count", 0),
        "long_functions": file_data.get("long_functions", 0),
        "complex_functions": file_data.get("complex_functions", 0),
        "missing_docstrings": file_data.get("missing_docstrings", 0)
    }

    reasons = []

    for metric, value in metrics.items():

        if value > repository_medians.get(metric, 0):
            readable_name = metric.replace("_", " ")
            reasons.append(
                f"{readable_name.capitalize()} "
                f"({value}) is above the repository median."
            )

    if not reasons:
        reasons.append(
            "The combination of code-quality metrics "
            "is unusual compared with other files."
        )

    return reasons


def detect_anomalies(quality_report):
    """
    Detect unusual Python files using Isolation Forest.

    For very small repositories or repositories without
    enough variation, use a transparent rule-based fallback.
    """

    file_details = quality_report.get("file_details", [])

    features, valid_files = extract_file_features(file_details)

    total_files = len(valid_files)

    result_files = []

    if total_files == 0:
        return {
            "method": "Isolation Forest",
            "model_used": False,
            "total_files": 0,
            "anomalies_detected": 0,
            "files": [],
            "message": "No valid Python files were available for analysis."
        }

    metric_names = [
        "function_count",
        "long_functions",
        "complex_functions",
        "missing_docstrings"
    ]

    repository_medians = {}

    for metric in metric_names:
        repository_medians[metric] = median(
            file.get(metric, 0) for file in valid_files
        )

    # Isolation Forest needs enough observations to be useful.
    # It also needs variation between the feature vectors.

    unique_feature_rows = {
        tuple(row) for row in features
    }

    use_ml_model = (
        total_files >= 5
        and len(unique_feature_rows) >= 2
    )

    if use_ml_model:

        model = IsolationForest(
            n_estimators=100,
            contamination="auto",
            random_state=42
        )

        predictions = model.fit_predict(features)
        scores = model.decision_function(features)

        for index, file_data in enumerate(valid_files):

            is_anomaly = predictions[index] == -1

            reasons = (
                get_anomaly_reasons(
                    file_data,
                    repository_medians
                )
                if is_anomaly else []
            )

            unusual_metric_count = sum(
                file_data.get(metric, 0)
                > repository_medians.get(metric, 0)
                for metric in metric_names
            )

            severity = (
                "High" if unusual_metric_count >= 2
                else "Medium" if is_anomaly
                else "Normal"
            )

            result_files.append({
                "file": file_data.get("file", "Unknown"),
                "is_anomaly": bool(is_anomaly),
                "status": "Anomaly" if is_anomaly else "Normal",
                "severity": severity,
                "anomaly_score": round(
                    float(-scores[index]), 4
                ),
                "reasons": reasons
            })

        method = "Isolation Forest"
        model_used = True

    else:

        # Fallback for small repositories.
        # These are heuristic checks, not ML predictions.

        for file_data in valid_files:

            reasons = []

            if file_data.get("complex_functions", 0) > 0:
                reasons.append(
                    "Contains one or more complex functions."
                )

            if file_data.get("long_functions", 0) > 0:
                reasons.append(
                    "Contains one or more long functions."
                )

            is_anomaly = len(reasons) > 0

            result_files.append({
                "file": file_data.get("file", "Unknown"),
                "is_anomaly": is_anomaly,
                "status": "Anomaly" if is_anomaly else "Normal",
                "severity": (
                    "High" if len(reasons) >= 2
                    else "Medium" if is_anomaly
                    else "Normal"
                ),
                "anomaly_score": None,
                "reasons": reasons
            })

        method = "Rule-based fallback"
        model_used = False

    anomalies_detected = sum(
        file["is_anomaly"] for file in result_files
    )

    return {
        "method": method,
        "model_used": model_used,
        "total_files": total_files,
        "anomalies_detected": anomalies_detected,
        "files": result_files,
        "message": (
            "Anomaly detection completed successfully."
            if model_used
            else
            "A rule-based fallback was used because "
            "the repository had too few files or "
            "insufficient variation for ML."
        )
    }
