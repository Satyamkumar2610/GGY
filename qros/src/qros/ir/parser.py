"""Hand-written tokenizer + Pratt parser for BRAIN Fast Expressions (single expression).

Supported: numbers, identifiers, function calls with positional and keyword args (`rank(x, rate=2)`),
infix + - * / < > <= >= == != && ||, unary minus, ternary `c ? a : b`, parentheses.

Not yet supported (TODO, see CLAUDE.md): multi-statement expressions with `;` and local
assignments (`a = ts_mean(x, 5); rank(a)`), which BRAIN documents. Add them here and in the printer,
then extend the property tests.
"""

from __future__ import annotations

import re
from dataclasses import dataclass

from qros.core.errors import ParseError
from qros.ir.ast import INFIX, TERNARY, UNARY_MINUS, Call, Name, Node, Num

_TOKEN = re.compile(
    r"""
    (?P<ws>\s+)
  | (?P<num>(?:\d+\.\d*|\.\d+|\d+)(?:[eE][+-]?\d+)?)
  | (?P<id>[A-Za-z_][A-Za-z0-9_]*)
  | (?P<op>&&|\|\||<=|>=|==|!=|[-+*/<>?:(),=])
    """,
    re.VERBOSE,
)


@dataclass
class Tok:
    kind: str  # num | id | op | eof
    text: str
    pos: int


def tokenize(src: str) -> list[Tok]:
    toks: list[Tok] = []
    i = 0
    while i < len(src):
        m = _TOKEN.match(src, i)
        if not m:
            raise ParseError(f"unexpected character {src[i]!r} at {i}")
        kind = m.lastgroup
        if kind != "ws":
            toks.append(Tok(kind, m.group(), i))  # type: ignore[arg-type]
        i = m.end()
    toks.append(Tok("eof", "", len(src)))
    return toks


# binding powers
_BP = {
    "?": 1,
    "||": 2,
    "&&": 3,
    "==": 4, "!=": 4,
    "<": 5, ">": 5, "<=": 5, ">=": 5,
    "+": 6, "-": 6,
    "*": 7, "/": 7,
}
_PREFIX_BP = 8


class _Parser:
    def __init__(self, src: str):
        self.src = src
        self.toks = tokenize(src)
        self.i = 0

    def peek(self) -> Tok:
        return self.toks[self.i]

    def next(self) -> Tok:
        t = self.toks[self.i]
        self.i += 1
        return t

    def expect(self, text: str) -> Tok:
        t = self.next()
        if t.text != text:
            raise ParseError(f"expected {text!r} at {t.pos}, got {t.text or 'end of input'!r}")
        return t

    def parse(self) -> Node:
        if self.peek().kind == "eof":
            raise ParseError("empty expression")
        node = self.expr(0)
        if self.peek().kind != "eof":
            t = self.peek()
            hint = " (multi-statement ';' expressions are not supported yet)" if t.text == ";" else ""
            raise ParseError(f"unexpected token {t.text!r} at {t.pos}{hint}")
        return node

    def expr(self, min_bp: int) -> Node:
        t = self.next()
        if t.kind == "num":
            left: Node = Num(float(t.text))
        elif t.kind == "id":
            if self.peek().text == "(":
                left = self.call(t.text)
            else:
                left = Name(t.text)
        elif t.text == "(":
            left = self.expr(0)
            self.expect(")")
        elif t.text == "-":
            operand = self.expr(_PREFIX_BP)
            left = Num(-operand.value) if isinstance(operand, Num) else Call(UNARY_MINUS, (operand,))
        elif t.text == "+":
            left = self.expr(_PREFIX_BP)
        else:
            raise ParseError(f"unexpected token {t.text or 'end of input'!r} at {t.pos}")

        while True:
            op = self.peek()
            if op.kind != "op" or op.text not in _BP:
                break
            bp = _BP[op.text]
            if bp < min_bp:  # left-assoc binaries recurse with bp+1; '?' recurses with bp (right-assoc)
                break
            self.next()
            if op.text == "?":
                then = self.expr(0)
                self.expect(":")
                other = self.expr(bp)  # right-associative
                left = Call(TERNARY, (left, then, other))
            else:
                right = self.expr(bp + 1)
                left = Call(INFIX[op.text], (left, right))
        return left

    def call(self, name: str) -> Call:
        self.expect("(")
        args: list[Node] = []
        kwargs: list[tuple[str, Node]] = []
        if self.peek().text != ")":
            while True:
                t = self.peek()
                nxt = self.toks[min(self.i + 1, len(self.toks) - 1)]
                if t.kind == "id" and nxt.text == "=":
                    self.next()
                    self.next()
                    kwargs.append((t.text, self.expr(0)))
                else:
                    if kwargs:
                        raise ParseError(f"positional argument after keyword argument at {t.pos}")
                    args.append(self.expr(0))
                if self.peek().text == ",":
                    self.next()
                    continue
                break
        self.expect(")")
        return Call(name, tuple(args), tuple(kwargs))


def parse(src: str) -> Node:
    return _Parser(src).parse()
