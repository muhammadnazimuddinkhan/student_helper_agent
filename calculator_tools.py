
import ast
import operator
from langchain.tools import tool


# Safe mathematical operators
operators = {
    ast.Add: operator.add,
    ast.Sub: operator.sub,
    ast.Mult: operator.mul,
    ast.Div: operator.truediv,
    ast.Pow: operator.pow,
    ast.Mod: operator.mod,
    ast.USub: operator.neg,
    ast.UAdd: operator.pos,
}


def safe_calculate(expression):
    """
    Safely calculate basic mathematical expressions.
    """

    def evaluate(node):
        if isinstance(node, ast.Constant):
            if isinstance(node.value, (int, float)) and not isinstance(
                node.value, bool
            ):
                return node.value
            raise ValueError("Only numbers are allowed.")

        if isinstance(node, ast.BinOp):
            operation = operators.get(type(node.op))

            if operation is None:
                raise ValueError("Unsupported mathematical operator.")

            left = evaluate(node.left)
            right = evaluate(node.right)

            if isinstance(node.op, ast.Pow) and abs(right) > 10:
                raise ValueError("Power value is too large.")

            return operation(left, right)

        if isinstance(node, ast.UnaryOp):
            operation = operators.get(type(node.op))

            if operation is None:
                raise ValueError("Unsupported mathematical operator.")

            return operation(evaluate(node.operand))

        raise ValueError("Invalid mathematical expression.")

    tree = ast.parse(expression, mode="eval")
    result = evaluate(tree.body)

    if abs(result) > 1_000_000_000_000:
        raise ValueError("Result is too large.")

    return result


@tool
def calculator(expression: str) -> str:
    """
    Calculate mathematical expressions.
    Supports addition (+), subtraction (-),
    multiplication (*), division (/), power (**)
    and remainder (%).
    """

    try:
        result = safe_calculate(expression)
        return f"Calculation: {expression} = {result}"

    except ZeroDivisionError:
        return "Error: Cannot divide by zero."

    except (ValueError, SyntaxError, TypeError, OverflowError):
        return "Error: Invalid or unsupported mathematical expression."
