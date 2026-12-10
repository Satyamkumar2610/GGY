"""Canonicalization: semantically equal expressions map to ONE string, so the ledger never pays
twice for the same alpha and the multiple-testing counter is not inflated by cosmetic variants.

Rules are deliberately conservative: each must be an exact identity on BRAIN semantics.
Property tested: canon(canon(e)) == canon(e) and parse(print(canon(e))) == canon(e).
Candidate future rules (verify on-platform before adding): e-graph equality saturation (egglog),
rank(log(x)) -> rank(x) only where x > 0 everywhere (NOT exact with NaN handling).
"""

from __future__ import annotations

from qros.ir.ast import Call, Name, Node, Num
from qros.ir.printer import to_str
from qros.ir.signatures import SignatureTable

_FOLDABLE = {"add", "subtract", "multiply", "divide", "reverse"}
_FLIP = {"greater": "less", "greater_equal": "less_equal"}


def canonicalize(node: Node, sigs: SignatureTable) -> Node:
    prev = None
    cur = node
    for _ in range(10):  # fixpoint
        if cur == prev:
            break
        prev, cur = cur, _canon(cur, sigs)
    return cur


def _canon(node: Node, sigs: SignatureTable) -> Node:
    if not isinstance(node, Call):
        return node
    args = tuple(_canon(a, sigs) for a in node.args)
    kwargs = tuple(sorted((k, _canon(v, sigs)) for k, v in node.kwargs))
    op = node.op
    sig = sigs.get(op)

    # constant folding
    if op in _FOLDABLE and not kwargs and all(isinstance(a, Num) for a in args):
        vals = [a.value for a in args]  # type: ignore[union-attr]
        try:
            if op == "add":
                return Num(sum(vals))
            if op == "subtract":
                return Num(vals[0] - vals[1])
            if op == "multiply":
                out = 1.0
                for v in vals:
                    out *= v
                return Num(out)
            if op == "divide" and vals[1] != 0:
                return Num(vals[0] / vals[1])
            if op == "reverse":
                return Num(-vals[0])
        except (IndexError, ZeroDivisionError):
            pass

    # a > b  ->  b < a
    if op in _FLIP and len(args) == 2 and not kwargs:
        op, args = _FLIP[op], (args[1], args[0])
        sig = sigs.get(op)

    # double negation
    if op == "reverse" and len(args) == 1 and isinstance(args[0], Call) and args[0].op == "reverse":
        return args[0].args[0]

    # identity elements
    if op == "add" and not kwargs:
        args = tuple(a for a in args if not (isinstance(a, Num) and a.value == 0)) or (Num(0),)
        if len(args) == 1:
            return args[0]
    if op == "multiply" and not kwargs:
        args = tuple(a for a in args if not (isinstance(a, Num) and a.value == 1)) or (Num(1),)
        if len(args) == 1:
            return args[0]

    if sig is not None and not kwargs:
        # flatten nested variadic commutative ops: add(add(a, b), c) -> add(a, b, c)
        if sig.variadic and sig.commutative:
            flat: list[Node] = []
            for a in args:
                if isinstance(a, Call) and a.op == op and not a.kwargs:
                    flat.extend(a.args)
                else:
                    flat.append(a)
            args = tuple(flat)
        if sig.commutative:
            args = tuple(sorted(args, key=to_str))
        # idempotent: rank(rank(x)) -> rank(x)
        if sig.idempotent and len(args) == 1 and isinstance(args[0], Call) and args[0].op == op and not args[0].kwargs:
            return args[0]

    # rank(f(x)) -> rank(x) for cross-sectionally monotone f (zscore, scale)
    if op == "rank" and not kwargs and len(args) == 1 and isinstance(args[0], Call):
        inner_sig = sigs.get(args[0].op)
        if inner_sig is not None and inner_sig.rank_invariant and not args[0].kwargs and len(args[0].args) == 1:
            return Call("rank", (args[0].args[0],))

    return Call(op, args, kwargs)


def canonical_string(node: Node, sigs: SignatureTable) -> str:
    return to_str(canonicalize(node, sigs))


def names_in(node: Node) -> set[str]:
    out: set[str] = set()
    if isinstance(node, Name):
        out.add(node.name)
    elif isinstance(node, Call):
        for a in node.args:
            out |= names_in(a)
        for _, v in node.kwargs:
            out |= names_in(v)
    return out
