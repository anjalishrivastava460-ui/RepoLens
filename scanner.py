
import os
from pathlib import Path
from collections import Counter


IGNORED_DIRS = {
    ".git",
    ".venv",
    ".venv-1",
    ".venv-2",
    ".venv-3",
    "venv",
    "env",
    ".env",
    "__pycache__",
    "node_modules",
    ".idea",
    ".vscode",
    "site-packages",
    "dist-packages",
    ".tox",
    ".pytest_cache",
    ".mypy_cache",
    ".ruff_cache",
    "build",
    "dist"
}

IGNORED_FILES = {
    ".env",
    ".env.local",
    ".env.development",
    ".env.production"
}


def scan_repository(repo_path):
    """
    Scans a repository and collects structural information.

    Excludes virtual environments, generated files,
    caches and third-party dependency directories.
    """

    root = Path(repo_path).resolve()

    if not root.exists():
        raise FileNotFoundError(
            "Repository path does not exist."
        )

    if not root.is_dir():
        raise NotADirectoryError(
            "Provided path is not a directory."
        )

    all_files = []
    directories = set()
    extensions = Counter()
    total_lines = 0

    for current_root, dirnames, filenames in os.walk(root):

        # Remove ignored directories before traversing them.
        dirnames[:] = [
            directory
            for directory in dirnames
            if directory.lower() not in IGNORED_DIRS
        ]

        current_path = Path(current_root)

        # Record valid repository directories.
        for directory in dirnames:
            directory_path = current_path / directory
            relative_directory = directory_path.relative_to(root)
            directories.add(str(relative_directory))

        for filename in filenames:

            if filename.lower() in IGNORED_FILES:
                continue

            file_path = current_path / filename

            try:
                relative_path = file_path.relative_to(root)
            except ValueError:
                continue

            all_files.append(str(relative_path))

            if file_path.suffix:
                extensions[file_path.suffix.lower()] += 1

            try:
                with file_path.open(
                    "r",
                    encoding="utf-8",
                    errors="ignore"
                ) as file:
                    total_lines += sum(
                        1 for _ in file
                    )

            except OSError:
                continue

    return {
        "repository_name": root.name,
        "repository_path": str(root),
        "total_files": len(all_files),
        "total_directories": len(directories),
        "total_lines": total_lines,
        "extensions": dict(extensions),
        "files": all_files
    }
