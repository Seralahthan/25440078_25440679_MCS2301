"""Recursive-descent parser for MiniLang (Task 2).

One parse_... method per nonterminal of grammar.ebnf. The grammar's
left-recursive rules (OrExpr, XorExpr, AndExpr, AddExpr, MulExpr) are
rewritten as loops, which builds left-associative trees; PowExpr is
right-recursive, so '^' is right-associative; CmpExpr parses at most one
comparison operator, so comparisons are non-associative.
"""
from .ast_nodes import (BinOp, Bool, Call, FunDef, If, Let, Node, Not, Num,
                        Var)
from .errors import ParseError
from .lexer import Token, tokenize

CMP_OPS = ("<", "==", "<=", "!=")   # '<=' and '!=' are Construct B


class Parser:
    def __init__(self, tokens: list[Token]):
        self.tokens = tokens
        self.pos = 0

    # ---- helpers ----

    def peek(self) -> Token:
        return self.tokens[self.pos]

    def advance(self) -> Token:
        tok = self.tokens[self.pos]
        if tok.kind != "EOF":
            self.pos += 1
        return tok

    def check(self, kind: str, value: str | None = None) -> bool:
        tok = self.peek()
        return tok.kind == kind and (value is None or tok.value == value)

    def match(self, kind: str, value: str | None = None) -> bool:
        """Consume the next token if it matches; return whether it did."""
        if self.check(kind, value):
            self.advance()
            return True
        return False

    def expect(self, kind: str, value: str | None = None) -> Token:
        """Consume the next token, or raise a parse error at its position."""
        if self.check(kind, value):
            return self.advance()
        tok = self.peek()
        wanted = value if value is not None else kind.lower()
        raise ParseError(tok.line, tok.col, wanted)

    def error(self, wanted: str) -> ParseError:
        tok = self.peek()
        return ParseError(tok.line, tok.col, wanted)

    def expect_ident(self) -> str:
        if not self.check("IDENT"):
            raise self.error("identifier")
        return self.advance().value

    # ---- grammar ----

    # Program = Expr ;
    def parse_program(self) -> Node:
        node = self.parse_expr()
        if not self.check("EOF"):        # the whole input must be one expression
            raise self.error("end of input")
        return node

    # Expr = LetExpr | FunExpr | IfExpr | OrExpr ;
    def parse_expr(self) -> Node:
        if self.check("KEYWORD", "let"):
            return self.parse_let()
        if self.check("KEYWORD", "if"):
            return self.parse_if()
        return self.parse_or()

    # LetExpr = 'let' Ident '=' Expr 'in' Expr ;
    # FunExpr = 'let' 'fun' Ident '(' Ident ')' '=' Expr 'in' Expr ;
    # Both start with 'let'; the token after it decides which one this is.
    def parse_let(self) -> Node:
        self.expect("KEYWORD", "let")
        if self.match("KEYWORD", "fun"):
            name = self.expect_ident()
            self.expect("OP", "(")
            param = self.expect_ident()
            self.expect("OP", ")")
            self.expect("OP", "=")
            body = self.parse_expr()
            self.expect("KEYWORD", "in")
            return FunDef(name, param, body, self.parse_expr())
        name = self.expect_ident()
        self.expect("OP", "=")
        value = self.parse_expr()
        self.expect("KEYWORD", "in")
        return Let(name, value, self.parse_expr())

    # IfExpr = 'if' Expr 'then' Expr 'else' Expr ;
    def parse_if(self) -> Node:
        self.expect("KEYWORD", "if")
        cond = self.parse_expr()
        self.expect("KEYWORD", "then")
        then_branch = self.parse_expr()
        self.expect("KEYWORD", "else")
        return If(cond, then_branch, self.parse_expr())

    # OrExpr = OrExpr 'or' XorExpr | XorExpr ;
    #   rewritten:  OrExpr = XorExpr { 'or' XorExpr } ;
    def parse_or(self) -> Node:
        node = self.parse_xor()
        while self.match("KEYWORD", "or"):
            node = BinOp("or", node, self.parse_xor())
        return node

    # XorExpr = XorExpr 'xor' AndExpr | AndExpr ;          (Construct A)
    #   rewritten:  XorExpr = AndExpr { 'xor' AndExpr } ;
    def parse_xor(self) -> Node:
        node = self.parse_and()
        while self.match("KEYWORD", "xor"):
            node = BinOp("xor", node, self.parse_and())
        return node

    # AndExpr = AndExpr 'and' NotExpr | NotExpr ;
    #   rewritten:  AndExpr = NotExpr { 'and' NotExpr } ;
    def parse_and(self) -> Node:
        node = self.parse_not()
        while self.match("KEYWORD", "and"):
            node = BinOp("and", node, self.parse_not())
        return node

    # NotExpr = 'not' NotExpr | CmpExpr ;
    def parse_not(self) -> Node:
        if self.match("KEYWORD", "not"):
            return Not(self.parse_not())
        return self.parse_cmp()

    # CmpExpr = AddExpr CmpOp AddExpr | AddExpr ;          (non-associative)
    def parse_cmp(self) -> Node:
        node = self.parse_add()
        if self.peek().kind == "OP" and self.peek().value in CMP_OPS:
            op = self.advance().value
            node = BinOp(op, node, self.parse_add())
            if self.peek().kind == "OP" and self.peek().value in CMP_OPS:
                raise self.error("end of comparison; comparisons are "
                                 "non-associative")
        return node

    # AddExpr = AddExpr AddOp MulExpr | MulExpr ;
    #   rewritten:  AddExpr = MulExpr { AddOp MulExpr } ;
    def parse_add(self) -> Node:
        node = self.parse_mul()
        while self.check("OP", "+") or self.check("OP", "-"):
            op = self.advance().value
            node = BinOp(op, node, self.parse_mul())
        return node

    # MulExpr = MulExpr MulOp PowExpr | PowExpr ;
    #   rewritten:  MulExpr = PowExpr { MulOp PowExpr } ;
    def parse_mul(self) -> Node:
        node = self.parse_pow()
        while self.check("OP", "*") or self.check("OP", "/"):
            op = self.advance().value
            node = BinOp(op, node, self.parse_pow())
        return node

    # PowExpr = Primary '^' PowExpr | Primary ;            (right-associative)
    def parse_pow(self) -> Node:
        base = self.parse_primary()
        if self.match("OP", "^"):
            return BinOp("^", base, self.parse_pow())
        return base

    # Primary = Integer | 'true' | 'false' | Ident '(' Expr ')' | Ident
    #         | '(' Expr ')' ;
    def parse_primary(self) -> Node:
        tok = self.peek()
        if tok.kind == "INT":
            self.advance()
            return Num(int(tok.value))
        if self.match("KEYWORD", "true"):
            return Bool(True)
        if self.match("KEYWORD", "false"):
            return Bool(False)
        if tok.kind == "IDENT":
            self.advance()
            if self.match("OP", "("):           # function application f(e)
                arg = self.parse_expr()
                self.expect("OP", ")")
                return Call(tok.value, arg)
            return Var(tok.value)
        if self.match("OP", "("):
            node = self.parse_expr()
            self.expect("OP", ")")
            return node
        raise self.error("expression")


def parse(source: str) -> Node:
    parser = Parser(tokenize(source))
    try:
        return parser.parse_program()
    except RecursionError:       # each nested '(' adds ten calls
        raise parser.error("a less deeply nested expression") from None
