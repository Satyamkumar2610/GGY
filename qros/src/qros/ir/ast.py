"""Immutable expression tree for Fast Expressions.

Infix syntax is desugared into named operator calls at parse time so every downstream stage
(type check, canonicalization, hashing, repair transforms, the offline evaluator) handles exactly
one node shape. The printer re-sugars them.
"""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import Iterator, Union


@dataclass(frozen=True)
class Num:
    value: float

    def is_int(self) -> bool:
        return float(self.value).is_integer()


@dataclass(frozen=True)
class Name:
    """A data field, a group field (industry, ...), or a bare literal like `true`."""

    name: str


@dataclass(frozen=True)
class Call:
    op: str
    args: tuple["Node", ...] = ()
    kwargs: tuple[tuple[str, "Node"], ...] = field(default=())

    def kw(self) -> dict[str, "Node"]:
        return dict(self.kwargs)


Node = Union[Num, Name, Call]

# infix symbol -> operator name. Comparisons / logic produce a 0/1 matrix.
INFIX = {
    "+": "add",
    "-": "subtract",
    "*": "multiply",
    "/": "divide",
    "<": "less",
    ">": "greater",
    "<=": "less_equal",
    ">=": "greater_equal",
    "==": "equal",
    "!=": "not_equal",
    "&&": "and",
    "||": "or",
}
INFIX_SYMBOL = {v: k for k, v in INFIX.items()}
UNARY_MINUS = "reverse"
TERNARY = "if_else"


def walk(node: Node) -> Iterator[Node]:
    yield node
    if isinstance(node, Call):
        for a in node.args:
            yield from walk(a)
        for _, v in node.kwargs:
            yield from walk(v)


def depth(node: Node) -> int:
    if isinstance(node, Call):
        kids = list(node.args) + [v for _, v in node.kwargs]
        return 1 + max((depth(k) for k in kids), default=0)
    return 1


def replace_children(node: Call, args: tuple[Node, ...], kwargs: tuple[tuple[str, Node], ...] | None = None) -> Call:
    return Call(node.op, args, node.kwargs if kwargs is None else kwargs)
