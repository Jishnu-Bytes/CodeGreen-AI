
import ast


class VariableNormalizer(ast.NodeTransformer):
    def __init__(self, variable_names):
        self.variable_names = variable_names

    def visit_Name(self, node):
        if node.id in self.variable_names:
            node.id = self.variable_names[node.id]

        return node

    def visit_arg(self, node):
        if node.arg in self.variable_names:
            node.arg = self.variable_names[node.arg]

        return node


def normalize_function(function):
    variable_names = {}

    # Normalize function parameters by their position.
    for index, argument in enumerate(function.args.args):
        variable_names[argument.arg] = f"var_{index}"

    # Identify variables assigned inside the function.
    for node in ast.walk(function):
        if isinstance(node, ast.Name) and isinstance(node.ctx, ast.Store):
            if node.id not in variable_names:
                variable_names[node.id] = f"local_{len(variable_names)}"

    # Normalize the function body.
    body = ast.Module(
        body=function.body,
        type_ignores=[]
    )

    normalizer = VariableNormalizer(variable_names)
    normalized_body = normalizer.visit(body)

    ast.fix_missing_locations(normalized_body)

    return ast.dump(
        normalized_body,
        include_attributes=False
    )
