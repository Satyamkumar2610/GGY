"""Synthetic equity panel with PLANTED, KNOWN alphas.

Purpose: an offline, deterministic stand-in for BRAIN so every part of the loop (compiler,
broker, gate, repair, allocator) can be tested end-to-end and regression-benchmarked without
spending real simulations. It is a TEST HARNESS, not a model of real markets: absolute Sharpe
levels here say nothing about BRAIN outcomes. What it does give you is GROUND TRUTH:

  planted (genuinely predictive, next-day):
    quality      : gross_profit / assets (slow, quarterly updates; carries a NON-predictive
                   sector bias -> needs industry/sector neutralization)
    revision     : est_eps_rev (monthly updates)
    reversal     : 5-day return reversal (fast, high turnover)
    news         : news_sentiment / news_tone_vec (1-day, 60% coverage)
  pure noise (no predictive power by construction):
    fnd_noise_*, anl_noise_*, est_dispersion, short_noise_*

So a correct research engine must (a) find the planted effects, (b) reject noise fields even
when multiple testing makes some of them clear the BRAIN-style thresholds in-sample.
"""

from __future__ import annotations

from dataclasses import dataclass, field

import numpy as np

from qros.catalog.model import Catalog, FieldInfo


@dataclass
class MarketConfig:
    n_stocks: int = 300
    n_years_is: float = 5.0
    test_days: int = 378  # P1Y6M lock-box
    burn_days: int = 260
    seed: int = 7
    n_sectors: int = 8
    n_industries: int = 24
    n_subindustries: int = 60
    ic_quality: float = 0.0120
    ic_revision: float = 0.0095
    ic_reversal: float = 0.0090
    ic_news: float = 0.0100
    n_fund_noise: int = 8
    n_anl_noise: int = 3

    @property
    def n_days(self) -> int:
        return self.burn_days + int(round(self.n_years_is * 252)) + self.test_days


@dataclass
class Market:
    cfg: MarketConfig
    returns: np.ndarray  # (T, N) realised day-t returns
    fields: dict[str, np.ndarray]  # name -> (T, N) or (T, N, K); value KNOWN at end of day t
    groups: dict[str, np.ndarray]  # name -> (N,) int
    sub_universe: np.ndarray  # (N,) bool: top third by average cap
    catalog_fields: dict[str, FieldInfo] = field(default_factory=dict)

    @property
    def is_slice(self) -> slice:
        return slice(self.cfg.burn_days, self.cfg.n_days - self.cfg.test_days)

    @property
    def test_slice(self) -> slice:
        return slice(self.cfg.n_days - self.cfg.test_days, self.cfg.n_days)

    def catalog(self, region: str = "USA", delay: int = 1, universe: str = "TOP3000", operators: list[str] | None = None) -> Catalog:
        from qros.sim.evaluator import SUPPORTED_OPS

        return Catalog(region=region, delay=delay, universe=universe, fields=dict(self.catalog_fields),
                       operators=sorted(operators or SUPPORTED_OPS), source="fake")


def _zs(x: np.ndarray) -> np.ndarray:
    m = np.nanmean(x, axis=-1, keepdims=True)
    s = np.nanstd(x, axis=-1, keepdims=True)
    return (x - m) / np.where(s > 0, s, 1.0)


def build_market(cfg: MarketConfig | None = None) -> Market:
    cfg = cfg or MarketConfig()
    rng = np.random.default_rng(cfg.seed)
    T, N = cfg.n_days, cfg.n_stocks

    sub = rng.integers(0, cfg.n_subindustries, N)
    ind = sub % cfg.n_industries
    sec = ind % cfg.n_sectors

    beta = rng.uniform(0.6, 1.4, N)
    idio_vol = 0.035 * rng.uniform(0.7, 1.5, N)  # sets PnL vol so annual returns land near 10-20% for SR~2
    shares = np.exp(rng.normal(18, 1.0, N))

    # latent predictive states
    q_lat = rng.normal(size=N)
    rev_lat = rng.normal(size=N)
    q_obs = np.full((T, N), np.nan)
    rev_obs = np.full((T, N), np.nan)
    # news tone: AR(1) with ~3-day half-life (attention decays over days, not instantly)
    news_lat = np.zeros((T, N))
    news_lat[0] = rng.normal(size=N)
    for t in range(1, T):
        news_lat[t] = 0.8 * news_lat[t - 1] + 0.6 * rng.normal(size=N)
    sector_bias = rng.normal(0, 0.06, cfg.n_sectors)

    ret = np.zeros((T, N))
    mkt = rng.normal(0.0003, 0.01, T)
    sec_ret = rng.normal(0, 0.006, (T, cfg.n_sectors))
    eps = rng.normal(size=(T, N)) * idio_vol
    sigma_tot = float(np.sqrt(np.mean(idio_vol**2)))

    # IC -> per-unit-z expected return: E[r | z] = IC * sigma
    k_q, k_rev, k_rv, k_news = (cfg.ic_quality * sigma_tot, cfg.ic_revision * sigma_tot,
                                cfg.ic_reversal * sigma_tot, cfg.ic_news * sigma_tot)

    q_hist = np.zeros((T, N))
    rv_hist = np.zeros((T, N))
    for t in range(T):
        # slow latent dynamics
        q_lat = 0.999 * q_lat + np.sqrt(1 - 0.999**2) * rng.normal(size=N)
        rev_lat = 0.98 * rev_lat + np.sqrt(1 - 0.98**2) * rng.normal(size=N)
        q_hist[t] = q_lat
        rv_hist[t] = rev_lat
        alpha = np.zeros(N)
        if t >= 1:
            alpha += k_q * _zs(q_hist[t - 1]) + k_rev * _zs(rv_hist[t - 1]) + k_news * _zs(news_lat[t - 1])
        if t >= 6:
            past5 = ret[t - 5:t].sum(axis=0)
            alpha -= k_rv * _zs(past5)
        ret[t] = beta * mkt[t] + sec_ret[t, sec] + alpha + eps[t]
        # observation schedule: quality quarterly (with lag), revisions monthly
        if t % 63 == 0 or t == 0:
            q_obs[t] = q_lat + rng.normal(0, 0.5, N)
        else:
            q_obs[t] = q_obs[t - 1]
        if t % 21 == 0 or t == 0:
            rev_obs[t] = rev_lat + rng.normal(0, 0.5, N)
        else:
            rev_obs[t] = rev_obs[t - 1]

    close = 20 * np.exp(np.cumsum(np.log1p(np.clip(ret, -0.5, None)), axis=0))
    cap = close * shares
    volume = np.exp(np.log(shares)[None, :] - 4.5 + 0.3 * rng.normal(size=(T, N)))
    vwap = close * (1 + 0.002 * rng.normal(size=(T, N)))

    assets = np.repeat((cap.mean(axis=0) * rng.uniform(0.5, 2.0, N))[None, :], T, axis=0)
    gp_ratio = 0.25 + 0.05 * q_obs + sector_bias[sec][None, :]
    gross_profit = assets * gp_ratio
    revenue = assets * (0.9 + 0.1 * rng.normal(size=N))[None, :]
    cogs = revenue - gross_profit
    est_eps_rev = rev_obs * 0.02

    news_obs = news_lat + rng.normal(0, 0.6, (T, N))
    news_mask = rng.random((T, N)) < 0.4
    news_sent = np.where(news_mask, np.nan, news_obs)
    news_vec = np.stack([np.where(news_mask, np.nan, news_lat + rng.normal(0, 1.0, (T, N))) for _ in range(4)], axis=-1)

    fields: dict[str, np.ndarray] = {
        "close": close, "returns": ret, "volume": volume, "vwap": vwap, "cap": cap,
        "assets": assets, "gross_profit": gross_profit, "revenue": revenue, "cogs": cogs,
        "est_eps_rev": est_eps_rev, "est_dispersion": None,  # filled below (noise)
        "news_sentiment": news_sent, "news_tone_vec": news_vec,
    }
    meta: dict[str, FieldInfo] = {
        "close": FieldInfo(id="close", category="pv", dataset="pv1"),
        "returns": FieldInfo(id="returns", category="pv", dataset="pv1"),
        "volume": FieldInfo(id="volume", category="pv", dataset="pv1"),
        "vwap": FieldInfo(id="vwap", category="pv", dataset="pv1"),
        "cap": FieldInfo(id="cap", category="pv", dataset="pv1"),
        "assets": FieldInfo(id="assets", category="fundamental", dataset="fundamental6", coverage=0.98),
        "gross_profit": FieldInfo(id="gross_profit", category="fundamental", dataset="fundamental6", coverage=0.97),
        "revenue": FieldInfo(id="revenue", category="fundamental", dataset="fundamental6", coverage=0.97),
        "cogs": FieldInfo(id="cogs", category="fundamental", dataset="fundamental6", coverage=0.96),
        "est_eps_rev": FieldInfo(id="est_eps_rev", category="analyst", dataset="analyst4", coverage=0.9),
        "est_dispersion": FieldInfo(id="est_dispersion", category="analyst", dataset="analyst4", coverage=0.9),
        "news_sentiment": FieldInfo(id="news_sentiment", category="news", dataset="news12", coverage=0.6),
        "news_tone_vec": FieldInfo(id="news_tone_vec", type="VECTOR", category="news", dataset="news12", coverage=0.6),
    }

    def rw_quarterly() -> np.ndarray:
        x = np.cumsum(rng.normal(size=(T // 63 + 1, N)), axis=0)
        return np.repeat(x, 63, axis=0)[:T] * 1.0

    fields["est_dispersion"] = np.abs(rw_quarterly())
    for k in range(cfg.n_fund_noise):
        name = f"fnd_noise_{k + 1}"
        fields[name] = rw_quarterly() + 50
        meta[name] = FieldInfo(id=name, category="fundamental", dataset="fundamental6", coverage=0.95)
    for k in range(cfg.n_anl_noise):
        name = f"anl_noise_{k + 1}"
        x = np.cumsum(rng.normal(size=(T // 21 + 1, N)), axis=0)
        fields[name] = np.repeat(x, 21, axis=0)[:T]
        meta[name] = FieldInfo(id=name, category="analyst", dataset="analyst4", coverage=0.9)

    groups = {"market": np.zeros(N, dtype=int), "sector": sec, "industry": ind, "subindustry": sub}
    sub_universe = cap.mean(axis=0) >= np.quantile(cap.mean(axis=0), 2 / 3)
    return Market(cfg=cfg, returns=ret, fields=fields, groups=groups, sub_universe=sub_universe, catalog_fields=meta)
