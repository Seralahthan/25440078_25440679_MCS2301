"""MiniLang type checker (Task 3).

env is the inherited attribute.
The returned type is the synthesised attribute.
"""

from .ast_nodes import (
    Node, Num, Bool, Var, BinOp, Not,
    Let, If, FunDef, Call, Neg, Max
)
from .errors import TypeCheckError

INT, BOOL, FUN = "int", "bool", "int -> int"


def type_of(node: Node, env: dict[str, str]) -> str:

    # Integer literal
    if isinstance(node, Num):
        return INT

    # Boolean literal
    if isinstance(node, Bool):
        return BOOL

    # Variable
    if isinstance(node, Var):
        if node.name not in env:
            raise TypeCheckError(
                f"undeclared variable {node.name}"
            )
        return env[node.name]

    # Binary operations
    if isinstance(node, BinOp):

        left_type = type_of(node.left, env)
        right_type = type_of(node.right, env)
        op = node.op

        arithmetic = {"+", "-", "*", "/", "^", "%"}

        if op in arithmetic:
            if left_type != INT or right_type != INT:
                raise TypeCheckError(
                    f"operator {op} requires int operands"
                )
            return INT

        if op in {"<", "<="}:
            if left_type != INT or right_type != INT:
                raise TypeCheckError(
                    f"operator {op} requires int operands"
                )
            return BOOL

        if op in {"==", "!="}:
            if left_type != right_type:
                raise TypeCheckError(
                    f"operator {op} requires matching operand types"
                )

            if left_type not in {INT, BOOL}:
                raise TypeCheckError(
                    f"operator {op} only supports int or bool"
                )

            return BOOL

        if op in {"and", "or", "xor"}:
            if left_type != BOOL or right_type != BOOL:
                raise TypeCheckError(
                    f"operator {op} requires bool operands"
                )
            return BOOL

        raise TypeCheckError(
            f"unknown operator {op}"
        )

    # Boolean NOT
    if isinstance(node, Not):

        expr_type = type_of(node.expr, env)

        if expr_type != BOOL:
            raise TypeCheckError(
                "not requires bool operand"
            )

        return BOOL

    # Let binding
    if isinstance(node, Let):

        value_type = type_of(node.value, env)

        new_env = {**env, node.name: value_type}

        return type_of(node.body, new_env)

    # If expression
    if isinstance(node, If):

        condition_type = type_of(node.cond, env)

        if condition_type != BOOL:
            raise TypeCheckError(
                "if condition must be bool"
            )

        then_type = type_of(node.then_branch, env)
        else_type = type_of(node.else_branch, env)

        if then_type != else_type:
            raise TypeCheckError(
                f"if branches have types {then_type} and {else_type}"
            )

        return then_type

    # Function definition
    if isinstance(node, FunDef):

        # Function parameter must be int.
        body_env = {**env, node.param: INT}

        # Function is not available in its own body.
        body_type = type_of(node.body, body_env)

        if body_type != INT:
            raise TypeCheckError(
                f"function {node.name} body must return int"
            )

        # Function becomes available in the rest expression.
        rest_env = {**env, node.name: FUN}

        return type_of(node.rest, rest_env)

    # Function call
    if isinstance(node, Call):

        if node.name not in env:
            raise TypeCheckError(
                f"undeclared variable {node.name}"
            )

        if env[node.name] != FUN:
            raise TypeCheckError(
                f"{node.name} is not a function"
            )

        argument_type = type_of(node.arg, env)

        if argument_type != INT:
            raise TypeCheckError(
                f"function {node.name} expects int but got {argument_type}"
            )

        return INT

    # Variant: unary negative
    if isinstance(node, Neg):

        expr_type = type_of(node.expr, env)

        if expr_type != INT:
            raise TypeCheckError(
                "neg requires int operand"
            )

        return INT

    # Variant: maximum
    if isinstance(node, Max):

        left_type = type_of(node.left, env)
        right_type = type_of(node.right, env)

        if left_type != INT or right_type != INT:
            raise TypeCheckError(
                "max requires int operands"
            )

        return INT

    raise TypeCheckError(
        f"unsupported AST node {type(node).__name__}"
    )


def check(node: Node) -> str:
    return type_of(node, {})
