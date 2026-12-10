"""Selection-aware statistics. Pure functions over daily PnL series; no platform access.

References (research notes statistical_validity.md; verify formulas against the papers before
changing them — tests/test_stats.py pins the reference numbers):
  PSR / DSR        Bailey & Lopez de Prado (2012, 2014)  SSRN 1821643, 2460551
  E[max SR] null   "False Strategy Theorem", Bailey et al. (2014), Lopez de Prado (2018)
  effective N      N_eff = rho_bar + (1 - rho_bar) * M   (Lopez de Prado 2019 approximation)
  PBO via CSCV     Bailey, Borwein, Lopez de Prado & Zhu (2017)  SSRN 2326253
  Holm / BH        Holm (1979); Benjamini & Hochberg (1995)
  alpha-investing  Foster & Stine (2008)
All Sharpe ratios inside this module are PER-PERIOD (daily) unless the name says `ann`.
"""

from __future__ import annotations

import math
from itertools import combinations
from statistics import NormalDist

import numpy as np

_N = NormalDist()
EULER_GAMMA = 0.5772156649015329
ANN = math.sqrt(252.0)


def sharpe(r: np.ndarray) -> float:
    r = np.asarray(r, dtype=float)
    sd = r.std(ddof=1)
    return float(r.mean() / sd) if sd > 0 else 0.0


def moments(r: np.ndarray) -> tuple[float, float]:
    """(skew, raw kurtosis) - normal => (0, 3)."""
    r = np.asarray(r, dtype=float)
    m, s = r.mean(), r.std()
    if s == 0:
        return 0.0, 3.0
    z = (r - m) / s
    return float((z**3).mean()), float((z**4).mean())


def psr(sr: float, sr0: float, t: int, skew: float = 0.0, kurt: float = 3.0) -> float:
    """Probabilistic Sharpe Ratio: P(true SR > sr0) given an observed per-period SR over t obs."""
    den = 1.0 - skew * sr + (kurt - 1.0) / 4.0 * sr * sr
    if den <= 0 or t < 2:
        return 0.0
    return _N.cdf((sr - sr0) * math.sqrt(t - 1) / math.sqrt(den))


def expected_max_sr(n_trials: float, var_sr: float) -> float:
    """Expected maximum of n independent null SR estimates with variance var_sr."""
    n = max(float(n_trials), 1.0)
    if n <= 1:
        return 0.0
    a = _N.inv_cdf(1.0 - 1.0 / n)
    b = _N.inv_cdf(1.0 - 1.0 / (n * math.e))
    return math.sqrt(max(var_sr, 0.0)) * ((1 - EULER_GAMMA) * a + EULER_GAMMA * b)


def deflated_sharpe(r: np.ndarray, n_eff: float, var_sr: float) -> tuple[float, float]:
    """Returns (DSR, sr0). sr0 is the per-period SR that pure luck is expected to reach."""
    r = np.asarray(r, dtype=float)
    sr = sharpe(r)
    sk, ku = moments(r)
    sr0 = expected_max_sr(n_eff, var_sr)
    return psr(sr, sr0, len(r), sk, ku), sr0


def avg_offdiag_corr(m: np.ndarray) -> float:
    if m.shape[1] < 2:
        return 0.0
    c = np.corrcoef(m, rowvar=False)
    c = np.nan_to_num(c)
    k = c.shape[0]
    return float((c.sum() - np.trace(c)) / (k * (k - 1)))


def effective_trials(m_total: int, rho_bar: float) -> float:
    rho = min(max(rho_bar, 0.0), 1.0)
    return max(1.0, rho + (1.0 - rho) * m_total)


def trial_stats(pnl_matrix: np.ndarray | None, m_total: int, variance: str = "null") -> tuple[float, float]:
    """(N_eff, Var[SR]) for the DSR, from ALL trials in a region/delay (never reset).

    variance="null"      Var[SR] = 1/T, the sampling variance of a per-period SR estimate under
                         H0 (the convention behind the report's E[max SR] tables). Default.
    variance="empirical" Var[SR] = cross-trial variance of observed SRs (Bailey & Lopez de Prado's
                         estimator), floored at 1/T. Much stricter when the trial set contains
                         genuine signals or sign-flipped variants, which widen the dispersion."""
    if pnl_matrix is None or pnl_matrix.shape[1] == 0:
        return float(max(m_total, 1)), 1.0 / 1000
    t = pnl_matrix.shape[0]
    var_sr = 1.0 / t
    if variance == "empirical" and pnl_matrix.shape[1] > 1:
        srs = np.array([sharpe(pnl_matrix[:, j]) for j in range(pnl_matrix.shape[1])])
        var_sr = max(float(srs.var(ddof=1)), var_sr)
    rho = avg_offdiag_corr(pnl_matrix) if pnl_matrix.shape[1] <= 400 else avg_offdiag_corr(pnl_matrix[:, -400:])
    return effective_trials(m_total, rho), var_sr


def pbo_cscv(m: np.ndarray, s: int = 10) -> tuple[float, list[float], float]:
    """Probability of Backtest Overfitting. m: (T, K) daily pnl of K variants of ONE selection
    process (e.g. one family). Returns (PBO, logits, P[OOS Sharpe of the IS-best <= 0]).

    Read them together: high PBO with low P[OOS loss] means the variants are near-equivalent
    (choosing among them is uninformative but harmless); high PBO with high P[OOS loss] means
    the selection is fitting noise."""
    t, k = m.shape
    if k < 2:
        return float("nan"), [], float("nan")
    s = s if s % 2 == 0 else s - 1
    blocks = np.array_split(np.arange(t), s)
    logits: list[float] = []
    oos_best: list[float] = []
    for is_idx in combinations(range(s), s // 2):
        oos_idx = [i for i in range(s) if i not in is_idx]
        is_rows = np.concatenate([blocks[i] for i in is_idx])
        oos_rows = np.concatenate([blocks[i] for i in oos_idx])
        is_sr = np.array([sharpe(m[is_rows, j]) for j in range(k)])
        oos_sr = np.array([sharpe(m[oos_rows, j]) for j in range(k)])
        best = int(is_sr.argmax())
        oos_best.append(float(oos_sr[best]))
        rank = (oos_sr < oos_sr[best]).sum() + 0.5 * ((oos_sr == oos_sr[best]).sum() - 1)
        w = (rank + 1) / (k + 1)  # relative rank in (0, 1)
        logits.append(math.log(w / (1 - w)))
    return float(np.mean(np.array(logits) <= 0)), logits, float(np.mean(np.array(oos_best) <= 0))


def holm(pvals: list[float], alpha: float = 0.05) -> list[bool]:
    order = sorted(range(len(pvals)), key=lambda i: pvals[i])
    reject = [False] * len(pvals)
    m = len(pvals)
    for rank, i in enumerate(order):
        if pvals[i] <= alpha / (m - rank):
            reject[i] = True
        else:
            break
    return reject


def benjamini_hochberg(pvals: list[float], q: float = 0.10) -> list[bool]:
    m = len(pvals)
    order = sorted(range(m), key=lambda i: pvals[i])
    k_max = -1
    for rank, i in enumerate(order, start=1):
        if pvals[i] <= q * rank / m:
            k_max = rank
    out = [False] * m
    for rank, i in enumerate(order, start=1):
        out[i] = rank <= k_max
    return out


def sharpe_pvalue(r: np.ndarray) -> float:
    """One-sided p-value of H0: SR <= 0, non-normality adjusted (1 - PSR(0))."""
    sk, ku = moments(r)
    return 1.0 - psr(sharpe(r), 0.0, len(r), sk, ku)


def ann_sharpe_pvalue(sr_ann: float, n_days: int) -> float:
    """p-value from an annualised Sharpe over n_days assuming iid normal (used for lock-box stats,
    where only summary metrics are available)."""
    return 1.0 - _N.cdf(sr_ann / ANN * math.sqrt(max(n_days - 1, 1)))


def yearly_stats(r: np.ndarray, days: int = 252) -> tuple[float, float]:
    """(share of positive years, max share of total PnL earned in a single year)."""
    chunks = [r[i:i + days] for i in range(0, len(r) - days // 2, days)]
    sums = np.array([c.sum() for c in chunks if len(c)])
    if len(sums) == 0:
        return 0.0, 1.0
    pos = float((sums > 0).mean())
    tot = sums.sum()
    share = float(sums.max() / tot) if tot > 0 else 1.0
    return pos, share


def max_corr(r: np.ndarray, pool: dict[str, np.ndarray]) -> tuple[float, str | None]:
    best, who = -1.0, None
    for k, p in pool.items():
        n = min(len(r), len(p))
        if n < 30:
            continue
        c = float(np.corrcoef(r[-n:], p[-n:])[0, 1])
        if c > best:
            best, who = c, k
    return best, who


class AlphaInvesting:
    """Online FDR control for sequential lock-box looks (Foster & Stine 2008).
    Spend alpha_j = wealth / 2 on each test; reject -> earn `payout`; accept -> pay alpha_j/(1-alpha_j)."""

    def __init__(self, wealth: float = 0.05, payout: float = 0.05):
        self.wealth = wealth
        self.payout = payout

    def test(self, p: float) -> tuple[bool, float]:
        a = self.wealth / 2.0
        if a <= 0:
            return False, 0.0
        if p <= a:
            self.wealth += self.payout
            return True, a
        self.wealth -= a / (1.0 - a)
        return False, a
