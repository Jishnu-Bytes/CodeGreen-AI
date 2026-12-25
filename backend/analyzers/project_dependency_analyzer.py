
import ast
import sys

from importlib.metadata import packages_distributions
from pathlib import PurePosixPath


def _module_name(filename: str) -> str:
    """Convert a Python file path into a dotted module name."""
    path = PurePosixPath(filename.replace("\\", "/"))
    parts = list(path.with_suffix("").parts)

    if parts and parts[-1] == "__init__":
        parts.pop()

    return ".".join(parts)


def _resolve_relative_import(
    module: str | None,
    level: int,
    current_package: str
) -> str:
    """Resolve a relative import into an absolute module name."""
    if level == 0:
        return module or ""

    package_parts = current_package.split(".") if current_package else []
    remove_count = level - 1

    if remove_count > len(package_parts):
        return ""

    if remove_count:
        package_parts = package_parts[:-remove_count]

    if module:
        package_parts.extend(module.split("."))

    return ".".join(package_parts)


def _get_import_classification():
    standard_library = set(sys.stdlib_module_names)

    try:
        installed_packages = set(packages_distributions().keys())
    except Exception:
        installed_packages = set()

    return standard_library, installed_packages


def _find_internal_module(imported_module, module_to_file):
    return module_to_file.get(imported_module)


def _find_circular_dependencies(dependencies: list) -> list:
    """Find simple directed dependency cycles in a project."""
    graph = {}

    for dependency in dependencies:
        source = dependency["source"]
        target = dependency["target"]

        graph.setdefault(source, set()).add(target)
        graph.setdefault(target, set())

    cycles = []

    # Starting each search at the lexicographically smallest node
    # in a cycle avoids reporting the same cycle from every rotation.
    for start in sorted(graph):
        path = [start]
        visited = {start}

        def search(current):
            for neighbor in sorted(graph[current]):
                if neighbor == start and len(path) > 1:
                    cycles.append(path.copy() + [start])
                    continue

                # Only visit nodes >= start. This ensures that
                # start is the smallest node in each reported cycle.
                if neighbor < start or neighbor in visited:
                    continue

                visited.add(neighbor)
                path.append(neighbor)

                search(neighbor)

                path.pop()
                visited.remove(neighbor)

        search(start)

    return [
        {
            "cycle": cycle,
            "severity": "warning"
        }
        for cycle in cycles
    ]


def analyze_project_dependencies(files: dict) -> dict:
    """Analyze imports and dependencies across Python project files."""

    if not files:
        return {
            "status": "error",
            "message": "No project files provided.",
            "total_files": 0,
            "total_dependencies": 0,
            "dependencies": [],
            "internal_dependencies": [],
            "circular_dependency_count": 0,
            "circular_dependencies": [],
            "standard_library_imports": [],
            "third_party_imports": [],
            "external_imports": [],
            "unresolved_imports": [],
            "diagnostics": []
        }

    module_to_file = {}

    for filename in files:
        if filename.lower().endswith(".py"):
            module_name = _module_name(filename)
            if module_name:
                module_to_file[module_name] = filename

    standard_library, installed_packages = _get_import_classification()

    dependencies = []
    standard_library_imports = []
    third_party_imports = []
    unresolved_imports = []
    diagnostics = []

    for filename, code in files.items():
        if not filename.lower().endswith(".py"):
            continue

        try:
            tree = ast.parse(code)
        except SyntaxError as error:
            diagnostics.append({
                "filename": filename,
                "code": "DEP001",
                "severity": "error",
                "message": (
                    "Cannot analyze imports because "
                    "the file has a syntax error."
                ),
                "line": error.lineno
            })
            continue

        current_module = _module_name(filename)

        if (
            filename.replace("\\", "/").endswith("/__init__.py")
            or filename == "__init__.py"
        ):
            current_package = current_module
        else:
            current_package = current_module.rpartition(".")[0]

        imported_modules = set()

        for node in ast.walk(tree):
            if isinstance(node, ast.Import):
                for alias in node.names:
                    imported_modules.add(alias.name)

            elif isinstance(node, ast.ImportFrom):
                resolved = _resolve_relative_import(
                    node.module,
                    node.level,
                    current_package
                )

                if not resolved:
                    diagnostics.append({
                        "filename": filename,
                        "code": "DEP002",
                        "severity": "warning",
                        "message": "Could not resolve relative import.",
                        "line": node.lineno
                    })
                    continue

                # Prefer actual project submodules over package
                # initializer files for "from package import module".
                submodules = []

                for alias in node.names:
                    if alias.name == "*":
                        continue

                    possible_submodule = f"{resolved}.{alias.name}"

                    if possible_submodule in module_to_file:
                        submodules.append(possible_submodule)

                if submodules:
                    imported_modules.update(submodules)
                else:
                    imported_modules.add(resolved)

        for imported_module in sorted(imported_modules):
            if not imported_module:
                continue

            target_file = _find_internal_module(
                imported_module,
                module_to_file
            )

            if target_file and target_file != filename:
                dependencies.append({
                    "source": filename,
                    "target": target_file,
                    "module": imported_module
                })
                continue

            if target_file == filename:
                continue

            root_module = imported_module.split(".")[0]

            if root_module in standard_library:
                standard_library_imports.append({
                    "filename": filename,
                    "module": imported_module
                })
            elif root_module in installed_packages:
                third_party_imports.append({
                    "filename": filename,
                    "module": imported_module
                })
            else:
                unresolved_imports.append({
                    "filename": filename,
                    "module": imported_module,
                    "severity": "warning",
                    "message": (
                        "Import could not be resolved within "
                        "the uploaded project or current environment."
                    )
                })

    def remove_duplicates(items):
        unique = {
            (item["filename"], item["module"]): item
            for item in items
        }
        return list(unique.values())

    unique_dependencies = {
        (item["source"], item["target"], item["module"]): item
        for item in dependencies
    }
    dependencies = list(unique_dependencies.values())

    standard_library_imports = remove_duplicates(standard_library_imports)
    third_party_imports = remove_duplicates(third_party_imports)
    unresolved_imports = remove_duplicates(unresolved_imports)

    circular_dependencies = _find_circular_dependencies(dependencies)

    for circular_dependency in circular_dependencies:
        diagnostics.append({
            "code": "DEP003",
            "severity": "warning",
            "message": (
                "Circular dependency detected: "
                + " -> ".join(circular_dependency["cycle"])
            )
        })

    external_imports = standard_library_imports + third_party_imports

    return {
        "status": "success",
        "total_files": len(module_to_file),
        "total_dependencies": len(dependencies),
        "dependencies": dependencies,
        "internal_dependencies": dependencies,
        "circular_dependency_count": len(circular_dependencies),
        "circular_dependencies": circular_dependencies,
        "standard_library_imports": standard_library_imports,
        "third_party_imports": third_party_imports,
        "external_imports": external_imports,
        "unresolved_imports": unresolved_imports,
        "diagnostics": diagnostics
    }
