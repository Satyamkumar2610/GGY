"""BRAIN-like simulation over the synthetic market: settings, PnL, IS metrics and checks.

Metric definitions follow the documented BRAIN formulas [A] (research notes brain_platform.md):
  booksize = $20M; Sharpe = sqrt(252) * mean(daily pnl) / std(daily pnl)
  Returns  = annualised PnL / (booksize / 2)
  Turnover = mean daily traded dollars / booksize
  Fitness  = Sharpe * sqrt(|Returns| / max(Turnover, 0.125))
Check thresholds are configurable (user-level D1 defaults [A]; consultants differ, see
configs/engine.yaml). The live engine must use the limits returned by /alphas/{id}/check.
"""

from __future__ import annotations

import warnings
from dataclasses import dataclass, field

import numpy as np

from qros.ir.ast import Node
from qros.sim.evaluator import Evaluator, group_neutralize, ts_decay_linear
from qros.sim.market import Market

BOOKSIZE = 20_000_000.0


@dataclass
class CheckLimits:
    sharpe_min: float = 1.25
    fitness_min: float = 1.0
    turnover_min: float = 0.01
    turnover_max: float = 0.70
    max_weight: float = 0.10
    sub_universe_factor: float = 0.75
    self_corr_max: float = 0.7
    self_corr_sharpe_uplift: float = 1.10


SUPPORTED_NEUTRALIZATIONS = {"NONE", "MARKET", "SECTOR", "INDUSTRY", "SUBINDUSTRY"}


def metrics(pnl: np.ndarray, w: np.ndarray, book: float = BOOKSIZE) -> dict[str, float]:
    pnl = np.nan_to_num(pnl)
    sd = pnl.std(ddof=1)
    sharpe = float(np.sqrt(252) * pnl.mean() / sd) if sd > 0 else 0.0
    ann_ret = float(pnl.mean() * 252 / (book / 2))
    traded = np.abs(np.diff(w, axis=0)).sum(axis=1)
    turnover = float(traded.mean() / book) if len(traded) else 0.0
    fitness = float(sharpe * np.sqrt(abs(ann_ret) / max(turnover, 0.125)))
    cum = np.cumsum(pnl)
    dd = float((np.maximum.accumulate(cum) - cum).max() / (book / 2)) if len(cum) else 0.0
    margin_bps = float(pnl.sum() / traded.sum() * 1e4) if traded.sum() > 0 else 0.0
    return {
        "sharpe": round(sharpe, 4), "returns": round(ann_ret, 5), "turnover": round(turnover, 5),
        "fitness": round(fitness, 4), "drawdown": round(dd, 5), "margin_bps": round(margin_bps, 3),
        "long_count": float(np.mean((w > 0).sum(axis=1))), "short_count": float(np.mean((w < 0).sum(axis=1))),
    }


@dataclass
class SimOutcome:
    ok: bool
    error: str | None = None
    train: dict[str, float] = field(default_factory=dict)
    test: dict[str, float] = field(default_factory=dict)
    checks: list[dict] = field(default_factory=list)
    daily_pnl_is: np.ndarray | None = None
    daily_pnl_test: np.ndarray | None = None
    max_weight: float = 0.0


def simulate(tree: Node, settings: dict, market: Market, limits: CheckLimits | None = None) -> SimOutcome:
    limits = limits or CheckLimits()
    delay = int(settings.get("delay", 1))
    neut = str(settings.get("neutralization", "INDUSTRY")).upper()
    decay = int(settings.get("decay", 0))
    trunc = float(settings.get("truncation", 0.08))
    if neut not in SUPPORTED_NEUTRALIZATIONS:
        return SimOutcome(ok=False, error=f"neutralization {neut} not supported by FakeBrain")
    if delay not in (0, 1):
        return SimOutcome(ok=False, error="delay must be 0 or 1")

    data = {k: _delayed(v, max(delay, 1)) for k, v in market.fields.items()}  # fake: delay 0 treated as 1 (no intraday data)
    with warnings.catch_warnings(), np.errstate(all="ignore"):
        warnings.simplefilter("ignore", RuntimeWarning)
        try:
            raw = Evaluator(data, market.groups)._mat(tree)
        except Exception as e:  # noqa: BLE001 - surfaced as a simulation error
            return SimOutcome(ok=False, error=f"evaluation error: {e}")
        a = raw.copy()
        if decay > 0:
            a = ts_decay_linear(a, decay)
        if neut == "MARKET":
            a = a - np.nanmean(a, axis=1, keepdims=True)
        elif neut != "NONE":
            a = group_neutralize(a, market.groups[neut.lower()])
        w = _to_weights(a, trunc)

    r = np.nan_to_num(market.returns)
    pnl = (w * r).sum(axis=1)
    is_s, te_s = market.is_slice, market.test_slice
    w_is = w[is_s]
    if np.abs(w_is).sum() == 0:
        return SimOutcome(ok=False, error="alpha produced no positions (all NaN or zero)")
    train = metrics(pnl[is_s], w_is)
    test = metrics(pnl[te_s], w[te_s])

    # sub-universe: keep only sub-universe names, renormalise to the same book
    w_sub = np.where(market.sub_universe[None, :], w, 0.0)
    gross = np.abs(w_sub).sum(axis=1, keepdims=True)
    w_sub = np.where(gross > 0, w_sub / np.where(gross > 0, gross, 1) * BOOKSIZE, 0.0)
    sub_sharpe = metrics((w_sub * r).sum(axis=1)[is_s], w_sub[is_s])["sharpe"]
    frac = market.sub_universe.mean()
    sub_limit = limits.sub_universe_factor * np.sqrt(frac) * train["sharpe"]
    max_w = float((np.abs(w_is) / BOOKSIZE).max())

    def chk(name: str, ok: bool, limit: float, value: float) -> dict:
        return {"name": name, "result": "PASS" if ok else "FAIL", "limit": round(float(limit), 4), "value": round(float(value), 4)}

    checks = [
        chk("LOW_SHARPE", train["sharpe"] >= limits.sharpe_min, limits.sharpe_min, train["sharpe"]),
        chk("LOW_FITNESS", train["fitness"] >= limits.fitness_min, limits.fitness_min, train["fitness"]),
        chk("LOW_TURNOVER", train["turnover"] >= limits.turnover_min, limits.turnover_min, train["turnover"]),
        chk("HIGH_TURNOVER", train["turnover"] <= limits.turnover_max, limits.turnover_max, train["turnover"]),
        chk("CONCENTRATED_WEIGHT", max_w < limits.max_weight, limits.max_weight, max_w),
        chk("LOW_SUB_UNIVERSE_SHARPE", sub_sharpe >= sub_limit, sub_limit, sub_sharpe),
    ]
    return SimOutcome(ok=True, train=train, test=test, checks=checks,
                      daily_pnl_is=pnl[is_s], daily_pnl_test=pnl[te_s], max_weight=max_w)


def _delayed(x: np.ndarray, d: int) -> np.ndarray:
    out = np.full_like(x, np.nan, dtype=float)
    out[d:] = x[:-d]
    return out


def _to_weights(a: np.ndarray, trunc: float) -> np.ndarray:
    a = np.where(np.isfinite(a), a, 0.0)
    gross = np.abs(a).sum(axis=1, keepdims=True)
    w = np.where(gross > 0, a / np.where(gross > 0, gross, 1) * BOOKSIZE, 0.0)
    if 0 < trunc < 1:
        cap = trunc * BOOKSIZE
        w = np.clip(w, -cap, cap)
        gross = np.abs(w).sum(axis=1, keepdims=True)
        w = np.where(gross > 0, w / np.where(gross > 0, gross, 1) * BOOKSIZE, 0.0)
    return w
