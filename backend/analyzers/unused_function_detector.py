
import ast
from pathlib import PurePosixPath


def _module_name(filename):
    path = PurePosixPath(filename.replace("\\", "/"))

    if path.name == "__init__.py":
        return ".".join(path.parent.parts)

    return ".".join(path.with_suffix("").parts)


def _parse_code(code):
    try:
        return ast.parse(code)
    except (SyntaxError, TypeError):
        return None


def _collect_functions(tree):
    functions = {}

    class FunctionVisitor(ast.NodeVisitor):
        def visit_FunctionDef(self, node):
            functions[node.name] = node.lineno
            self.generic_visit(node)

        def visit_AsyncFunctionDef(self, node):
            functions[node.name] = node.lineno
            self.generic_visit(node)

    FunctionVisitor().visit(tree)
    return functions


def _collect_imports(tree):
    imports = {}

    for node in ast.walk(tree):
        if isinstance(node, ast.ImportFrom):
            module = node.module or ""

            for item in node.names:
                if item.name == "*":
                    continue

                local_name = item.asname or item.name
                imports[local_name] = (module, item.name)

        elif isinstance(node, ast.Import):
            for item in node.names:
                local_name = item.asname or item.name
                imports[local_name] = (item.name, None)

    return imports


def _collect_calls(tree, imports, module_lookup):
    used_functions = set()

    class CallVisitor(ast.NodeVisitor):
        def visit_Call(self, node):
            if isinstance(node.func, ast.Name):
                name = node.func.id

                if name in imports:
                    module, original_name = imports[name]

                    if original_name:
                        target_file = module_lookup.get(module)

                        if target_file:
                            used_functions.add(
                                (target_file, original_name)
                            )
                else:
                    used_functions.add((None, name))

            elif isinstance(node.func, ast.Attribute):
                if isinstance(node.func.value, ast.Name):
                    module_alias = node.func.value.id

                    if module_alias in imports:
                        module, _ = imports[module_alias]
                        target_file = module_lookup.get(module)

                        if target_file:
                            used_functions.add(
                                (target_file, node.func.attr)
                            )

            self.generic_visit(node)

    CallVisitor().visit(tree)
    return used_functions


def detect_unused_functions(
    code: str,
    project_files: dict | None = None
) -> list:
    if not isinstance(code, str) or not code.strip():
        return []

    current_tree = _parse_code(code)

    if current_tree is None:
        return []

    if not project_files:
        project_files = {}

    parsed_files = {}
    module_lookup = {}

    for filename, source in project_files.items():
        if not filename.lower().endswith(".py"):
            continue

        if not isinstance(source, str):
            continue

        tree = _parse_code(source)

        if tree is None:
            continue

        normalized_filename = filename.replace("\\", "/")
        parsed_files[normalized_filename] = tree
        module_lookup[_module_name(filename)] = normalized_filename

    current_filename = None

    for filename, source in project_files.items():
        if source == code and filename.replace("\\", "/") in parsed_files:
            current_filename = filename.replace("\\", "/")
            break

    if current_filename is None:
        current_filename = "__current__.py"
        parsed_files[current_filename] = current_tree

    used_functions = set()

    for filename, tree in parsed_files.items():
        imports = _collect_imports(tree)

        used_functions.update(
            _collect_calls(tree, imports, module_lookup)
        )

    current_functions = _collect_functions(current_tree)
    suggestions = []

    for name, line in current_functions.items():
        exact_reference = (current_filename, name)
        generic_reference = (None, name)

        if (
            exact_reference not in used_functions
            and generic_reference not in used_functions
        ):
            suggestions.append({
                "type": "unused_function",
                "severity": "low",
                "function": name,
                "line": line,
                "description": (
                    f"Function '{name}' is defined but no call "
                    "to it was detected in the analyzed project."
                )
            })

    return suggestions
