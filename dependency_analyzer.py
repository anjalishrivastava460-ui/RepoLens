
import json
import re
from pathlib import Path


def analyze_dependencies(repo_path):
    """
    Analyze external dependencies in a repository.
    Supports Python requirements.txt and JavaScript package.json.
    """

    repo_path = Path(repo_path)

    dependencies = []

    # -----------------------------
    # Python dependencies
    # -----------------------------

    requirements_file = repo_path / "requirements.txt"

    if requirements_file.exists():

        with open(requirements_file, "r", encoding="utf-8") as file:

            for line in file:

                line = line.strip()

                if not line or line.startswith("#"):
                    continue

                if line.startswith(("-", ".")):
                    continue

                match = re.match(
                    r"^([A-Za-z0-9_.-]+)\s*(.*)$",
                    line
                )

                if match:
                    dependencies.append({
                        "name": match.group(1),
                        "version": match.group(2).strip(),
                        "ecosystem": "Python",
                        "type": "Production"
                    })

    # -----------------------------
    # JavaScript dependencies
    # -----------------------------

    package_file = repo_path / "package.json"

    if package_file.exists():

        with open(package_file, "r", encoding="utf-8") as file:

            data = json.load(file)

        for package, version in data.get(
            "dependencies", {}
        ).items():

            dependencies.append({
                "name": package,
                "version": version,
                "ecosystem": "JavaScript",
                "type": "Production"
            })

        for package, version in data.get(
            "devDependencies", {}
        ).items():

            dependencies.append({
                "name": package,
                "version": version,
                "ecosystem": "JavaScript",
                "type": "Development"
            })

    return {
        "total_dependencies": len(dependencies),
        "dependencies": dependencies
    }
