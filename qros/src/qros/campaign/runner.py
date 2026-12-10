"""Campaign orchestrator: a deterministic loop (no LLM in control).

    plan:     objective + adopted cards + catalog -> families of compiled, deduped candidates
    loop:     allocator picks families -> broker simulates -> ledger records the TRIAL ->
              search gate -> (pass: promising) | (fail: diagnose -> learned repair -> child)
              -> allocator/repair posteriors update -> stopping rules
    validate: finalists: DSR with the final trial count, family PBO, plateau, stability,
              orthogonality -> single lock-box look + alpha-investing -> human inbox
The engine NEVER submits. It produces approval requests with dossiers.
"""

from __future__ import annotations

import asyncio
import json
from collections import Counter, defaultdict
from dataclasses import dataclass, field

from qros.catalog.model import Catalog
from qros.config import EngineConfig
from qros.core.errors import ExpressionError
from qros.core.ids import new_id, now_iso
from qros.diagnose.repairs import RepairPolicy, apply_repair
from qros.diagnose.taxonomy import diagnose
from qros.evaluate import stats
from qros.evaluate.gate import Gate
from qros.execution.broker import Broker, BrokerPaused, JobResult
from qros.generate.fill import Candidate, FillReport, compile_candidate, fill_template
from qros.hypotheses.cards import HypothesisCard
from qros.ir.printer import to_str
from qros.memory.ledger import Ledger
from qros.objective.spec import ObjectiveSpec, validate
from qros.plan.allocator import Allocator
from qros.platform.port import BrainPort
from qros.policy.guard import Guard


@dataclass
class CampaignReport:
    campaign_id: str
    sims_used: int = 0
    candidates_planned: int = 0
    duplicates_skipped: int = 0
    compile_errors: int = 0
    search_passes: int = 0
    finalists: list[str] = field(default_factory=list)
    watchlist: list[str] = field(default_factory=list)
    rejected_validation: dict[str, list[str]] = field(default_factory=dict)
    failure_codes: Counter = field(default_factory=Counter)
    repairs_tried: int = 0
    repairs_succeeded: int = 0
    per_card: dict[str, dict[str, int]] = field(default_factory=lambda: defaultdict(lambda: Counter()))
    stop_reason: str = ""
    n_eff: float = 0.0
    m_total: int = 0
    paused: str | None = None

    def to_dict(self) -> dict:
        return {
            "campaign_id": self.campaign_id, "sims_used": self.sims_used, "candidates_planned": self.candidates_planned,
            "duplicates_skipped": self.duplicates_skipped, "compile_errors": self.compile_errors,
            "search_passes": self.search_passes, "finalists": self.finalists, "watchlist": self.watchlist,
            "rejected_validation": self.rejected_validation, "failure_codes": dict(self.failure_codes),
            "repairs_tried": self.repairs_tried, "repairs_succeeded": self.repairs_succeeded,
            "per_card": {k: dict(v) for k, v in self.per_card.items()}, "stop_reason": self.stop_reason,
            "m_total_trials": self.m_total, "n_eff": round(self.n_eff, 1), "paused": self.paused,
        }


class Campaign:
    def __init__(self, spec: ObjectiveSpec, cards: list[HypothesisCard], port: BrainPort, ledger: Ledger,
                 cfg: EngineConfig, catalog: Catalog, seed: int = 0, batch_size: int | None = None):
        self.spec, self.cards, self.port, self.ledger, self.cfg, self.catalog = spec, cards, port, ledger, cfg, catalog
        self.guard = Guard(cfg)
        self.gate = Gate(ledger, cfg, hard_limits=spec.hard_limits())
        self.allocator = Allocator(ledger, cfg.allocation, seed=seed)
        self.repairs = RepairPolicy(ledger)
        self.region, self.delay, self.universe = spec.region.value, spec.delay.value, spec.universe.value
        self.campaign_id = new_id("cmp")
        self.report = CampaignReport(self.campaign_id)
        self.batch_size = batch_size or max(2, cfg.platform.slots_initial * 2)
        self._best: dict[str, float] = {}
        self._stall: Counter = Counter()
        self._pending_repairs: dict[str, tuple[str, str, str]] = {}  # child -> (parent, code, action)
        self._cards = {c.card_id: c for c in cards}

    # ------------------------------------------------------------------ plan
    def plan(self) -> CampaignReport:
        issues = [i for i in validate(self.spec, self.catalog) if i.severity == "error"]
        if issues:
            raise ValueError("objective is not feasible: " + "; ".join(i.message for i in issues))
        self.guard.allow_generator("human_template")
        self.guard.allow_auto_simulation()
        self.ledger.db.execute("INSERT OR IGNORE INTO objectives VALUES (?,?,?,?,?,?)",
                               (self.spec.content_hash, self.spec.raw_text, self.spec.model_dump_json(),
                                self.spec.content_hash, None, None))
        self.ledger.db.execute("INSERT INTO campaigns VALUES (?,?,?,?,?,?,?,?)",
                               (self.campaign_id, self.spec.content_hash, self.guard.level, "running", now_iso(),
                                None, None, None))
        fill = FillReport()
        wanted = set(self.spec.categories.value)
        for card in self.cards:
            self.guard.allow_card(card)
            if wanted and not (wanted & set(card.data_categories)):
                continue
            if card.regions and self.region not in card.regions:
                continue
            self.ledger.upsert_card(card.card_id, card.model_dump(mode="json"), card.origin, card.adopted_by, card.adopted_at)
            for t_idx, tpl in enumerate(card.templates):
                for cand in fill_template(card, t_idx, tpl, catalog=self.catalog, cfg=self.cfg, region=self.region,
                                          universe=self.universe, delay=self.delay, report=fill):
                    self._store(cand)
        self.report.compile_errors += len(fill.compile_errors)
        for e in fill.compile_errors:
            self.ledger.event("compile.error", self.campaign_id, e)
        return self.report

    def _store(self, cand: Candidate, parent: tuple[str, str, str] | None = None) -> bool:
        self.ledger.ensure_family(cand.family_id, cand.card_id or "", 0, cand.compiled.fp.h_shape, self.region, self.delay)
        ok = self.ledger.add_candidate({
            "cand_id": cand.cand_id, "campaign_id": self.campaign_id, "family_id": cand.family_id,
            "card_id": cand.card_id, "expression": cand.compiled.source, "canonical": cand.compiled.canonical,
            "h_sim": cand.h_sim, "h_expr": cand.compiled.fp.h_expr, "h_skel": cand.compiled.fp.h_skel,
            "h_shape": cand.compiled.fp.h_shape, "h_abs": cand.compiled.fp.h_abs, "settings": cand.settings,
            "complexity": cand.compiled.complexity,
            "tags": {"categories": cand.compiled.categories, "warnings": cand.compiled.warnings},
            "actor": cand.actor, "depth": cand.depth, "state": "pending", "created_at": now_iso(),
        })
        if not ok:
            self.report.duplicates_skipped += 1
            return False
        self.report.candidates_planned += 1
        if parent:
            self.ledger.add_lineage(cand.cand_id, parent[0], f"repair:{parent[1]}:{parent[2]}")
        return True

    # ------------------------------------------------------------------ loop
    def run(self) -> CampaignReport:
        try:
            asyncio.run(self._run())
        except BrokerPaused as p:
            self.report.paused = p.reason
            self.report.stop_reason = "paused"
        if not self.report.paused:
            self._validate_finalists()
        m_total, n_eff, _ = self.gate.trial_stats(self.region, self.delay, force=True)
        self.report.m_total, self.report.n_eff = m_total, n_eff
        self.ledger.db.execute("UPDATE campaigns SET status=?, stopped_at=?, stop_reason=?, summary=? WHERE campaign_id=?",
                               ("paused" if self.report.paused else "done", now_iso(), self.report.stop_reason,
                                json.dumps(self.report.to_dict()), self.campaign_id))
        return self.report

    def _families_with_pending(self) -> dict[str, str]:
        rows = self.ledger.q(
            "SELECT DISTINCT c.family_id, f.card_id FROM candidates c JOIN families f USING(family_id) "
            "WHERE c.state='pending' AND f.status='active' AND f.region=? AND f.delay=? ORDER BY c.family_id",
            self.region, self.delay)
        cards = set(self._cards)
        return {r["family_id"]: r["card_id"] for r in rows if r["card_id"] in cards}

    def _next_in_family(self, family_id: str) -> dict | None:
        r = self.ledger.one("SELECT * FROM candidates WHERE family_id=? AND state='pending' "
                            "ORDER BY depth DESC, rowid LIMIT 1", family_id)  # repairs first, then generation (priority) order
        return dict(r) if r else None

    async def _run(self) -> None:
        broker = Broker(self.ledger, self.port, slots=self.cfg.platform.slots_initial, slots_max=self.cfg.platform.slots_max,
                        poll_floor_s=self.cfg.platform.poll_floor_s, poll_cap_s=self.cfg.platform.poll_cap_s)
        budget = min(self.spec.budget.sims_total, self.cfg.platform.daily_sim_cap)
        while True:
            if self.report.sims_used >= budget:
                self.report.stop_reason = "budget exhausted"
                break
            arms = self._families_with_pending()
            if not arms:
                self.report.stop_reason = "no pending candidates (all families done, stalled or exhausted)"
                break
            n = min(self.batch_size, budget - self.report.sims_used)
            queued = 0
            for fam in self.allocator.pick(arms, n):
                cand = self._next_in_family(fam)
                if cand is None:
                    continue
                self.ledger.set_state(cand["cand_id"], "queued")
                body = {"type": "REGULAR", "settings": json.loads(cand["settings"]), "regular": cand["canonical"]}
                broker.enqueue(cand["cand_id"], body, cand["h_sim"])
                queued += 1
            if not queued:
                self.report.stop_reason = "allocator found nothing to queue"
                break
            await broker.run(self._on_done)

    # ------------------------------------------------------------------ results
    def _on_done(self, res: JobResult) -> None:
        cand = dict(self.ledger.candidate(res.cand_id))
        fam, card_id = cand["family_id"], cand["card_id"]
        self.report.sims_used += 1
        if res.ok and res.alpha:
            self.ledger.record_result(res.cand_id, alpha_id=res.alpha.alpha_id, status="COMPLETE", train=res.alpha.train,
                                      test_sealed=res.alpha.test_sealed, checks=res.checks or res.alpha.checks, error=None,
                                      region=self.region, delay=self.delay, pnl=res.pnl)
        else:
            self.ledger.record_result(res.cand_id, alpha_id=None, status="ERROR", train=None, test_sealed=None,
                                      checks=None, error=res.error, region=self.region, delay=self.delay, pnl=None)
        decision = self.gate.search(res.cand_id, self.region, self.delay)
        self.allocator.update(fam, card_id, 1.0 if decision.passed else 0.0)
        self.report.per_card[card_id]["sims"] += 1
        result = self.ledger.result(res.cand_id) or {}
        train = result.get("train") or {}

        # learn from repair outcomes
        if res.cand_id in self._pending_repairs:
            parent, code, action = self._pending_repairs.pop(res.cand_id)
            success = decision.passed or (code not in decision.failing_checks and res.ok)
            self.repairs.update(code, action, success)
            self.ledger.db.execute("UPDATE repairs SET success=? WHERE child_cand_id=?", (int(success), res.cand_id))
            self.report.repairs_succeeded += int(success)

        score = float(train.get("fitness") or -9)
        if score > self._best.get(fam, -9) + 1e-9:
            self._best[fam] = score
            self._stall[fam] = 0
        else:
            self._stall[fam] += 1

        if decision.passed:
            self.ledger.set_state(res.cand_id, "promising")
            self.report.search_passes += 1
            self.report.per_card[card_id]["search_pass"] += 1
        else:
            dsr_failed = any(r.startswith("DSR") for r in decision.reasons)
            diag = diagnose(result.get("status", "ERROR"), result.get("error"), train, decision.failing_checks,
                            dsr_failed, self.cfg.brain_checks.sharpe_min, self.cfg.stopping.weak_signal_abs_sharpe)
            self.report.failure_codes[diag.code] += 1
            self.ledger.db.execute("INSERT INTO diagnoses VALUES (?,?,?,?,?)",
                                   (new_id("dg"), res.cand_id, diag.layer, diag.code,
                                    json.dumps({"all": diag.all_codes, **diag.evidence})))
            self.ledger.set_state(res.cand_id, f"rejected:{diag.code}")
            if not diag.terminal and cand["depth"] < self.cfg.stopping.lineage_depth_max:
                self._try_repair(cand, diag.code)
        self._apply_family_stopping(fam)

    def _try_repair(self, cand: dict, code: str) -> None:
        from qros.ir.parser import parse

        self.guard.allow_generator("repair_rule")
        tree = parse(cand["canonical"])
        settings = json.loads(cand["settings"])
        for action in self.repairs.rank(code):
            out = apply_repair(action, tree, settings, self.cfg.search.decay_grid)
            if out is None:
                continue
            try:
                child = compile_candidate(to_str(out.tree), out.settings, catalog=self.catalog, cfg=self.cfg,
                                          family_id=cand["family_id"], card_id=cand["card_id"], actor="repair_rule",
                                          depth=cand["depth"] + 1, priority=0)
            except ExpressionError:
                continue
            if self.ledger.seen(child.h_sim):
                continue
            if self._store(child, parent=(cand["cand_id"], code, action)):
                self._pending_repairs[child.cand_id] = (cand["cand_id"], code, action)
                self.ledger.db.execute("INSERT INTO repairs VALUES (?,?,?,?,?,?,?)",
                                       (new_id("rp"), None, code, action, cand["cand_id"], child.cand_id, None))
                self.report.repairs_tried += 1
                return

    def _apply_family_stopping(self, fam: str) -> None:
        f = self.ledger.family(fam)
        if f is None or f["status"] != "active":
            return
        if f["trials"] >= self.cfg.stopping.family_trials_max:
            self.ledger.set_family(fam, status="exhausted")
        elif self._stall[fam] >= self.cfg.stopping.family_stall_results:
            self.ledger.set_family(fam, status="stalled")

    # ------------------------------------------------------------------ validation
    def _validate_finalists(self) -> None:
        rows = self.ledger.q("SELECT c.cand_id, c.family_id, c.card_id FROM candidates c JOIN gate_decisions g "
                             "ON g.cand_id=c.cand_id AND g.stage='search' WHERE c.state='promising' AND c.campaign_id=?",
                             self.campaign_id)
        scored = []
        for r in rows:
            d = json.loads(self.ledger.one("SELECT decision FROM gate_decisions WHERE cand_id=? AND stage='search'",
                                           r["cand_id"])["decision"])
            scored.append((d["metrics"].get("dsr", 0), dict(r)))
        scored.sort(key=lambda x: -x[0])
        pool = {}
        for s in self.ledger.q("SELECT cand_id FROM candidates WHERE state IN ('finalist','submitted')"):
            p = self.ledger.pnl(s["cand_id"])
            if p is not None:
                pool[s["cand_id"]] = p
        wl_pool: dict = {}
        for _, r in scored:
            v = self.gate.validation(r["cand_id"], self.region, self.delay, pool)
            if not v.passed:
                only_dsr = all(x.startswith("DSR") for x in v.reasons)
                pnl = self.ledger.pnl(r["cand_id"])
                dup_c, dup_of = stats.max_corr(pnl, wl_pool) if pnl is not None else (0.0, None)
                if dup_of is not None and dup_c > self.cfg.gates.validation.pool_corr_max:
                    v.reasons.append(f"near-copy of watchlist entry {dup_of} (corr {dup_c:.2f})")
                    only_dsr = False
                if only_dsr and v.metrics.get("dsr", 0) >= self.cfg.gates.validation.watchlist_dsr_min:
                    wl_pool[r["cand_id"]] = pnl
                    # near-miss: everything passed except deflation. More evidence (longer IS, fewer
                    # trials) could promote it; lowering the bar may not. Never queued for submission.
                    self.ledger.set_state(r["cand_id"], "watchlist")
                    self.report.watchlist.append(r["cand_id"])
                else:
                    self.ledger.set_state(r["cand_id"], "rejected_validation")
                self.report.rejected_validation[r["cand_id"]] = v.reasons
                continue
            h = self.gate.holdout(r["cand_id"])
            if not h.passed:
                self.ledger.set_state(r["cand_id"], "rejected_holdout")
                self.report.rejected_validation[r["cand_id"]] = h.reasons
                continue
            self.ledger.set_state(r["cand_id"], "finalist")
            pool[r["cand_id"]] = self.ledger.pnl(r["cand_id"])
            self.allocator.saturated.add(r["family_id"])
            self.report.finalists.append(r["cand_id"])
            self.report.per_card[r["card_id"]]["finalists"] += 1
            self.ledger.request_approval("submit_alpha", r["cand_id"], {"validation": v.metrics, "holdout": h.metrics})
