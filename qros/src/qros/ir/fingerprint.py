"""Hash family for dedup, family grouping and diversity accounting.

  h_expr  : exact canonical expression                      (same alpha)
  h_skel  : lookback windows replaced by W                  (same alpha up to parameters -> one family's plateau)
  h_shape : additionally data fields replaced by <category>  (same idea on different fields)
  h_abs   : additionally numeric constants replaced by C     (operator skeleton only)
  h_sim   : h_expr + simulation settings                     (idempotency key: never simulate twice)
"""

from __future__ import annotations

from dataclasses import dataclass

from qros.catalog.model import Catalog
from qros.core.hashing import content_hash, sha
from qros.ir.ast import Call, Name, Node, Num, depth, walk
from qros.ir.printer import to_str
from qros.ir.signatures import SignatureTable


def _mask(node: Node, sigs: SignatureTable, cat: Catalog, *, windows: bool, fields: bool, consts: bool) -> Node:
    if isinstance(node, Num):
        return Name("C") if consts else node
    if isinstance(node, Name):
        if fields:
            f = cat.field(node.name)
            if f is not None and f.type != "GROUP":
                return Name(f"<{f.category}>")
        return node
    sig = sigs.get(node.op)
    new_args = []
    for i, a in enumerate(node.args):
        kind = sig.args[min(i, len(sig.args) - 1)] if (sig and sig.args) else "matrix"
        if kind == "window" and windows:
            new_args.append(Name("W"))
        else:
            new_args.append(_mask(a, sigs, cat, windows=windows, fields=fields, consts=consts))
    return Call(node.op, tuple(new_args), node.kwargs)


@dataclass(frozen=True)
class Fingerprint:
    h_expr: str
    h_skel: str
    h_shape: str
    h_abs: str


def fingerprint(canon: Node, sigs: SignatureTable, cat: Catalog) -> Fingerprint:
    skel = _mask(canon, sigs, cat, windows=True, fields=False, consts=False)
    shape = _mask(canon, sigs, cat, windows=True, fields=True, consts=False)
    abs_ = _mask(canon, sigs, cat, windows=True, fields=True, consts=True)
    return Fingerprint(sha(to_str(canon)), sha(to_str(skel)), sha(to_str(shape)), sha(to_str(abs_)))


def sim_hash(h_expr: str, settings: object) -> str:
    return content_hash({"e": h_expr, "s": settings})


def complexity(canon: Node, fields_used: set[str]) -> dict[str, int]:
    calls = [n for n in walk(canon) if isinstance(n, Call)]
    return {
        "nodes": sum(1 for _ in walk(canon)),
        "depth": depth(canon),
        "n_ops": len(calls),
        "distinct_ops": len({c.op for c in calls}),
        "distinct_fields": len(fields_used),
    }
