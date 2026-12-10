"""Render a tree back to Fast Expression text. Infix nodes are fully parenthesised, which is
always valid and makes the canonical string unambiguous."""

from __future__ import annotations

from qros.ir.ast import INFIX_SYMBOL, TERNARY, UNARY_MINUS, Call, Name, Node, Num


def fmt_num(v: float) -> str:
    if float(v).is_integer():
        return str(int(v))
    return repr(float(v))


def to_str(node: Node, top: bool = True) -> str:
    if isinstance(node, Num):
        s = fmt_num(node.value)
        return s if (top or node.value >= 0) else f"({s})"
    if isinstance(node, Name):
        return node.name
    assert isinstance(node, Call)
    if node.op in INFIX_SYMBOL and len(node.args) >= 2 and not node.kwargs:
        sym = f" {INFIX_SYMBOL[node.op]} "
        inner = sym.join(to_str(a, top=False) for a in node.args)
        return inner if top else f"({inner})"
    if node.op == UNARY_MINUS and len(node.args) == 1 and not node.kwargs:
        s = f"-{to_str(node.args[0], top=False)}"
        return s if top else f"({s})"
    if node.op == TERNARY and len(node.args) == 3 and not node.kwargs:
        c, a, b = (to_str(x, top=False) for x in node.args)
        s = f"{c} ? {a} : {b}"
        return s if top else f"({s})"
    parts = [to_str(a) for a in node.args] + [f"{k}={to_str(v)}" for k, v in node.kwargs]
    return f"{node.op}({', '.join(parts)})"
