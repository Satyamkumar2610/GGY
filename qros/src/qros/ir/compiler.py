"""Facade: text -> parse -> type check -> canonicalize -> fingerprint -> lint.

Every generator (human template, LLM sketch, GP mutation, repair) produces TEXT or a tree and
goes through `compile_expression`. This single choke point is what lets heterogeneous generators
cooperate: they share dedup, family grouping, trial accounting and the lint rules.
"""

from __future__ import annotations

from dataclasses import dataclass, field

from qros.catalog.model import Catalog
from qros.core.errors import LintError, ParseError, TypeCheckError
from qros.ir.ast import Node
from qros.ir.canon import canonicalize
from qros.ir.fingerprint import Fingerprint, complexity, fingerprint
from qros.ir.lint import LintConfig, lint
from qros.ir.parser import parse
from qros.ir.printer import to_str
from qros.ir.signatures import SignatureTable, load_signatures
from qros.ir.typecheck import typecheck


@dataclass
class Compiled:
    source: str
    tree: Node
    canonical: str
    fp: Fingerprint
    fields: set[str]
    groups: set[str]
    ops: list[str]
    windows: list[int]
    complexity: dict[str, int]
    categories: list[str]
    warnings: list[str] = field(default_factory=list)


def compile_expression(
    text: str,
    catalog: Catalog,
    sigs: SignatureTable | None = None,
    lint_cfg: LintConfig | None = None,
) -> Compiled:
    """Raises ParseError / TypeCheckError / LintError. Never touches the network."""
    sigs = (sigs or load_signatures()).restricted_to(catalog.operators or None)
    tree = parse(text)
    canon = canonicalize(tree, sigs)
    types = typecheck(canon, catalog, sigs)
    if not types.ok:
        raise TypeCheckError(types.errors or ["expression does not produce a matrix"])
    comp = complexity(canon, types.fields_used)
    lrep = lint(canon, types, lint_cfg or LintConfig(), comp)
    if not lrep.ok:
        raise LintError(lrep.errors)
    cats = sorted({catalog.fields[f].category for f in types.fields_used})
    return Compiled(
        source=text,
        tree=canon,
        canonical=to_str(canon),
        fp=fingerprint(canon, sigs, catalog),
        fields=types.fields_used,
        groups=types.groups_used,
        ops=types.ops_used,
        windows=types.windows,
        complexity=comp,
        categories=cats,
        warnings=lrep.warnings,
    )


__all__ = ["Compiled", "compile_expression", "ParseError", "TypeCheckError", "LintError"]
