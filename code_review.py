
def generate_code_review(quality):
    """
    Generate actionable code review findings
    using the results from code quality analysis.
    """

    findings = []

    file_details = quality.get("file_details", [])

    for file_data in file_details:

        filename = file_data.get("file", "Unknown file")

        functions = file_data.get("functions", [])

        for function in functions:

            function_name = function.get("name", "Unknown")
            line_number = function.get("line", 0)
            complexity = function.get("complexity", 0)
            length = function.get("length", 0)

            # Rule 1: High cyclomatic complexity
            if function.get("is_complex", False):

                findings.append({
                    "file": filename,
                    "function": function_name,
                    "line": line_number,
                    "severity": "High",
                    "issue": "High cyclomatic complexity",
                    "details": (
                        f"Function has a complexity score of {complexity}."
                    ),
                    "recommendation": (
                        "Simplify conditional branches and divide "
                        "the function into smaller helper functions."
                    )
                })

            # Rule 2: Excessively long function
            if function.get("is_long", False):

                findings.append({
                    "file": filename,
                    "function": function_name,
                    "line": line_number,
                    "severity": "Medium",
                    "issue": "Function is too long",
                    "details": (
                        f"Function contains {length} lines of code."
                    ),
                    "recommendation": (
                        "Split the function into smaller functions "
                        "with clearly defined responsibilities."
                    )
                })

            # Rule 3: Missing docstring
            if function.get("missing_docstring", False):

                findings.append({
                    "file": filename,
                    "function": function_name,
                    "line": line_number,
                    "severity": "Low",
                    "issue": "Missing function docstring",
                    "details": (
                        "The function does not have a docstring."
                    ),
                    "recommendation": (
                        "Add a descriptive docstring explaining "
                        "the function's purpose, parameters and return value."
                    )
                })

    # Sort findings by severity
    severity_order = {
        "High": 1,
        "Medium": 2,
        "Low": 3
    }

    findings.sort(
        key=lambda item: severity_order[item["severity"]]
    )

    return {
        "total_issues": len(findings),
        "high_issues": sum(
            item["severity"] == "High" for item in findings
        ),
        "medium_issues": sum(
            item["severity"] == "Medium" for item in findings
        ),
        "low_issues": sum(
            item["severity"] == "Low" for item in findings
        ),
        "findings": findings
    }
