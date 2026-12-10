"""Ground-truth benchmark on FakeBrain.

Because the synthetic market has KNOWN planted effects, we can measure what live BRAIN can never
tell us directly: how many accepted alphas are false discoveries, and how accepted alphas
behave on the sealed test segment. Compared policies (same simulations, same ledger):

  naive   accept every alpha whose BRAIN checks all pass (common community practice)
  engine  qros finalists (BRAIN checks + DSR + PBO + plateau + stability + orthogonality + lock-box)

This benchmark reads sealed test metrics for ALL candidates. That is legitimate only because it
runs in a throwaway ledger on synthetic data; production code paths never do this.
TODO (docs/BENCHMARK.md): add arms R (random typed grammar), L (LLM-only) and Y-ablations.
"""

from __future__ import annotations

import json
import tempfile
from pathlib import Path

import numpy as np

from qros.campaign.runner import Campaign
from qros.config import load_config
from qros.hypotheses.cards import load_cards
from qros.memory.ledger import Ledger
from qros.objective.spec import RuleInterpreter
from qros.platform.fake import FakeBrain
from qros.sim.market import MarketConfig, build_market

TRUE_CARDS = {"gross_profitability", "analyst_revisions", "short_term_reversal", "news_sentiment_drift"}
FALSE_CARDS = {"fundamental_scan_control", "analyst_dispersion"}


def _policy_stats(ledger: Ledger, cand_ids: list[str]) -> dict:
    if not cand_ids:
        return {"accepted": 0, "false_discoveries": 0, "mean_test_sharpe": None, "mean_pairwise_corr": None}
    rows = [ledger.one("SELECT c.card_id, s.test_sealed FROM candidates c JOIN simulations s USING(cand_id) "
                       "WHERE cand_id=?", c) for c in cand_ids]
    test_sr = [json.loads(r["test_sealed"]).get("sharpe", 0.0) for r in rows]
    false = sum(1 for r in rows if r["card_id"] in FALSE_CARDS)
    pnls = [ledger.pnl(c) for c in cand_ids]
    pnls = [p for p in pnls if p is not None]
    corr = None
    if len(pnls) > 1:
        n = min(len(p) for p in pnls)
        cm = np.corrcoef(np.column_stack([p[-n:] for p in pnls]), rowvar=False)
        corr = float((cm.sum() - np.trace(cm)) / (cm.shape[0] * (cm.shape[0] - 1)))
    return {"accepted": len(cand_ids), "false_discoveries": false,
            "mean_test_sharpe": round(float(np.mean(test_sr)), 3),
            "share_test_sharpe_le_0": round(float(np.mean(np.array(test_sr) <= 0)), 3),
            "mean_pairwise_corr": None if corr is None else round(corr, 3)}


def null_calibration(m: int = 1000, years: float = 5.0, seed: int = 0, sharpe_bar: float = 1.25,
                     dsr_bar: float = 0.95) -> dict:
    """M pure-noise daily PnL series (true Sharpe = 0). How many would a naive 'Sharpe >= bar'
    rule accept, versus the DSR gate using the trial count M?"""
    from qros.evaluate import stats

    rng = np.random.default_rng(seed)
    t = int(years * 252)
    pnl = rng.normal(0, 1, (t, m))
    sr_ann = np.array([stats.sharpe(pnl[:, j]) for j in range(m)]) * stats.ANN
    n_eff, var_sr = stats.trial_stats(pnl, m)
    dsr = np.array([stats.deflated_sharpe(pnl[:, j], n_eff, var_sr)[0] for j in range(m)])
    return {"noise_strategies": m, "years": years, "best_noise_sharpe": round(float(sr_ann.max()), 3),
            "expected_best_noise_sharpe": round(stats.expected_max_sr(n_eff, var_sr) * stats.ANN, 3),
            f"naive_accepts_sharpe_ge_{sharpe_bar}": int((sr_ann >= sharpe_bar).sum()),
            f"dsr_accepts_ge_{dsr_bar}": int((dsr >= dsr_bar).sum())}


def run_bench(budget: int = 200, seed: int = 7, cards_dir: str | Path | None = None) -> dict:
    cfg = load_config()
    root = Path(__file__).resolve().parents[2]
    cards = [c.adopt("bench") for c in load_cards(cards_dir or root / "configs" / "cards")]
    port = FakeBrain(build_market(MarketConfig(seed=seed)))
    with tempfile.TemporaryDirectory() as tmp:
        ledger = Ledger(Path(tmp) / "bench.db")
        spec = RuleInterpreter().interpret(f"USA delay 1, {budget} simulations")
        camp = Campaign(spec, cards, port, ledger, cfg, port.catalog, seed=seed)
        camp.plan()
        rep = camp.run()
        naive = []
        for r in ledger.q("SELECT cand_id, checks FROM simulations WHERE status='COMPLETE'"):
            checks = json.loads(r["checks"] or "[]")
            if checks and all(c.get("result") == "PASS" for c in checks):
                naive.append(r["cand_id"])
        out = {
            "budget": budget, "seed": seed, "sims_used": rep.sims_used, "n_eff": round(rep.n_eff, 1),
            "naive_brain_checks_only": _policy_stats(ledger, naive),
            "engine_finalists": _policy_stats(ledger, rep.finalists),
            "engine_watchlist": _policy_stats(ledger, rep.watchlist),
            "null_calibration": null_calibration(),
            "note": "synthetic ground truth; absolute numbers say nothing about live BRAIN",
        }
        ledger.db.close()
    return out
