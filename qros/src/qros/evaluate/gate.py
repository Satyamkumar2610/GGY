"""Evaluation gate. BRAIN checks are CONSTRAINTS (necessary); the engine's own selection-aware
statistics are the DECISION. The gate's code and thresholds are never writable by generators,
repairs, LLM calls or plugins (see CLAUDE.md invariants).

Stages
  search      after every simulation: BRAIN checks + objective hard limits + DSR >= search.dsr_min
  validation  once a candidate is a finalist: DSR >= 0.95 with the FINAL trial count, family PBO,
              window plateau, year stability, orthogonality to already-accepted finalists
  holdout     single sealed look at the test period (testPeriod lock-box) + alpha-investing
"""

from __future__ import annotations

import json
from dataclasses import asdict, dataclass, field

import numpy as np

from qros.config import EngineConfig
from qros.core.ids import now_iso
from qros.evaluate import stats
from qros.memory.ledger import Ledger


@dataclass
class GateDecision:
    cand_id: str
    stage: str
    passed: bool
    reasons: list[str] = field(default_factory=list)
    failing_checks: list[str] = field(default_factory=list)
    metrics: dict[str, float] = field(default_factory=dict)

    def record(self, ledger: Ledger) -> None:
        ledger.db.execute("INSERT OR REPLACE INTO gate_decisions VALUES (?,?,?,?)",
                          (self.cand_id, self.stage, json.dumps(asdict(self)), now_iso()))


class Gate:
    version = "gate-1.0"

    def __init__(self, ledger: Ledger, cfg: EngineConfig, hard_limits: dict[str, float] | None = None):
        self.ledger = ledger
        self.cfg = cfg
        self.hard = hard_limits or {}
        self._trial_cache: dict[tuple[str, int], tuple[int, float, float]] = {}
        self.investing = stats.AlphaInvesting(cfg.gates.holdout.alpha_investing_wealth,
                                              cfg.gates.holdout.alpha_investing_payout)

    # ------------------------------------------------------------------ trial accounting
    def trial_stats(self, region: str, delay: int, force: bool = False) -> tuple[int, float, float]:
        """(M_total, N_eff, Var[SR]) over ALL recorded trials for region/delay (never reset).
        Recomputed when the trial count grew by >= 10% (or force)."""
        m_total = len(self.ledger.trials(region, delay))
        key = (region, delay)
        cached = self._trial_cache.get(key)
        if not force and cached and m_total <= cached[0] * 1.1 + 2:
            return m_total, cached[1] * (m_total / max(cached[0], 1)), cached[2]
        _, mat = self.ledger.trial_pnl_matrix(region, delay)
        n_eff, var_sr = stats.trial_stats(mat, m_total, self.cfg.gates.dsr_variance)
        self._trial_cache[key] = (m_total, n_eff, var_sr)
        return m_total, n_eff, var_sr

    # ------------------------------------------------------------------ stages
    def search(self, cand_id: str, region: str, delay: int) -> GateDecision:
        res = self.ledger.result(cand_id)
        d = GateDecision(cand_id, "search", passed=False)
        if not res or res["status"] != "COMPLETE":
            d.reasons.append("simulation did not complete")
            d.record(self.ledger)
            return d
        train = res["train"] or {}
        d.failing_checks = [c["name"] for c in res["checks"] if c.get("result") == "FAIL"]
        for key, limit in self.hard.items():
            if key == "turnover_max" and train.get("turnover", 0) > limit:
                d.failing_checks.append("OBJECTIVE_TURNOVER")
            if key == "sharpe_min" and train.get("sharpe", 0) < limit:
                d.failing_checks.append("OBJECTIVE_SHARPE")
        pnl = self.ledger.pnl(cand_id)
        m_total, n_eff, var_sr = self.trial_stats(region, delay)
        if pnl is not None and len(pnl) > 30:
            dsr, sr0 = stats.deflated_sharpe(pnl, n_eff, var_sr)
            d.metrics.update(dsr=round(dsr, 4), sr0_ann=round(sr0 * stats.ANN, 3), n_eff=round(n_eff, 1),
                             m_total=m_total, sharpe_ann=round(stats.sharpe(pnl) * stats.ANN, 3))
        else:
            dsr = 0.0
        if d.failing_checks:
            d.reasons.append("BRAIN/objective checks failed: " + ",".join(d.failing_checks))
        if dsr < self.cfg.gates.search.dsr_min:
            d.reasons.append(f"DSR {dsr:.2f} < {self.cfg.gates.search.dsr_min} (luck explains it at N_eff={n_eff:.0f})")
        d.passed = not d.reasons
        d.record(self.ledger)
        return d

    def validation(self, cand_id: str, region: str, delay: int, accepted_pool: dict[str, np.ndarray]) -> GateDecision:
        v = self.cfg.gates.validation
        d = GateDecision(cand_id, "validation", passed=False)
        pnl = self.ledger.pnl(cand_id)
        cand = self.ledger.candidate(cand_id)
        if pnl is None or cand is None:
            d.reasons.append("no pnl")
            d.record(self.ledger)
            return d
        m_total, n_eff, var_sr = self.trial_stats(region, delay, force=True)
        dsr, sr0 = stats.deflated_sharpe(pnl, n_eff, var_sr)
        sr = stats.sharpe(pnl)
        d.metrics.update(dsr=round(dsr, 4), n_eff=round(n_eff, 1), m_total=m_total,
                         sharpe_ann=round(sr * stats.ANN, 3), sr0_ann=round(sr0 * stats.ANN, 3))
        if dsr < v.dsr_min:
            d.reasons.append(f"DSR {dsr:.3f} < {v.dsr_min}")

        # family-level overfitting: PBO over all completed variants of the same family
        fam_rows = self.ledger.q("SELECT c.cand_id FROM candidates c JOIN simulations s USING(cand_id) "
                                 "WHERE c.family_id=? AND s.has_pnl=1", cand["family_id"])
        fam = [self.ledger.pnl(r["cand_id"]) for r in fam_rows]
        fam = [p for p in fam if p is not None]
        if len(fam) >= v.pbo_min_variants:
            n = min(len(p) for p in fam)
            pbo, _, p_loss = stats.pbo_cscv(np.column_stack([p[-n:] for p in fam]))
            d.metrics.update(family_pbo=round(pbo, 3), p_oos_loss=round(p_loss, 3))
            if p_loss > v.p_oos_loss_max:
                d.reasons.append(f"selected variant loses out-of-sample in {p_loss:.0%} of CSCV splits")
            elif pbo > v.pbo_max and p_loss > 0:
                d.reasons.append(f"family PBO {pbo:.2f} > {v.pbo_max} and the selection loses OOS in some splits")

        # plateau: window-neighbours (same skeleton, same settings family) should not collapse
        sibs = self.ledger.q("SELECT c.cand_id FROM candidates c JOIN simulations s USING(cand_id) "
                             "WHERE c.h_skel=? AND c.cand_id<>? AND s.has_pnl=1", cand["h_skel"], cand_id)
        if sibs:
            neigh = [stats.sharpe(p) for p in (self.ledger.pnl(r["cand_id"]) for r in sibs) if p is not None]
            ratio = float(np.median(neigh) / sr) if sr > 0 and neigh else 0.0
            d.metrics["plateau_ratio"] = round(ratio, 3)
            if ratio < v.plateau_ratio:
                d.reasons.append(f"parameter spike: neighbour/candidate Sharpe {ratio:.2f} < {v.plateau_ratio}")
        else:
            d.metrics["plateau_ratio"] = float("nan")

        pos, share = stats.yearly_stats(pnl)
        d.metrics.update(positive_years=round(pos, 3), max_year_share=round(share, 3))
        if pos < v.positive_years_min:
            d.reasons.append(f"only {pos:.0%} positive years")
        if share > v.max_year_pnl_share:
            d.reasons.append(f"{share:.0%} of PnL from one year")

        c, who = stats.max_corr(pnl, accepted_pool)
        d.metrics["pool_max_corr"] = round(c, 3)
        if who is not None and c > v.pool_corr_max:
            d.reasons.append(f"corr {c:.2f} with accepted finalist {who}")
        d.passed = not d.reasons
        d.record(self.ledger)
        return d

    def holdout(self, cand_id: str, test_days: int | None = None) -> GateDecision:
        """The ONLY code path that opens the sealed test segment. One look per candidate."""
        h = self.cfg.gates.holdout
        d = GateDecision(cand_id, "holdout", passed=False)
        already = self.ledger.one("SELECT 1 FROM holdout_looks WHERE cand_id=?", cand_id) is not None
        test = self.ledger.reveal_test(cand_id)
        if not test or "sharpe" not in test or test.get("sharpe") is None:
            d.reasons.append("no sealed test metrics (set testPeriod on every simulation)")
            d.record(self.ledger)
            return d
        sr = float(test["sharpe"])
        p = stats.ann_sharpe_pvalue(sr, test_days or 378)
        d.metrics.update(test_sharpe=sr, test_p=round(p, 4), alpha_wealth=round(self.investing.wealth, 4))
        if already:
            d.reasons.append("lock-box already opened for this candidate (re-look not allowed)")
        if sr <= h.test_sharpe_min:
            d.reasons.append(f"test-period Sharpe {sr:.2f} <= {h.test_sharpe_min}")
        if not already:
            reject, spent = self.investing.test(p)
            d.metrics["alpha_spent"] = round(spent, 4)
            if not reject:
                d.reasons.append(f"online FDR: p={p:.3f} > alpha_j={spent:.4f}")
        d.passed = not d.reasons
        d.record(self.ledger)
        return d
