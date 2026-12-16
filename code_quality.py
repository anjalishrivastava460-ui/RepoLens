
import ast
from pathlib import Path


class ComplexityVisitor(ast.NodeVisitor):

    def __init__(self, root_function):
        self.root_function = root_function
        self.complexity = 1

    def visit_FunctionDef(self, node):
        if node is not self.root_function:
            return
        for statement in node.body:
            self.visit(statement)

    def visit_AsyncFunctionDef(self, node):
        if node is not self.root_function:
            return
        for statement in node.body:
            self.visit(statement)

    def visit_ClassDef(self, node):
        # Do not include nested class logic
        return

    def visit_Lambda(self, node):
        return

    def visit_If(self, node):
        self.complexity += 1
        self.generic_visit(node)

    def visit_For(self, node):
        self.complexity += 1
        self.generic_visit(node)

    def visit_AsyncFor(self, node):
        self.complexity += 1
        self.generic_visit(node)

    def visit_While(self, node):
        self.complexity += 1
        self.generic_visit(node)

    def visit_ExceptHandler(self, node):
        self.complexity += 1
        self.generic_visit(node)

    def visit_IfExp(self, node):
        self.complexity += 1
        self.generic_visit(node)

    def visit_BoolOp(self, node):
        self.complexity += len(node.values) - 1
        self.generic_visit(node)

    def visit_comprehension(self, node):
        self.complexity += len(node.ifs)
        self.generic_visit(node)


def analyze_function_quality(function):

    start_line = function.lineno
    end_line = function.end_lineno or start_line

    function_length = end_line - start_line + 1

    visitor = ComplexityVisitor(function)

    for statement in function.body:
        visitor.visit(statement)

    complexity = visitor.complexity

    return {
        "name": function.name,
        "line": start_line,
        "length": function_length,
        "complexity": complexity,
        "missing_docstring": ast.get_docstring(function) is None,
        "is_long": function_length > 50,
        "is_complex": complexity > 10
    }


def analyze_code_quality(repo_path, scan_result):

    root = Path(repo_path).resolve()

    file_results = []

    for filename in scan_result["files"]:

        relative_path = Path(filename)

        if relative_path.suffix.lower() != ".py":
            continue

        file_path = (
            relative_path
            if relative_path.is_absolute()
            else root / relative_path
        )

        try:
            source = file_path.read_text(
                encoding="utf-8",
                errors="ignore"
            )

            tree = ast.parse(source)

            function_results = []

            for node in ast.walk(tree):

                if isinstance(
                    node,
                    (ast.FunctionDef, ast.AsyncFunctionDef)
                ):
                    function_results.append(
                        analyze_function_quality(node)
                    )

            file_results.append({
                "file": str(filename),
                "functions": function_results,
                "function_count": len(function_results),
                "long_functions": sum(
                    f["is_long"] for f in function_results
                ),
                "complex_functions": sum(
                    f["is_complex"] for f in function_results
                ),
                "missing_docstrings": sum(
                    f["missing_docstring"] for f in function_results
                )
            })

        except (OSError, SyntaxError, ValueError) as error:

            file_results.append({
                "file": str(filename),
                "error": str(error)
            })

    valid_files = [
        file for file in file_results
        if "error" not in file
    ]

    all_functions = [
        function
        for file in valid_files
        for function in file["functions"]
    ]

    return {
        "files_analyzed": len(valid_files),
        "files_failed": len(file_results) - len(valid_files),
        "total_functions": len(all_functions),
        "long_functions": sum(
            f["is_long"] for f in all_functions
        ),
        "complex_functions": sum(
            f["is_complex"] for f in all_functions
        ),
        "missing_docstrings": sum(
            f["missing_docstring"] for f in all_functions
        ),
        "file_details": file_results
    }
