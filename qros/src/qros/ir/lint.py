"""Lint: research-hygiene rules that are cheaper to enforce at compile time than to discover in a
backtest. Errors block simulation; warnings are recorded on the candidate.

Rule sources:
- window grid {5, 20, 60, 120, 252}: WorldQuant guidance "restrict parameter search to simple &
  reasonable ones" [A] (research notes: brain_platform.md). Configurable in configs/engine.yaml.
- distinct fields/operators caps: Genius tie-break favours few fields/operators per alpha [A];
  also limits overfitting degrees of freedom.
- tiny-constant ban: blocks "noise injection to dodge correlation checks", forbidden by policy.
"""

from __future__ import annotations

from dataclasses import dataclass, field

from qros.ir.ast import Call, Node, Num, walk
from qros.ir.typecheck import TypeReport

NORMALIZERS = {"rank", "zscore", "scale", "normalize", "group_rank", "group_zscore", "group_neutralize",
               "group_scale", "quantile", "winsorize", "trade_when", "if_else", "reverse"}


@dataclass
class LintConfig:
    window_grid: tuple[int, ...] = (5, 20, 60, 120, 252)
    enforce_window_grid: bool = True
    max_depth: int = 8
    max_distinct_fields: int = 4
    max_ops: int = 10
    forbidden_ops: tuple[str, ...] = ()
    tiny_constant: float = 1e-4


@dataclass
class LintReport:
    errors: list[str] = field(default_factory=list)
    warnings: list[str] = field(default_factory=list)

    @property
    def ok(self) -> bool:
        return not self.errors


def lint(node: Node, types: TypeReport, cfg: LintConfig, comp: dict[str, int]) -> LintReport:
    rep = LintReport()
    if cfg.enforce_window_grid:
        bad = sorted({w for w in types.windows if w not in cfg.window_grid})
        if bad:
            rep.errors.append(f"lookback(s) {bad} outside the approved grid {list(cfg.window_grid)}")
    if comp["depth"] > cfg.max_depth:
        rep.errors.append(f"depth {comp['depth']} > {cfg.max_depth}")
    if comp["distinct_fields"] > cfg.max_distinct_fields:
        rep.errors.append(f"{comp['distinct_fields']} distinct fields > {cfg.max_distinct_fields}")
    if comp["n_ops"] > cfg.max_ops:
        rep.errors.append(f"{comp['n_ops']} operators > {cfg.max_ops}")
    for op in types.ops_used:
        if op in cfg.forbidden_ops:
            rep.errors.append(f"operator '{op}' is forbidden by the objective")
    for n in walk(node):
        if isinstance(n, Num) and n.value != 0 and abs(n.value) < cfg.tiny_constant:
            rep.errors.append(f"tiny constant {n.value} looks like noise injection (forbidden)")
    if isinstance(node, Call) and node.op not in NORMALIZERS and not node.op.startswith("group_"):
        rep.warnings.append(f"top-level '{node.op}' is not a cross-sectional normaliser; consider rank()/group_rank()")
    if not types.fields_used:
        rep.errors.append("expression uses no data field")
    return rep
