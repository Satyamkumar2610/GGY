"""Simulation-budget allocation across families (arms).

Top-two Thompson sampling over discounted Beta posteriors with hierarchical shrinkage:
  arm   = family (hypothesis card x template x region x delay)
  prior = Beta(kappa * mu_card, kappa * (1 - mu_card)), mu_card = pooled success rate of the
          card's families (shrunk toward a global prior) -> a new template of a card that works
          starts optimistic, one of a card that never works starts pessimistic
  reward = 1 if the result passed the SEARCH gate (BRAIN checks + DSR screen), else 0
           -> the allocator never sees lock-box data (no OS leakage into search)
  discount gamma < 1 on every update -> adapts when a dataset saturates or the platform changes
  saturation: arms whose family already produced an accepted finalist are down-weighted,
              pushing budget toward NEW ideas (diversity beats volume; the "correlation wall")
"""

from __future__ import annotations

import random
from dataclasses import dataclass

from qros.config import AllocationCfg
from qros.core.ids import now_iso
from qros.memory.ledger import Ledger


@dataclass
class Arm:
    key: str
    parent: str
    s: float = 0.0
    f: float = 0.0


class Allocator:
    def __init__(self, ledger: Ledger, cfg: AllocationCfg, seed: int = 0):
        self.ledger = ledger
        self.cfg = cfg
        self.rng = random.Random(seed)
        self.saturated: set[str] = set()

    def _arm(self, key: str, parent: str) -> Arm:
        r = self.ledger.one("SELECT * FROM arm_posteriors WHERE arm_key=?", key)
        return Arm(key, parent, r["s"], r["f"]) if r else Arm(key, parent)

    def _parent_mean(self, parent: str) -> float:
        rows = self.ledger.q("SELECT s, f FROM arm_posteriors WHERE parent_key=?", parent)
        s = sum(r["s"] for r in rows)
        f = sum(r["f"] for r in rows)
        k0 = 4.0  # pseudo-observations of the global prior
        return (s + k0 * self.cfg.prior_mean) / (s + f + k0)

    def sample(self, key: str, parent: str) -> float:
        a = self._arm(key, parent)
        mu = self._parent_mean(parent)
        k = self.cfg.kappa
        theta = self.rng.betavariate(k * mu + a.s + 1e-6, k * (1 - mu) + a.f + 1e-6)
        if key in self.saturated:
            theta *= 0.3
        return theta

    def pick(self, arms: dict[str, str], n: int) -> list[str]:
        """arms: family_id -> card_id (only arms that still have pending candidates).
        Returns up to n arm keys (repeats allowed: one pick = one simulation)."""
        if not arms:
            return []
        keys = list(arms)
        picks: list[str] = []
        for _ in range(n):
            if self.rng.random() < self.cfg.explore_eps:
                picks.append(self.rng.choice(keys))
                continue
            draws = {k: self.sample(k, arms[k]) for k in keys}
            best = max(draws, key=draws.get)  # type: ignore[arg-type]
            if len(keys) > 1 and self.rng.random() > self.cfg.top_two_beta:
                redraw = {k: self.sample(k, arms[k]) for k in keys if k != best}
                best = max(redraw, key=redraw.get)  # type: ignore[arg-type]
            picks.append(best)
        return picks

    def update(self, key: str, parent: str, reward: float) -> None:
        g = self.cfg.discount_gamma
        self.ledger.db.execute(
            "UPDATE arm_posteriors SET s = s * ?, f = f * ?, updated_at=? WHERE parent_key=?", (g, g, now_iso(), parent))
        self.ledger.db.execute(
            "INSERT INTO arm_posteriors VALUES (?,?,?,?,?) ON CONFLICT(arm_key) DO UPDATE SET "
            "s = s + excluded.s, f = f + excluded.f, updated_at = excluded.updated_at",
            (key, parent, reward, 1.0 - reward, now_iso()))
