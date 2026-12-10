"""Whitelisted repairs: deterministic tree / settings transforms, one per action name.

Each repair produces a CHILD candidate that goes through the same compiler, dedup and trial
accounting as any other candidate (a repair attempt IS a trial). Which action to try for a
diagnosis code is chosen by Thompson sampling over historical repair success (RepairPolicy),
so the engine learns which repairs work - per code, from its own ledger.

Not allowed (by design): adding noise / tiny constants to dodge correlation, shortening the IS
period, repairing statistical-layer failures.
"""

from __future__ import annotations

import random
from dataclasses import dataclass

from qros.ir.ast import Call, Name, Node, Num, UNARY_MINUS
from qros.memory.ledger import Ledger

NEUT_LADDER = ["NONE", "MARKET", "SECTOR", "INDUSTRY", "SUBINDUSTRY"]
NORMALIZERS = {"rank", "zscore", "group_rank", "group_zscore", "scale"}
SMOOTHERS = {"ts_mean", "ts_decay_linear", "ts_sum"}

ACTIONS_FOR = {
    "HIGH_TURNOVER": ["decay_up", "smooth_inner"],
    "OBJECTIVE_TURNOVER": ["decay_up", "smooth_inner"],
    "LOW_FITNESS": ["decay_up", "neutralize_finer", "group_rank_industry"],
    "LOW_TURNOVER": ["decay_down"],
    "CONCENTRATED_WEIGHT": ["truncation_tighter", "rank_wrap"],
    "LOW_SUB_UNIVERSE_SHARPE": ["neutralize_finer", "group_rank_industry"],
    "LOW_SHARPE": ["neutralize_finer", "group_rank_industry", "smooth_inner"],
    "WRONG_SIGN": ["sign_flip"],
}


@dataclass
class RepairOutput:
    action: str
    tree: Node
    settings: dict


def _wrap_inner(tree: Node, fn) -> Node:
    """Apply fn under the outer cross-sectional normaliser, if there is one."""
    if isinstance(tree, Call) and tree.op in NORMALIZERS and tree.args:
        return Call(tree.op, (fn(tree.args[0]),) + tree.args[1:], tree.kwargs)
    return fn(tree)


def apply_repair(action: str, tree: Node, settings: dict, decay_grid: list[int]) -> RepairOutput | None:
    s = dict(settings)
    if action == "decay_up":
        cur = int(s.get("decay", 0))
        nxt = [d for d in decay_grid if d > cur]
        if not nxt:
            return None
        s["decay"] = nxt[0]
        return RepairOutput(action, tree, s)
    if action == "decay_down":
        cur = int(s.get("decay", 0))
        lower = [d for d in decay_grid if d < cur]
        if not lower:
            return None
        s["decay"] = lower[-1]
        return RepairOutput(action, tree, s)
    if action == "smooth_inner":
        inner = tree.args[0] if isinstance(tree, Call) and tree.op in NORMALIZERS and tree.args else tree
        if isinstance(inner, Call) and inner.op in SMOOTHERS:
            return None  # never stack smoothers: it burns trials without new information
        return RepairOutput(action, _wrap_inner(tree, lambda x: Call("ts_mean", (x, Num(5)))), s)
    if action == "neutralize_finer":
        cur = str(s.get("neutralization", "MARKET")).upper()
        if cur not in NEUT_LADDER or cur == NEUT_LADDER[-1]:
            return None
        s["neutralization"] = NEUT_LADDER[NEUT_LADDER.index(cur) + 1]
        return RepairOutput(action, tree, s)
    if action == "group_rank_industry":
        if isinstance(tree, Call) and tree.op == "rank" and len(tree.args) == 1:
            return RepairOutput(action, Call("group_rank", (tree.args[0], Name("industry"))), s)
        return None
    if action == "truncation_tighter":
        if float(s.get("truncation", 0.08)) <= 0.05:
            return None
        s["truncation"] = 0.05
        return RepairOutput(action, tree, s)
    if action == "rank_wrap":
        if isinstance(tree, Call) and tree.op in NORMALIZERS:
            return None
        return RepairOutput(action, Call("rank", (tree,)), s)
    if action == "sign_flip":
        return RepairOutput(action, Call(UNARY_MINUS, (tree,)), s)
    raise ValueError(f"unknown repair action {action}")


class RepairPolicy:
    """Beta-Bernoulli Thompson sampling over (diagnosis code, action), persisted in the ledger."""

    def __init__(self, ledger: Ledger, rng: random.Random | None = None, prior: tuple[float, float] = (1.0, 1.0)):
        self.ledger = ledger
        self.rng = rng or random.Random(0)
        self.prior = prior

    def _post(self, code: str, action: str) -> tuple[float, float]:
        r = self.ledger.one("SELECT s, f FROM repair_posteriors WHERE code=? AND action=?", code, action)
        s, f = (r["s"], r["f"]) if r else (0.0, 0.0)
        return self.prior[0] + s, self.prior[1] + f

    def rank(self, code: str) -> list[str]:
        actions = ACTIONS_FOR.get(code, [])
        draws = {a: self.rng.betavariate(*self._post(code, a)) for a in actions}
        return sorted(actions, key=lambda a: -draws[a])

    def update(self, code: str, action: str, success: bool) -> None:
        self.ledger.db.execute(
            "INSERT INTO repair_posteriors VALUES (?,?,?,?) ON CONFLICT(code, action) DO UPDATE SET "
            "s = s + excluded.s, f = f + excluded.f", (code, action, 1.0 if success else 0.0, 0.0 if success else 1.0))
