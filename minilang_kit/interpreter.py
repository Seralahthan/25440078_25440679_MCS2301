"""MiniLang interpreter supporting static and dynamic scoping."""

from dataclasses import dataclass

from .ast_nodes import (
    Node, Num, Bool, Var, BinOp, Not,
    Let, If, FunDef, Call, Neg, Max
)
from .errors import RuntimeErrorML


@dataclass
class FunctionValue:
    """A function with its parameter, body and defining environment."""
    param: str
    body: Node
    defining_env: dict


def integer_division(a: int, b: int) -> int:
    """Integer division rounded toward zero."""
    if b == 0:
        raise RuntimeErrorML("division by zero")

    quotient = abs(a) // abs(b)

    return -quotient if (a < 0) != (b < 0) else quotient


def evaluate(node: Node, env: dict, scope: str) -> int | bool:

    if scope not in ("static", "dynamic"):
        raise RuntimeErrorML(f"unknown scope {scope}")

    # Integer literal
    if isinstance(node, Num):
        return node.value

    # Boolean literal
    if isinstance(node, Bool):
        return node.value

    # Variable lookup
    if isinstance(node, Var):
        if node.name not in env:
            raise RuntimeErrorML(
                f"undeclared variable {node.name}"
            )
        return env[node.name]

    # Binary operations
    if isinstance(node, BinOp):

        op = node.op
        left = evaluate(node.left, env, scope)

        # Short-circuit Boolean operations
        if op == "and":
            if not isinstance(left, bool):
                raise RuntimeErrorML("and requires bool operands")
            if not left:
                return False

        if op == "or":
            if not isinstance(left, bool):
                raise RuntimeErrorML("or requires bool operands")
            if left:
                return True

        right = evaluate(node.right, env, scope)

        if op in {"+", "-", "*", "/", "^", "%", "<", "<="}:
            if type(left) is not int or type(right) is not int:
                raise RuntimeErrorML(
                    f"operator {op} requires int operands"
                )

        if op == "+":
            return left + right

        if op == "-":
            return left - right

        if op == "*":
            return left * right

        if op == "/":
            return integer_division(left, right)

        if op == "%":
            if right == 0:
                raise RuntimeErrorML("modulo by zero")
            return left - integer_division(left, right) * right

        if op == "^":
            if right < 0:
                raise RuntimeErrorML("negative exponent")
            return left ** right

        if op == "<":
            return left < right

        if op == "<=":
            return left <= right

        if op in {"==", "!="}:
            if type(left) is not type(right):
                raise RuntimeErrorML(
                    f"operator {op} requires matching types"
                )
            if type(left) not in (int, bool):
                raise RuntimeErrorML(
                    f"operator {op} requires int or bool operands"
                )
            return left == right if op == "==" else left != right

        if op in {"and", "or", "xor"}:
            if type(left) is not bool or type(right) is not bool:
                raise RuntimeErrorML(
                    f"operator {op} requires bool operands"
                )

            if op == "and":
                return left and right

            if op == "or":
                return left or right

            return left != right

        raise RuntimeErrorML(f"unknown operator {op}")

    # Boolean negation
    if isinstance(node, Not):
        value = evaluate(node.expr, env, scope)

        if type(value) is not bool:
            raise RuntimeErrorML("not requires bool operand")

        return not value

    # Let binding
    if isinstance(node, Let):
        value = evaluate(node.value, env, scope)
        new_env = {**env, node.name: value}
        return evaluate(node.body, new_env, scope)

    # Conditional expression
    if isinstance(node, If):
        condition = evaluate(node.cond, env, scope)

        if type(condition) is not bool:
            raise RuntimeErrorML("if condition must be bool")

        if condition:
            return evaluate(node.then_branch, env, scope)

        return evaluate(node.else_branch, env, scope)

    # Function definition
    if isinstance(node, FunDef):

        function = FunctionValue(
            param=node.param,
            body=node.body,
            defining_env=env.copy()
        )

        new_env = {**env, node.name: function}

        return evaluate(node.rest, new_env, scope)

    # Function application
    if isinstance(node, Call):

        if node.name not in env:
            raise RuntimeErrorML(
                f"undeclared function {node.name}"
            )

        function = env[node.name]

        if not isinstance(function, FunctionValue):
            raise RuntimeErrorML(
                f"{node.name} is not a function"
            )

        argument = evaluate(node.arg, env, scope)

        if type(argument) is not int:
            raise RuntimeErrorML(
                f"function {node.name} expects int"
            )

        if scope == "static":
            call_env = function.defining_env.copy()
        else:
            call_env = env.copy()

        call_env[function.param] = argument

        return evaluate(function.body, call_env, scope)

    # Variant: unary negative
    if isinstance(node, Neg):
        value = evaluate(node.expr, env, scope)

        if type(value) is not int:
            raise RuntimeErrorML("neg requires int operand")

        return -value

    # Variant: maximum
    if isinstance(node, Max):
        left = evaluate(node.left, env, scope)
        right = evaluate(node.right, env, scope)

        if type(left) is not int or type(right) is not int:
            raise RuntimeErrorML("max requires int operands")

        return max(left, right)

    raise RuntimeErrorML(
        f"unsupported AST node {type(node).__name__}"
    )


def format_value(value: int | bool) -> str:
    """Format MiniLang output."""
    if isinstance(value, bool):
        return "true" if value else "false"

    return str(value)
