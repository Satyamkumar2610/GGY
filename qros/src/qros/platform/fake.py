"""FakeBrain: offline implementation of BrainPort over the synthetic market.

Reproduces the platform BEHAVIOURS the engine must survive (not BRAIN's numbers):
  - POST returns a Location; polling returns Retry-After until done            [A]
  - per-account concurrency limit -> 429 CONCURRENT_SIMULATION_LIMIT_EXCEEDED  [B]
  - platform-side validation errors (unknown field / operator)                 [A]
  - periodic Persona re-authentication (401 + persona Location)                [A]
  - a daily simulation quota                                                   [A]
  - self-correlation check against the user's submitted pool                   [A rule, 0.7 / +10%]
"""

from __future__ import annotations

import itertools
from dataclasses import dataclass, field

import numpy as np

from qros.core.errors import (
    ConcurrencyLimited,
    DailyQuotaExhausted,
    ExpressionError,
    PersonaRequired,
    SimulationValidationFailed,
)
from qros.core.hashing import content_hash
from qros.ir.compiler import compile_expression
from qros.ir.lint import LintConfig
from qros.platform.port import AlphaResult, SimHandle, SimStatus
from qros.sim.backtest import CheckLimits, SimOutcome, simulate
from qros.sim.market import Market, MarketConfig, build_market


@dataclass
class FakeConfig:
    slots: int = 3
    polls_until_done: int = 1
    daily_quota: int = 100_000
    persona_every: int | None = None  # require persona after this many POSTs
    limits: CheckLimits = field(default_factory=CheckLimits)


class FakeBrain:
    name = "fake"

    def __init__(self, market: Market | None = None, cfg: FakeConfig | None = None):
        self.market = market or build_market(MarketConfig())
        self.cfg = cfg or FakeConfig()
        self.catalog = self.market.catalog()
        self._ids = itertools.count(1)
        self._sims: dict[str, dict] = {}
        self._alphas: dict[str, SimOutcome] = {}
        self._alpha_meta: dict[str, dict] = {}
        self.submitted: dict[str, np.ndarray] = {}  # alpha_id -> IS daily pnl
        self.in_flight = 0
        self.post_count = 0
        self.successful_sims = 0
        self.persona_pending: str | None = None

    async def authenticate(self) -> None:
        return None

    def complete_persona(self) -> None:
        self.persona_pending = None

    async def create_simulation(self, body) -> SimHandle:
        if isinstance(body, list):
            raise SimulationValidationFailed("multi-simulation not implemented in FakeBrain (TODO)")
        if self.persona_pending:
            raise PersonaRequired(self.persona_pending)
        if self.cfg.persona_every and self.post_count and self.post_count % self.cfg.persona_every == 0:
            self.persona_pending = f"/authentication/persona?inquiry=fake{self.post_count}"
            raise PersonaRequired(self.persona_pending)
        if self.successful_sims >= self.cfg.daily_quota:
            raise DailyQuotaExhausted(3600)
        if self.in_flight >= self.cfg.slots:
            raise ConcurrencyLimited("CONCURRENT_SIMULATION_LIMIT_EXCEEDED")
        self.post_count += 1
        expr, settings = body["regular"], body["settings"]
        try:
            # the platform validates fields/operators but not our research lints
            c = compile_expression(expr, self.catalog, lint_cfg=LintConfig(enforce_window_grid=False, max_depth=99,
                                                                           max_distinct_fields=99, max_ops=99))
        except ExpressionError as e:
            raise SimulationValidationFailed({"regular": str(e)}) from e
        sid = f"S{next(self._ids)}"
        out = simulate(c.tree, settings, self.market, self.cfg.limits)
        self._sims[sid] = {"remaining": self.cfg.polls_until_done, "out": out, "expr": expr, "settings": settings}
        self.in_flight += 1
        return SimHandle(location=f"/simulations/{sid}")

    async def poll(self, handle: SimHandle) -> SimStatus:
        sid = handle.location.rsplit("/", 1)[-1]
        s = self._sims[sid]
        if s["remaining"] > 0:
            s["remaining"] -= 1
            return SimStatus(done=False, retry_after=0.0, progress=0.5)
        if not s.get("finished"):
            s["finished"] = True
            self.in_flight -= 1
            if s["out"].ok:
                self.successful_sims += 1
        out: SimOutcome = s["out"]
        if not out.ok:
            return SimStatus(done=True, status="ERROR", error=out.error)
        aid = s.setdefault("alpha_id", "fake_" + content_hash({"e": s["expr"], "s": s["settings"]}, 12))
        self._alphas[aid] = out
        self._alpha_meta[aid] = {"expr": s["expr"], "settings": s["settings"]}
        return SimStatus(done=True, status="COMPLETE", alpha_id=aid)

    async def get_alpha(self, alpha_id: str) -> AlphaResult:
        out = self._alphas[alpha_id]
        return AlphaResult(alpha_id=alpha_id, train=out.train, test_sealed=out.test, checks=list(out.checks),
                           raw={"regular": {"code": self._alpha_meta[alpha_id]["expr"]},
                                "settings": self._alpha_meta[alpha_id]["settings"]})

    async def get_daily_pnl(self, alpha_id: str) -> list[float]:
        return [float(x) for x in self._alphas[alpha_id].daily_pnl_is]  # type: ignore[union-attr]

    async def get_checks(self, alpha_id: str) -> list[dict]:
        out = self._alphas[alpha_id]
        checks = list(out.checks)
        mine = out.daily_pnl_is
        worst, worst_id = -1.0, None
        for aid, pnl in self.submitted.items():
            if aid == alpha_id:
                continue
            c = float(np.corrcoef(mine[-1008:], pnl[-1008:])[0, 1])  # 4-year window [A]
            if c > worst:
                worst, worst_id = c, aid
        if worst_id is None:
            checks.append({"name": "SELF_CORRELATION", "result": "PASS", "limit": 0.7, "value": 0.0})
        else:
            other_sr = self._alphas[worst_id].train["sharpe"]
            ok = worst < self.cfg.limits.self_corr_max or out.train["sharpe"] >= self.cfg.limits.self_corr_sharpe_uplift * other_sr
            checks.append({"name": "SELF_CORRELATION", "result": "PASS" if ok else "FAIL", "limit": 0.7,
                           "value": round(worst, 4), "against": worst_id})
        return checks

    async def list_fields(self, region: str, delay: int, universe: str) -> list[dict]:
        return [f.model_dump() for f in self.catalog.fields.values()]

    async def list_operators(self) -> list[dict]:
        return [{"name": n} for n in self.catalog.operators]

    # --- submission is a separate capability (see qros.human.submit) -------------------
    async def _submit(self, alpha_id: str) -> dict:
        if alpha_id in self._alphas:  # a fresh process has no in-memory alphas; record anyway
            self.submitted[alpha_id] = self._alphas[alpha_id].daily_pnl_is  # type: ignore[assignment]
        return {"alpha_id": alpha_id, "status": "ACTIVE", "backend": "fake"}
