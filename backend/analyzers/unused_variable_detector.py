
import ast
from collections import defaultdict


class ScopeUsageVisitor(ast.NodeVisitor):
    def __init__(self):
        self.scopes = []

    def analyze_scope(self, node, scope_name):
        assigned = defaultdict(list)
        used = set()
        imported = defaultdict(list)

        class LocalVisitor(ast.NodeVisitor):
            def visit_Name(self, child):
                if isinstance(child.ctx, ast.Store):
                    assigned[child.id].append(child.lineno)
                elif isinstance(child.ctx, ast.Load):
                    used.add(child.id)

            def visit_Import(self, child):
                for alias in child.names:
                    name = alias.asname or alias.name.split(".")[0]
                    imported[name].append(child.lineno)

            def visit_ImportFrom(self, child):
                for alias in child.names:
                    if alias.name != "*":
                        name = alias.asname or alias.name
                        imported[name].append(child.lineno)

            def visit_FunctionDef(self, child):
                return

            def visit_AsyncFunctionDef(self, child):
                return

            def visit_ClassDef(self, child):
                return

            def visit_Lambda(self, child):
                return

        visitor = LocalVisitor()

        if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)):
            arguments = (
                node.args.posonlyargs
                + node.args.args
                + node.args.kwonlyargs
            )

            if node.args.vararg:
                arguments.append(node.args.vararg)

            if node.args.kwarg:
                arguments.append(node.args.kwarg)

            for argument in arguments:
                assigned[argument.arg].append(argument.lineno)

        for statement in node.body:
            visitor.visit(statement)

        self.scopes.append({
            "name": scope_name,
            "assigned": assigned,
            "used": used,
            "imported": imported
        })

    def visit_Module(self, node):
        self.analyze_scope(node, "module")

        for child in node.body:
            if isinstance(child, (ast.FunctionDef, ast.AsyncFunctionDef)):
                self.visit(child)
            elif isinstance(child, ast.ClassDef):
                self.visit(child)

    def visit_FunctionDef(self, node):
        self.analyze_scope(node, node.name)

        for child in node.body:
            if isinstance(child, (ast.FunctionDef, ast.AsyncFunctionDef)):
                self.visit(child)
            elif isinstance(child, ast.ClassDef):
                self.visit(child)

    def visit_AsyncFunctionDef(self, node):
        self.visit_FunctionDef(node)

    def visit_ClassDef(self, node):
        self.analyze_scope(node, node.name)

        for child in node.body:
            if isinstance(child, (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef)):
                self.visit(child)


def detect_unused_variables(code: str) -> list:
    if not code.strip():
        return []

    try:
        tree = ast.parse(code)
    except SyntaxError:
        return []

    visitor = ScopeUsageVisitor()
    visitor.visit(tree)

    suggestions = []

    # Collect all names read anywhere in the module.
    all_used_names = set()

    for scope in visitor.scopes:
        all_used_names.update(scope["used"])

    for scope in visitor.scopes:
        assigned = scope["assigned"]
        used = scope["used"]
        imported = scope["imported"]

        for name, lines in assigned.items():
            if name not in used:
                for line in lines:
                    suggestions.append({
                        "type": "unused_variable",
                        "severity": "low",
                        "variable": name,
                        "line": line,
                        "scope": scope["name"],
                        "description": (
                            f"Variable '{name}' is assigned but never "
                            f"read within scope '{scope['name']}'."
                        )
                    })

        for name, lines in imported.items():
            if name not in all_used_names:
                for line in lines:
                    suggestions.append({
                        "type": "unused_import",
                        "severity": "low",
                        "variable": name,
                        "line": line,
                        "scope": scope["name"],
                        "description": (
                            f"Import '{name}' is not used anywhere "
                            "in the analyzed module."
                        )
                    })

    return suggestions
