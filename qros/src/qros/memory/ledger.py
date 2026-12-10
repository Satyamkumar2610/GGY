"""Append-only research ledger (SQLite, WAL). Source of truth for everything the engine learns.

Invariants (tested):
  - every simulation attempt that reached the platform is a TRIAL, including failures and
    repair children; the multiple-testing counter is derived from this table and never reset
  - candidates are unique on h_sim (expression + settings): nothing is simulated twice
  - test-period (lock-box) metrics are stored sealed; `reveal_test` opens them once per
    candidate and records the look (holdout_looks)
  - daily PnL of every completed simulation is stored (data/pnl/<cand_id>.npy) because DSR /
    effective-N / PBO / self-correlation all need it
"""

from __future__ import annotations

import json
import sqlite3
from pathlib import Path
from typing import Any, Iterable

import numpy as np

from qros.core.ids import new_id, now_iso

SCHEMA = """
PRAGMA journal_mode=WAL;
CREATE TABLE IF NOT EXISTS events (event_id TEXT PRIMARY KEY, ts TEXT, actor TEXT, kind TEXT, entity_id TEXT, payload TEXT);
CREATE TABLE IF NOT EXISTS objectives (spec_id TEXT PRIMARY KEY, raw_text TEXT, spec TEXT, content_hash TEXT,
  approved_by TEXT, approved_at TEXT);
CREATE TABLE IF NOT EXISTS campaigns (campaign_id TEXT PRIMARY KEY, spec_id TEXT, autonomy INT, status TEXT,
  started_at TEXT, stopped_at TEXT, stop_reason TEXT, summary TEXT);
CREATE TABLE IF NOT EXISTS hypotheses (card_id TEXT PRIMARY KEY, card TEXT, origin TEXT, adopted_by TEXT, adopted_at TEXT);
CREATE TABLE IF NOT EXISTS families (family_id TEXT PRIMARY KEY, card_id TEXT, template_idx INT, h_shape TEXT,
  region TEXT, delay INT, trials INT DEFAULT 0, best_dsr REAL, pbo REAL, status TEXT DEFAULT 'active');
CREATE TABLE IF NOT EXISTS candidates (cand_id TEXT PRIMARY KEY, campaign_id TEXT, family_id TEXT, card_id TEXT,
  expression TEXT, canonical TEXT, h_sim TEXT UNIQUE, h_expr TEXT, h_skel TEXT, h_shape TEXT, h_abs TEXT,
  settings TEXT, complexity TEXT, tags TEXT, actor TEXT, depth INT DEFAULT 0, state TEXT, created_at TEXT);
CREATE INDEX IF NOT EXISTS ix_cand_state ON candidates(state);
CREATE INDEX IF NOT EXISTS ix_cand_family ON candidates(family_id);
CREATE TABLE IF NOT EXISTS lineage (child_id TEXT, parent_id TEXT, op TEXT, PRIMARY KEY(child_id, parent_id));
CREATE TABLE IF NOT EXISTS sim_jobs (job_id TEXT PRIMARY KEY, cand_id TEXT, idempotency_key TEXT UNIQUE, body TEXT,
  state TEXT CHECK (state IN ('queued','posting','submitted','done','error','unknown')),
  location TEXT, alpha_id TEXT, attempts INT DEFAULT 0, error TEXT, updated_at TEXT);
CREATE TABLE IF NOT EXISTS simulations (cand_id TEXT PRIMARY KEY, alpha_id TEXT, status TEXT, train TEXT,
  test_sealed TEXT, checks TEXT, error TEXT, region TEXT, delay INT, completed_at TEXT, has_pnl INT DEFAULT 0);
CREATE TABLE IF NOT EXISTS holdout_looks (cand_id TEXT PRIMARY KEY, looked_at TEXT, test TEXT);
CREATE TABLE IF NOT EXISTS gate_decisions (cand_id TEXT, stage TEXT, decision TEXT, decided_at TEXT, PRIMARY KEY(cand_id, stage));
CREATE TABLE IF NOT EXISTS diagnoses (diag_id TEXT PRIMARY KEY, cand_id TEXT, layer TEXT, code TEXT, evidence TEXT);
CREATE TABLE IF NOT EXISTS repairs (repair_id TEXT PRIMARY KEY, diag_id TEXT, code TEXT, action TEXT, parent_id TEXT,
  child_cand_id TEXT, success INT);
CREATE TABLE IF NOT EXISTS arm_posteriors (arm_key TEXT PRIMARY KEY, parent_key TEXT, s REAL, f REAL, updated_at TEXT);
CREATE TABLE IF NOT EXISTS repair_posteriors (code TEXT, action TEXT, s REAL, f REAL, PRIMARY KEY(code, action));
CREATE TABLE IF NOT EXISTS approvals (req_id TEXT PRIMARY KEY, kind TEXT, ref TEXT, payload TEXT, status TEXT,
  created_at TEXT, decided_by TEXT, decided_at TEXT);
CREATE TABLE IF NOT EXISTS submissions (alpha_id TEXT PRIMARY KEY, cand_id TEXT, req_id TEXT, submitted_at TEXT, response TEXT);
"""


class Ledger:
    def __init__(self, path: str | Path = "qros.db", pnl_dir: str | Path | None = None):
        self.path = Path(path)
        self.pnl_dir = Path(pnl_dir) if pnl_dir else self.path.parent / "data" / "pnl"
        self.pnl_dir.mkdir(parents=True, exist_ok=True)
        self.db = sqlite3.connect(self.path, isolation_level=None)  # autocommit; explicit tx where needed
        self.db.row_factory = sqlite3.Row
        self.db.executescript(SCHEMA)

    # ------------------------------------------------------------------ generic
    def event(self, kind: str, entity_id: str, payload: Any = None, actor: str = "rule") -> None:
        self.db.execute("INSERT INTO events VALUES (?,?,?,?,?,?)",
                        (new_id("ev"), now_iso(), actor, kind, entity_id, json.dumps(payload, default=str)))

    def q(self, sql: str, *args: Any) -> list[sqlite3.Row]:
        return self.db.execute(sql, args).fetchall()

    def one(self, sql: str, *args: Any) -> sqlite3.Row | None:
        return self.db.execute(sql, args).fetchone()

    # ------------------------------------------------------------------ hypotheses / families
    def upsert_card(self, card_id: str, card: dict, origin: str, adopted_by: str | None, adopted_at: str | None) -> None:
        self.db.execute(
            "INSERT INTO hypotheses VALUES (?,?,?,?,?) ON CONFLICT(card_id) DO UPDATE SET card=excluded.card, "
            "origin=excluded.origin, adopted_by=COALESCE(excluded.adopted_by, hypotheses.adopted_by), "
            "adopted_at=COALESCE(excluded.adopted_at, hypotheses.adopted_at)",
            (card_id, json.dumps(card), origin, adopted_by, adopted_at))

    def ensure_family(self, family_id: str, card_id: str, template_idx: int, h_shape: str, region: str, delay: int) -> None:
        self.db.execute("INSERT OR IGNORE INTO families (family_id, card_id, template_idx, h_shape, region, delay) "
                        "VALUES (?,?,?,?,?,?)", (family_id, card_id, template_idx, h_shape, region, delay))

    def family(self, family_id: str) -> sqlite3.Row | None:
        return self.one("SELECT * FROM families WHERE family_id=?", family_id)

    def set_family(self, family_id: str, **cols: Any) -> None:
        sets = ", ".join(f"{k}=?" for k in cols)
        self.db.execute(f"UPDATE families SET {sets} WHERE family_id=?", (*cols.values(), family_id))

    # ------------------------------------------------------------------ candidates
    def seen(self, h_sim: str) -> bool:
        return self.one("SELECT 1 FROM candidates WHERE h_sim=?", h_sim) is not None

    def add_candidate(self, row: dict) -> bool:
        cols = ",".join(row)
        try:
            self.db.execute(f"INSERT INTO candidates ({cols}) VALUES ({','.join('?' * len(row))})",
                            tuple(json.dumps(v) if isinstance(v, (dict, list)) else v for v in row.values()))
            return True
        except sqlite3.IntegrityError:
            return False

    def set_state(self, cand_id: str, state: str) -> None:
        self.db.execute("UPDATE candidates SET state=? WHERE cand_id=?", (state, cand_id))

    def candidate(self, cand_id: str) -> sqlite3.Row | None:
        return self.one("SELECT * FROM candidates WHERE cand_id=?", cand_id)

    def add_lineage(self, child: str, parent: str, op: str) -> None:
        self.db.execute("INSERT OR IGNORE INTO lineage VALUES (?,?,?)", (child, parent, op))

    # ------------------------------------------------------------------ results
    def record_result(self, cand_id: str, *, alpha_id: str | None, status: str, train: dict | None,
                      test_sealed: dict | None, checks: list | None, error: str | None,
                      region: str, delay: int, pnl: Iterable[float] | None) -> None:
        has_pnl = 0
        if pnl is not None:
            arr = np.asarray(list(pnl), dtype=float)
            if arr.size:
                np.save(self.pnl_dir / f"{cand_id}.npy", arr)
                has_pnl = 1
        self.db.execute(
            "INSERT OR REPLACE INTO simulations VALUES (?,?,?,?,?,?,?,?,?,?,?)",
            (cand_id, alpha_id, status, json.dumps(train), json.dumps(test_sealed), json.dumps(checks), error,
             region, delay, now_iso(), has_pnl))
        fam = self.one("SELECT family_id FROM candidates WHERE cand_id=?", cand_id)
        if fam:
            self.db.execute("UPDATE families SET trials = trials + 1 WHERE family_id=?", (fam["family_id"],))

    def update_checks(self, cand_id: str, checks: list) -> None:
        self.db.execute("UPDATE simulations SET checks=? WHERE cand_id=?", (json.dumps(checks), cand_id))

    def result(self, cand_id: str) -> dict | None:
        r = self.one("SELECT * FROM simulations WHERE cand_id=?", cand_id)
        if r is None:
            return None
        d = dict(r)
        d["train"] = json.loads(d["train"]) if d["train"] else None
        d["checks"] = json.loads(d["checks"]) if d["checks"] else []
        d.pop("test_sealed")  # sealed: only reveal_test() may read it
        return d

    def pnl(self, cand_id: str) -> np.ndarray | None:
        p = self.pnl_dir / f"{cand_id}.npy"
        return np.load(p) if p.exists() else None

    def reveal_test(self, cand_id: str) -> dict | None:
        """Lock-box access: the FIRST call returns the sealed test metrics and records the look.
        Later calls return the same recorded value (no new information leaks)."""
        prior = self.one("SELECT test FROM holdout_looks WHERE cand_id=?", cand_id)
        if prior:
            return json.loads(prior["test"])
        r = self.one("SELECT test_sealed FROM simulations WHERE cand_id=?", cand_id)
        if r is None or not r["test_sealed"]:
            return None
        self.db.execute("INSERT INTO holdout_looks VALUES (?,?,?)", (cand_id, now_iso(), r["test_sealed"]))
        self.event("holdout.look", cand_id, actor="gatekeeper")
        return json.loads(r["test_sealed"])

    # ------------------------------------------------------------------ multiple-testing inputs
    def trials(self, region: str | None = None, delay: int | None = None) -> list[sqlite3.Row]:
        # a TRIAL is a completed simulation: it produced a PnL the researcher could select on.
        # Platform validation errors carry no PnL information and are tracked separately.
        sql = "SELECT * FROM simulations WHERE status='COMPLETE'"
        args: list[Any] = []
        if region is not None:
            sql += " AND region=?"
            args.append(region)
        if delay is not None:
            sql += " AND delay=?"
            args.append(delay)
        return self.q(sql, *args)

    def trial_pnl_matrix(self, region: str, delay: int, max_cols: int = 2000) -> tuple[list[str], np.ndarray | None]:
        rows = [r for r in self.trials(region, delay) if r["has_pnl"]][-max_cols:]
        series = [(r["cand_id"], self.pnl(r["cand_id"])) for r in rows]
        series = [(c, p) for c, p in series if p is not None]
        if not series:
            return [], None
        n = min(len(p) for _, p in series)
        return [c for c, _ in series], np.column_stack([p[-n:] for _, p in series])

    # ------------------------------------------------------------------ approvals / human
    def request_approval(self, kind: str, ref: str, payload: dict) -> str:
        existing = self.one("SELECT req_id FROM approvals WHERE kind=? AND ref=? AND status='pending'", kind, ref)
        if existing:
            return existing["req_id"]
        rid = new_id("req")
        self.db.execute("INSERT INTO approvals VALUES (?,?,?,?,?,?,?,?)",
                        (rid, kind, ref, json.dumps(payload, default=str), "pending", now_iso(), None, None))
        self.event("approval.requested", rid, {"kind": kind, "ref": ref})
        return rid

    def decide_approval(self, req_id: str, status: str, by: str) -> None:
        self.db.execute("UPDATE approvals SET status=?, decided_by=?, decided_at=? WHERE req_id=?",
                        (status, by, now_iso(), req_id))
        self.event("approval.decided", req_id, {"status": status}, actor=f"human:{by}")
