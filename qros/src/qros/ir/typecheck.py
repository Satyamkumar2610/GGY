"""Type checker: every candidate is checked against the account's catalog and the signature table
BEFORE it may consume simulation quota. Errors here are free; errors at the platform cost quota
and time."""

from __future__ import annotations

from dataclasses import dataclass, field

from qros.catalog.model import Catalog
from qros.ir.ast import Call, Name, Node, Num
from qros.ir.signatures import SignatureTable

BOOL_LITERALS = {"true", "false"}
MAX_WINDOW = 2520  # 10 years of trading days; lint applies the much tighter grid


@dataclass
class TypeReport:
    type: str | None
    errors: list[str] = field(default_factory=list)
    fields_used: set[str] = field(default_factory=set)
    groups_used: set[str] = field(default_factory=set)
    ops_used: list[str] = field(default_factory=list)
    windows: list[int] = field(default_factory=list)

    @property
    def ok(self) -> bool:
        return not self.errors and self.type == "matrix"


def _literal_kind(node: Node) -> str | None:
    if isinstance(node, Num):
        return "scalar"
    if isinstance(node, Name) and node.name in BOOL_LITERALS:
        return "scalar"
    return None


def typecheck(node: Node, catalog: Catalog, sigs: SignatureTable) -> TypeReport:
    rep = TypeReport(type=None)
    rep.type = _infer(node, catalog, sigs, rep)
    if rep.type is not None and rep.type != "matrix" and not rep.errors:
        rep.errors.append(f"top-level expression must be a matrix, got {rep.type}")
    return rep


def _infer(node: Node, cat: Catalog, sigs: SignatureTable, rep: TypeReport) -> str | None:
    if isinstance(node, Num):
        return "scalar"
    if isinstance(node, Name):
        if node.name in BOOL_LITERALS:
            return "scalar"
        f = cat.field(node.name)
        if f is None:
            rep.errors.append(f"unknown data field '{node.name}' (not in catalog {cat.snapshot_id})")
            return None
        if f.type == "GROUP":
            rep.groups_used.add(node.name)
            return "group"
        rep.fields_used.add(node.name)
        return "vector" if f.type == "VECTOR" else "matrix"

    assert isinstance(node, Call)
    sig = sigs.get(node.op)
    if sig is None:
        rep.errors.append(f"operator '{node.op}' is not available (unsigned or not entitled)")
        for a in node.args:
            _infer(a, cat, sigs, rep)
        return None
    rep.ops_used.append(node.op)

    n_expected = len(sig.args)
    if (sig.variadic and len(node.args) < n_expected) or (not sig.variadic and len(node.args) != n_expected):
        rep.errors.append(
            f"{node.op} expects {'at least ' if sig.variadic else ''}{n_expected} positional args, got {len(node.args)}"
        )
    for i, arg in enumerate(node.args):
        kind = sig.args[min(i, n_expected - 1)] if n_expected else "matrix"
        if kind == "window":
            if not (isinstance(arg, Num) and arg.is_int() and 1 <= arg.value <= MAX_WINDOW):
                rep.errors.append(f"{node.op} arg {i + 1} must be an integer lookback literal in [1, {MAX_WINDOW}]")
            else:
                rep.windows.append(int(arg.value))
            continue
        if kind == "scalar":
            if _literal_kind(arg) is None:
                rep.errors.append(f"{node.op} arg {i + 1} must be a numeric literal")
            continue
        actual = _infer(arg, cat, sigs, rep)
        if actual is None:
            continue
        if kind == "matrix" and actual not in ("matrix", "scalar"):
            if actual == "vector":
                rep.errors.append(f"vector field used in {node.op}: reduce it with a vec_* operator first")
            else:
                rep.errors.append(f"{node.op} arg {i + 1} expects matrix, got {actual}")
        elif kind == "vector" and actual != "vector":
            rep.errors.append(f"{node.op} arg {i + 1} expects a vector field, got {actual}")
        elif kind == "group" and actual != "group":
            rep.errors.append(f"{node.op} arg {i + 1} expects a group (e.g. industry), got {actual}")

    for k, v in node.kwargs:
        if k not in sig.kwargs:
            rep.errors.append(f"{node.op} has no keyword argument '{k}'")
        elif _literal_kind(v) is None:
            rep.errors.append(f"{node.op}({k}=...) must be a literal")
    return sig.returns
