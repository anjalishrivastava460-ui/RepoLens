
import json
from datetime import datetime
from pathlib import Path


def generate_json_report(report_data, output_path):
    """
    Generate and save a structured JSON report.
    """

    output_path = Path(output_path)

    # Create parent directory if it doesn't exist
    output_path.parent.mkdir(parents=True, exist_ok=True)

    # Add report generation timestamp
    report_data["generated_at"] = datetime.now().isoformat(
        timespec="seconds"
    )

    with open(output_path, "w", encoding="utf-8") as file:

        json.dump(
            report_data,
            file,
            indent=4,
            default=str
        )

    return output_path
