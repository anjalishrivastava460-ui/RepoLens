
import json
import re
from pathlib import Path
from collections import Counter

LANGUAGE_MAP = {
    ".py": "Python",
    ".js": "JavaScript",
    ".ts": "TypeScript",
    ".jsx": "JavaScript",
    ".tsx": "TypeScript",
    ".java": "Java",
    ".cpp": "C++",
    ".c": "C",
    ".go": "Go",
    ".rs": "Rust",
    ".html": "HTML",
    ".css": "CSS",
    ".sql": "SQL"
}


FRAMEWORK_MAP = {
    "fastapi": "FastAPI",
    "django": "Django",
    "flask": "Flask",
    "streamlit": "Streamlit",
    "tensorflow": "TensorFlow",
    "torch": "PyTorch",
    "scikit-learn": "Scikit-learn",
    "langchain": "LangChain",
    "transformers": "Hugging Face Transformers"
}


def read_python_dependencies(root):
    dependencies = set()

    requirements = root / "requirements.txt"

    if requirements.exists():
        for line in requirements.read_text(
            encoding="utf-8", errors="ignore"
        ).splitlines():

            line = line.strip()

            if not line or line.startswith("#") or line.startswith("-"):
                continue

            package = re.split(r"[<=>!~;\[]", line)[0]
            dependencies.add(package.lower().replace("_", "-"))

    pyproject = root / "pyproject.toml"

    if pyproject.exists():
        content = pyproject.read_text(
            encoding="utf-8", errors="ignore"
        ).lower()

        for package in FRAMEWORK_MAP:
            if re.search(
                rf"(?<![\w-]){re.escape(package)}(?![\w-])",
                content
            ):
                dependencies.add(package)

    return dependencies


def read_javascript_dependencies(root):
    dependencies = set()

    package_file = root / "package.json"

    if package_file.exists():
        try:
            data = json.loads(
                package_file.read_text(encoding="utf-8")
            )

            dependencies.update(
                data.get("dependencies", {}).keys()
            )

            dependencies.update(
                data.get("devDependencies", {}).keys()
            )

        except (json.JSONDecodeError, OSError):
            pass

    return dependencies


def detect_tech_stack(repo_path, scan_result):

    root = Path(repo_path).resolve()

    # Detect programming languages
    language_counts = Counter()

    for filename in scan_result["files"]:
        extension = Path(filename).suffix.lower()

        if extension in LANGUAGE_MAP:
            language_counts[LANGUAGE_MAP[extension]] += 1

    # Read project dependencies
    python_dependencies = read_python_dependencies(root)
    javascript_dependencies = read_javascript_dependencies(root)

    all_dependencies = (
        python_dependencies | javascript_dependencies
    )

    # Identify known frameworks and libraries
    detected_technologies = []

    for package, technology in FRAMEWORK_MAP.items():
        if package in all_dependencies:
            detected_technologies.append(technology)

    # Identify package managers
    package_managers = []

    if (root / "requirements.txt").exists():
        package_managers.append("pip")

    if (root / "pyproject.toml").exists():
        package_managers.append("Poetry / pip / other PEP 621 tool")

    if (root / "package-lock.json").exists():
        package_managers.append("npm")

    if (root / "yarn.lock").exists():
        package_managers.append("Yarn")

    if (root / "pnpm-lock.yaml").exists():
        package_managers.append("pnpm")

    return {
        "languages": dict(language_counts),
        "technologies": detected_technologies,
        "package_managers": package_managers,
        "dependencies": sorted(all_dependencies)
    }
