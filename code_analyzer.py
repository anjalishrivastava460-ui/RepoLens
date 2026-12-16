
import ast
import tokenize
from pathlib import Path


def analyze_python_file(file_path):

    path = Path(file_path)

    try:
        source_code = path.read_text(
            encoding="utf-8",
            errors="ignore"
        )

        tree = ast.parse(source_code)

    except (SyntaxError, OSError, ValueError) as error:
        return {
            "file": str(path),
            "error": str(error)
        }

    functions = []
    classes = []
    imports = set()
    todos = []

    # Analyse the structure of Python code
    for node in ast.walk(tree):

        if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)):
            functions.append(node.name)

        elif isinstance(node, ast.ClassDef):
            classes.append(node.name)

        elif isinstance(node, ast.Import):
            for alias in node.names:
                imports.add(alias.name.split(".")[0])

        elif isinstance(node, ast.ImportFrom):
            if node.module:
                imports.add(node.module.split(".")[0])

    # Find TODO and FIXME comments
    try:
        with path.open(
            "rb"
        ) as file:
            for token in tokenize.tokenize(file.readline):

                if token.type == tokenize.COMMENT:
                    comment = token.string.upper()

                    if "TODO" in comment or "FIXME" in comment:
                        todos.append({
                            "line": token.start[0],
                            "comment": token.string
                        })

    except (OSError, tokenize.TokenError):
        pass

    return {
        "file": str(path),
        "functions": functions,
        "function_count": len(functions),
        "classes": classes,
        "class_count": len(classes),
        "imports": sorted(imports),
        "import_count": len(imports),
        "todos": todos,
        "todo_count": len(todos),
        "lines_of_code": len(source_code.splitlines())
    }


def analyze_repository_code(repo_path, scan_result):

    root = Path(repo_path).resolve()

    analysis_results = []

    for filename in scan_result["files"]:

        if Path(filename).suffix.lower() != ".py":
            continue

        file_path = root / filename

        result = analyze_python_file(file_path)

        analysis_results.append(result)

    valid_results = [
        result for result in analysis_results
        if "error" not in result
    ]

    return {
        "analyzed_files": len(analysis_results),
        "successful_files": len(valid_results),
        "failed_files": len(analysis_results) - len(valid_results),
        "total_functions": sum(
            result["function_count"] for result in valid_results
        ),
        "total_classes": sum(
            result["class_count"] for result in valid_results
        ),
        "total_imports": sum(
            result["import_count"] for result in valid_results
        ),
        "total_todos": sum(
            result["todo_count"] for result in valid_results
        ),
        "file_details": analysis_results
    }
