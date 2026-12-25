
import ast


class InefficientPatternVisitor(ast.NodeVisitor):
    def __init__(self):
        self.suggestions = []
        self.loop_depth = 0
        self.string_variables = set()

    def visit_Assign(self, node):
        if isinstance(node.value, ast.Constant) and isinstance(
            node.value.value, str
        ):
            for target in node.targets:
                if isinstance(target, ast.Name):
                    self.string_variables.add(target.id)

        self.generic_visit(node)

    def visit_AnnAssign(self, node):
        if (
            isinstance(node.value, ast.Constant)
            and isinstance(node.value.value, str)
            and isinstance(node.target, ast.Name)
        ):
            self.string_variables.add(node.target.id)

        self.generic_visit(node)

    def visit_For(self, node):
        # Visit the iterable expression, including list(names).
        self.visit(node.iter)
        self.visit(node.target)

        self.loop_depth += 1

        for statement in node.body:
            self.visit(statement)

        for statement in node.orelse:
            self.visit(statement)

        self.loop_depth -= 1

    def visit_While(self, node):
        self.visit(node.test)

        self.loop_depth += 1

        for statement in node.body:
            self.visit(statement)

        for statement in node.orelse:
            self.visit(statement)

        self.loop_depth -= 1

    def visit_Call(self, node):
        if (
            isinstance(node.func, ast.Name)
            and node.func.id == "list"
            and len(node.args) == 1
            and not node.keywords
        ):
            argument = node.args[0]

            if isinstance(argument, ast.List):
                self.suggestions.append({
                    "type": "redundant_list_conversion",
                    "severity": "low",
                    "line": node.lineno,
                    "description": (
                        "list() is wrapping a list literal. "
                        "Consider using the list literal directly."
                    )
                })

            elif isinstance(argument, ast.Name):
                self.suggestions.append({
                    "type": "redundant_list_conversion",
                    "severity": "low",
                    "line": node.lineno,
                    "description": (
                        f"list() converts '{argument.id}' into a new list. "
                        "If a separate list copy is not required, "
                        "consider iterating over the original iterable."
                    )
                })

        if (
            self.loop_depth > 0
            and isinstance(node.func, ast.Name)
            and node.func.id == "len"
        ):
            self.suggestions.append({
                "type": "repeated_length_check",
                "severity": "info",
                "line": node.lineno,
                "description": (
                    "A len() call occurs inside a loop. "
                    "Review whether its result can be reused. "
                    "Do not move it outside if the collection "
                    "may change during the loop."
                )
            })

        self.generic_visit(node)

    def visit_AugAssign(self, node):
        if (
            self.loop_depth > 0
            and isinstance(node.op, ast.Add)
            and isinstance(node.target, ast.Name)
            and node.target.id in self.string_variables
        ):
            self.suggestions.append({
                "type": "repeated_concatenation",
                "severity": "info",
                "line": node.lineno,
                "description": (
                    "Repeated string concatenation occurs inside a loop. "
                    "Consider collecting string parts and joining them once."
                )
            })

        self.generic_visit(node)


def detect_inefficient_patterns(code: str) -> list:
    if not code.strip():
        return []

    try:
        tree = ast.parse(code)
    except SyntaxError:
        return []

    visitor = InefficientPatternVisitor()
    visitor.visit(tree)

    return visitor.suggestions
