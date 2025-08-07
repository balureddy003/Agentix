# File: utils/expression_evaluator.py

import ast

class SafeEvalVisitor(ast.NodeVisitor):
    ALLOWED_NODES = (
        ast.Expression, ast.BoolOp, ast.BinOp, ast.UnaryOp, ast.Compare,
        ast.Name, ast.Load, ast.Constant, ast.Attribute, ast.Subscript
    )

    def visit(self, node):
        if not isinstance(node, self.ALLOWED_NODES):
            raise ValueError(f"Unsafe expression: {ast.dump(node)}")
        return super().visit(node)

def safe_eval(expression: str, context: dict) -> bool:
    tree = ast.parse(expression, mode='eval')
    SafeEvalVisitor().visit(tree)
    compiled = compile(tree, filename="<ast>", mode="eval")
    return eval(compiled, {"__builtins__": {}}, context)

# Example usage
# safe_eval("last_step_result['status'] == 'success'", {'last_step_result': {'status': 'success'}})