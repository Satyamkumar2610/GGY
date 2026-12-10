"""Numpy evaluator for the typed IR over a synthetic panel (FakeBrain only).

Semantics are a best-effort approximation of BRAIN operator docs, good enough to exercise the
engine. Where BRAIN semantics are unclear the simplest reasonable choice is taken and noted.
It must NEVER be used to claim anything about live BRAIN performance.
"""

from __future__ import annotations

from typing import Callable

import numpy as np

from qros.ir.ast import Call, Name, Node, Num

Arr = np.ndarray


class EvalError(Exception):
    pass


# ---------------------------------------------------------------- helpers
def _shift(x: Arr, k: int) -> Arr:
    out = np.full_like(x, np.nan, dtype=float)
    if k < x.shape[0]:
        out[k:] = x[: x.shape[0] - k]
    return out


def _rolling_sum(x: Arr, w: int) -> tuple[Arr, Arr]:
    v = np.where(np.isnan(x), 0.0, x)
    c = (~np.isnan(x)).astype(float)
    cs = np.cumsum(v, axis=0)
    cc = np.cumsum(c, axis=0)
    s = cs.copy()
    n = cc.copy()
    s[w:] = cs[w:] - cs[:-w]
    n[w:] = cc[w:] - cc[:-w]
    return s, n


def _min_periods(w: int) -> int:
    return max(1, w // 2)


def ts_mean(x: Arr, w: int) -> Arr:
    s, n = _rolling_sum(x, w)
    return np.where(n >= _min_periods(w), s / np.maximum(n, 1), np.nan)


def ts_sum(x: Arr, w: int) -> Arr:
    s, n = _rolling_sum(x, w)
    return np.where(n >= _min_periods(w), s, np.nan)


def ts_std(x: Arr, w: int) -> Arr:
    s, n = _rolling_sum(x, w)
    s2, _ = _rolling_sum(x * x, w)
    m = s / np.maximum(n, 1)
    var = s2 / np.maximum(n, 1) - m * m
    return np.where(n >= max(2, _min_periods(w)), np.sqrt(np.maximum(var, 0)), np.nan)


def ts_cov(x: Arr, y: Arr, w: int, corr: bool) -> Arr:
    mask = np.isnan(x) | np.isnan(y)
    x = np.where(mask, np.nan, x)
    y = np.where(mask, np.nan, y)
    sx, n = _rolling_sum(x, w)
    sy, _ = _rolling_sum(y, w)
    sxy, _ = _rolling_sum(x * y, w)
    nn = np.maximum(n, 1)
    cov = sxy / nn - (sx / nn) * (sy / nn)
    if not corr:
        return np.where(n >= 2, cov, np.nan)
    sxx, _ = _rolling_sum(x * x, w)
    syy, _ = _rolling_sum(y * y, w)
    vx = sxx / nn - (sx / nn) ** 2
    vy = syy / nn - (sy / nn) ** 2
    den = np.sqrt(np.maximum(vx * vy, 0))
    with np.errstate(invalid="ignore", divide="ignore"):
        return np.where((n >= max(3, _min_periods(w))) & (den > 1e-12), cov / den, np.nan)


def ts_rank(x: Arr, w: int) -> Arr:
    out = np.full_like(x, np.nan, dtype=float)
    for t in range(w - 1, x.shape[0]):
        win = x[t - w + 1: t + 1]
        last = win[-1]
        valid = (~np.isnan(win)).sum(axis=0)
        less = (win < last).sum(axis=0)
        r = np.where(valid > 1, less / np.maximum(valid - 1, 1), np.nan)
        out[t] = np.where(np.isnan(last), np.nan, r)
    return out


def ts_decay_linear(x: Arr, w: int) -> Arr:
    acc = np.zeros_like(x, dtype=float)
    wsum = np.zeros_like(x, dtype=float)
    for k in range(w):
        xs = _shift(x, k)
        wt = float(w - k)
        ok = ~np.isnan(xs)
        acc += np.where(ok, xs, 0) * wt
        wsum += ok * wt
    return np.where(wsum > 0, acc / np.maximum(wsum, 1e-12), np.nan)


def ts_backfill(x: Arr, w: int) -> Arr:
    out = x.copy()
    for k in range(1, w + 1):
        out = np.where(np.isnan(out), _shift(x, k), out)
    return out


def ts_minmax(x: Arr, w: int, arg: str) -> Arr:
    out = np.full_like(x, np.nan, dtype=float)
    for t in range(w - 1, x.shape[0]):
        win = x[t - w + 1: t + 1]
        allnan = np.all(np.isnan(win), axis=0)
        filled_hi = np.where(np.isnan(win), -np.inf, win)
        filled_lo = np.where(np.isnan(win), np.inf, win)
        if arg == "scale":
            hi, lo = filled_hi.max(axis=0), filled_lo.min(axis=0)
            rng = hi - lo
            out[t] = np.where(allnan | (rng <= 0), np.nan, (win[-1] - lo) / np.where(rng > 0, rng, 1))
        elif arg == "argmax":
            out[t] = np.where(allnan, np.nan, (w - 1) - filled_hi.argmax(axis=0))
        else:
            out[t] = np.where(allnan, np.nan, (w - 1) - filled_lo.argmin(axis=0))
    return out


def cs_rank(x: Arr) -> Arr:
    filled = np.where(np.isnan(x), np.inf, x)
    order = filled.argsort(axis=1).argsort(axis=1).astype(float)
    valid = (~np.isnan(x)).sum(axis=1, keepdims=True)
    r = order / np.maximum(valid - 1, 1)
    return np.where(np.isnan(x), np.nan, r)


def cs_zscore(x: Arr) -> Arr:
    m = np.nanmean(x, axis=1, keepdims=True)
    s = np.nanstd(x, axis=1, keepdims=True)
    with np.errstate(invalid="ignore", divide="ignore"):
        return (x - m) / np.where(s > 0, s, np.nan)


def cs_scale(x: Arr) -> Arr:
    d = np.nansum(np.abs(x), axis=1, keepdims=True)
    with np.errstate(invalid="ignore", divide="ignore"):
        return x / np.where(d > 0, d, np.nan)


def cs_winsorize(x: Arr, k: float) -> Arr:
    m = np.nanmean(x, axis=1, keepdims=True)
    s = np.nanstd(x, axis=1, keepdims=True)
    return np.clip(x, m - k * s, m + k * s)


def _group_apply(x: Arr, g: Arr, fn: Callable[[Arr], Arr]) -> Arr:
    out = np.full_like(x, np.nan, dtype=float)
    for gid in np.unique(g):
        cols = g == gid
        out[:, cols] = fn(x[:, cols])
    return out


def group_neutralize(x: Arr, g: Arr) -> Arr:
    return _group_apply(x, g, lambda a: a - np.nanmean(a, axis=1, keepdims=True))


def group_rank(x: Arr, g: Arr) -> Arr:
    return _group_apply(x, g, cs_rank)


def group_zscore(x: Arr, g: Arr) -> Arr:
    return _group_apply(x, g, cs_zscore)


def group_scale(x: Arr, g: Arr) -> Arr:
    def f(a: Arr) -> Arr:
        lo = np.nanmin(a, axis=1, keepdims=True)
        hi = np.nanmax(a, axis=1, keepdims=True)
        return (a - lo) / np.where(hi - lo > 0, hi - lo, np.nan)
    return _group_apply(x, g, f)


def group_mean(x: Arr, wts: Arr, g: Arr) -> Arr:
    out = np.full_like(x, np.nan, dtype=float)
    for gid in np.unique(g):
        cols = g == gid
        xv, wv = x[:, cols], wts[:, cols]
        ok = ~(np.isnan(xv) | np.isnan(wv))
        num = np.where(ok, xv * wv, 0).sum(axis=1, keepdims=True)
        den = np.where(ok, wv, 0).sum(axis=1, keepdims=True)
        out[:, cols] = np.where(den != 0, num / np.where(den != 0, den, 1), np.nan)
    return out


def trade_when(cond: Arr, alpha: Arr, exit_: Arr) -> Arr:
    out = np.full_like(alpha, np.nan, dtype=float)
    prev = np.full(alpha.shape[1], np.nan)
    for t in range(alpha.shape[0]):
        cur = np.where(cond[t] > 0, alpha[t], prev)
        cur = np.where(exit_[t] > 0, np.nan, cur)
        out[t] = cur
        prev = cur
    return out


def hump(x: Arr, h: float) -> Arr:
    out = x.copy()
    for t in range(1, x.shape[0]):
        lim = h * np.nansum(np.abs(out[t - 1]))
        change = x[t] - out[t - 1]
        keep = np.abs(change) <= lim
        out[t] = np.where(keep & ~np.isnan(out[t - 1]), out[t - 1], x[t])
    return out


def _safe(fn: Callable[..., Arr]) -> Callable[..., Arr]:
    def inner(*a: Arr) -> Arr:
        with np.errstate(all="ignore"):
            r = fn(*a)
        return np.where(np.isfinite(r), r, np.nan)
    return inner


ELEMENTWISE: dict[str, Callable[..., Arr]] = {
    "add": _safe(lambda *xs: np.sum(np.stack(np.broadcast_arrays(*xs)), axis=0)),
    "subtract": _safe(lambda a, b: a - b),
    "multiply": _safe(lambda *xs: np.prod(np.stack(np.broadcast_arrays(*xs)), axis=0)),
    "divide": _safe(lambda a, b: a / np.where(b == 0, np.nan, b)),
    "reverse": _safe(lambda a: -a),
    "abs": _safe(np.abs),
    "sign": _safe(np.sign),
    "log": _safe(lambda a: np.log(np.where(a > 0, a, np.nan))),
    "sqrt": _safe(lambda a: np.sqrt(np.where(a >= 0, a, np.nan))),
    "inverse": _safe(lambda a: 1.0 / np.where(a == 0, np.nan, a)),
    "power": _safe(lambda a, p: np.power(a, p)),
    "signed_power": _safe(lambda a, p: np.sign(a) * np.power(np.abs(a), p)),
    "max": _safe(lambda *xs: np.max(np.stack(np.broadcast_arrays(*xs)), axis=0)),
    "min": _safe(lambda *xs: np.min(np.stack(np.broadcast_arrays(*xs)), axis=0)),
    "less": _safe(lambda a, b: np.where(np.isnan(a) | np.isnan(b), np.nan, (a < b).astype(float))),
    "greater": _safe(lambda a, b: np.where(np.isnan(a) | np.isnan(b), np.nan, (a > b).astype(float))),
    "less_equal": _safe(lambda a, b: np.where(np.isnan(a) | np.isnan(b), np.nan, (a <= b).astype(float))),
    "greater_equal": _safe(lambda a, b: np.where(np.isnan(a) | np.isnan(b), np.nan, (a >= b).astype(float))),
    "equal": _safe(lambda a, b: np.where(np.isnan(a) | np.isnan(b), np.nan, (a == b).astype(float))),
    "not_equal": _safe(lambda a, b: np.where(np.isnan(a) | np.isnan(b), np.nan, (a != b).astype(float))),
    "and": _safe(lambda a, b: ((a > 0) & (b > 0)).astype(float)),
    "or": _safe(lambda a, b: ((a > 0) | (b > 0)).astype(float)),
    "not": _safe(lambda a: (~(a > 0)).astype(float)),
    "is_nan": lambda a: np.isnan(a).astype(float),
    "if_else": _safe(lambda c, a, b: np.where(np.isnan(c), np.nan, np.where(c > 0, a, b))),
}

TS_1: dict[str, Callable[[Arr, int], Arr]] = {
    "ts_mean": ts_mean,
    "ts_sum": ts_sum,
    "ts_std_dev": ts_std,
    "ts_delta": lambda x, w: x - _shift(x, w),
    "ts_delay": _shift,
    "ts_rank": ts_rank,
    "ts_zscore": lambda x, w: _safe(lambda a, m, s: (a - m) / np.where(s > 0, s, np.nan))(x, ts_mean(x, w), ts_std(x, w)),
    "ts_decay_linear": ts_decay_linear,
    "ts_backfill": ts_backfill,
    "ts_av_diff": lambda x, w: x - ts_mean(x, w),
    "ts_scale": lambda x, w: ts_minmax(x, w, "scale"),
    "ts_arg_max": lambda x, w: ts_minmax(x, w, "argmax"),
    "ts_arg_min": lambda x, w: ts_minmax(x, w, "argmin"),
}
TS_2 = {
    "ts_corr": lambda x, y, w: ts_cov(x, y, w, corr=True),
    "ts_covariance": lambda x, y, w: ts_cov(x, y, w, corr=False),
}
CS = {"rank": cs_rank, "zscore": cs_zscore, "scale": cs_scale}
GROUP = {"group_neutralize": group_neutralize, "group_rank": group_rank,
         "group_zscore": group_zscore, "group_scale": group_scale}
VEC = {"vec_avg": np.nanmean, "vec_sum": np.nansum, "vec_max": np.nanmax, "vec_min": np.nanmin,
       "vec_stddev": np.nanstd}

SUPPORTED_OPS = sorted(
    set(ELEMENTWISE) | set(TS_1) | set(TS_2) | set(CS) | set(GROUP) | set(VEC)
    | {"ts_regression", "group_mean", "trade_when", "hump", "winsorize", "normalize", "vec_count"}
)


class Evaluator:
    """Evaluate a canonical tree on delayed field data.

    data[name] must already be shifted by the simulation delay (value usable on day t)."""

    def __init__(self, data: dict[str, Arr], groups: dict[str, Arr]):
        self.data = data
        self.groups = groups
        self._cache: dict[Node, Arr] = {}

    def __call__(self, node: Node) -> Arr:
        if node in self._cache:
            return self._cache[node]
        v = self._eval(node)
        self._cache[node] = v
        return v

    def _num(self, node: Node) -> float:
        if isinstance(node, Num):
            return node.value
        if isinstance(node, Name) and node.name in ("true", "false"):
            return 1.0 if node.name == "true" else 0.0
        raise EvalError("expected literal")

    def _eval(self, node: Node):
        if isinstance(node, Num):
            return np.float64(node.value)
        if isinstance(node, Name):
            if node.name in self.groups:
                return self.groups[node.name]
            if node.name not in self.data:
                raise EvalError(f"unknown field {node.name}")
            return self.data[node.name]
        op, a = node.op, node.args
        kw = node.kw()
        if op in VEC:
            with np.errstate(all="ignore"), _quiet():
                return VEC[op](self(a[0]), axis=-1)
        if op == "vec_count":
            return (~np.isnan(self(a[0]))).sum(axis=-1).astype(float)
        if op in ELEMENTWISE:
            vals = [self(x) if not isinstance(x, Num) else np.float64(x.value) for x in a]
            return ELEMENTWISE[op](*vals)
        if op in TS_1:
            return TS_1[op](self._mat(a[0]), int(self._num(a[1])))
        if op in TS_2:
            return TS_2[op](self._mat(a[0]), self._mat(a[1]), int(self._num(a[2])))
        if op == "ts_regression":
            y, x, w = self._mat(a[0]), self._mat(a[1]), int(self._num(a[2]))
            beta = _safe(lambda c, v: c / np.where(v > 0, v, np.nan))(ts_cov(y, x, w, False), ts_std(x, w) ** 2)
            alpha = ts_mean(y, w) - beta * ts_mean(x, w)
            return y - (alpha + beta * x)
        if op in CS:
            out = CS[op](self._mat(a[0]))
            return out
        if op == "winsorize":
            return cs_winsorize(self._mat(a[0]), self._num(kw.get("std", Num(4))))
        if op == "normalize":
            x = self._mat(a[0])
            return x - np.nanmean(x, axis=1, keepdims=True)
        if op in GROUP:
            return GROUP[op](self._mat(a[0]), self.groups[a[1].name])  # type: ignore[union-attr]
        if op == "group_mean":
            return group_mean(self._mat(a[0]), self._mat(a[1]), self.groups[a[2].name])  # type: ignore[union-attr]
        if op == "trade_when":
            return trade_when(self._mat(a[0]), self._mat(a[1]), self._mat(a[2]))
        if op == "hump":
            return hump(self._mat(a[0]), self._num(kw.get("hump", Num(0.01))))
        raise EvalError(f"operator '{op}' not supported by the offline evaluator")

    def _mat(self, node: Node) -> Arr:
        v = self(node)
        T, N = next(iter(self.data.values())).shape[:2]
        return np.broadcast_to(np.asarray(v, dtype=float), (T, N)).astype(float)


class _quiet:
    def __enter__(self):
        import warnings
        self._w = warnings.catch_warnings()
        self._w.__enter__()
        warnings.simplefilter("ignore", RuntimeWarning)

    def __exit__(self, *exc):
        self._w.__exit__(*exc)
