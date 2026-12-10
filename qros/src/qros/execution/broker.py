r"""Durable simulation broker.

Job state machine (persisted in sim_jobs BEFORE each network step):
    queued -> posting -> submitted(location saved) -> done | error
                    \-> unknown   (POST outcome ambiguous: NEVER re-POST; reconcile)

Crash/restart semantics (tested in tests/test_broker.py):
  - jobs in `submitted` resume POLLING their saved Location: zero duplicate POSTs
  - jobs in `posting` at startup become `unknown` (we cannot know whether the POST landed)
  - a 429 concurrency rejection means the POST was refused -> safe to re-queue; the broker
    shrinks its slot estimate (AIMD) because the limit is account-wide, not per process
  - PersonaRequired / DailyQuotaExhausted pause the broker and raise an approval request

TODO(phase 1, live): reconcile `unknown` jobs by listing recent alphas and matching the
expression + settings; batch 2..10 jobs into one multi-simulation POST when the account has
MULTI_SIMULATION permission [A].
"""

from __future__ import annotations

import asyncio
import json
from dataclasses import dataclass
from typing import Awaitable, Callable

from qros.core.errors import (
    AmbiguousWrite,
    ConcurrencyLimited,
    DailyQuotaExhausted,
    PersonaRequired,
    PlatformError,
    SimulationValidationFailed,
)
from qros.core.ids import new_id, now_iso
from qros.memory.ledger import Ledger
from qros.platform.port import AlphaResult, BrainPort, SimHandle


@dataclass
class JobResult:
    job_id: str
    cand_id: str
    ok: bool
    alpha: AlphaResult | None = None
    pnl: list[float] | None = None
    checks: list[dict] | None = None
    error: str | None = None
    layer: str | None = None  # expression | platform | infrastructure


class BrokerPaused(Exception):
    def __init__(self, reason: str, approval_id: str | None = None):
        super().__init__(reason)
        self.reason = reason
        self.approval_id = approval_id


class Broker:
    def __init__(self, ledger: Ledger, port: BrainPort, slots: int = 2, slots_max: int = 8,
                 poll_floor_s: float = 0.0, poll_cap_s: float = 120.0, fetch_checks: bool = True):
        self.ledger = ledger
        self.port = port
        self.slots = slots
        self.slots_max = slots_max
        self.poll_floor_s = poll_floor_s
        self.poll_cap_s = poll_cap_s
        self.fetch_checks = fetch_checks
        self.paused: BrokerPaused | None = None
        self._recover()

    # ------------------------------------------------------------------ persistence
    def _recover(self) -> None:
        for r in self.ledger.q("SELECT job_id FROM sim_jobs WHERE state='posting'"):
            self._set(r["job_id"], "unknown", error="process stopped mid-POST; outcome unknown (reconcile, do not re-POST)")
            self.ledger.event("job.ambiguous", r["job_id"])

    def _set(self, job_id: str, state: str, **cols: object) -> None:
        sets = ", ".join(["state=?", "updated_at=?"] + [f"{k}=?" for k in cols])
        self.ledger.db.execute(f"UPDATE sim_jobs SET {sets} WHERE job_id=?", (state, now_iso(), *cols.values(), job_id))

    def enqueue(self, cand_id: str, body: dict, idempotency_key: str) -> str | None:
        jid = new_id("job")
        cur = self.ledger.db.execute(
            "INSERT OR IGNORE INTO sim_jobs (job_id, cand_id, idempotency_key, body, state, updated_at) VALUES (?,?,?,?,?,?)",
            (jid, cand_id, idempotency_key, json.dumps(body), "queued", now_iso()))
        return jid if cur.rowcount else None

    def pending(self) -> int:
        r = self.ledger.one("SELECT COUNT(*) n FROM sim_jobs WHERE state IN ('queued','submitted')")
        return int(r["n"]) if r else 0

    def _claim_next(self) -> dict | None:
        r = self.ledger.one("SELECT * FROM sim_jobs WHERE state='queued' ORDER BY rowid LIMIT 1")
        if not r:
            return None
        cur = self.ledger.db.execute("UPDATE sim_jobs SET state='posting', attempts=attempts+1, updated_at=? "
                                     "WHERE job_id=? AND state='queued'", (now_iso(), r["job_id"]))
        return dict(r) if cur.rowcount else None

    # ------------------------------------------------------------------ execution
    async def run(self, on_done: Callable[[JobResult], Awaitable[None] | None], max_new_posts: int | None = None) -> int:
        """Drain the queue (and resume any submitted jobs). Returns the number of jobs finished.
        Raises BrokerPaused if a human or the quota must intervene."""
        if self.paused:
            raise self.paused
        finished = 0
        posts = 0
        resume = [dict(r) for r in self.ledger.q("SELECT * FROM sim_jobs WHERE state='submitted' ORDER BY rowid")]
        active: set[asyncio.Task] = set()

        async def finish(res: JobResult) -> None:
            nonlocal finished
            finished += 1
            out = on_done(res)
            if asyncio.iscoroutine(out):
                await out

        async def poll_job(job: dict) -> None:
            await finish(await self._poll_until_done(job))

        def reap() -> None:
            done = {t for t in active if t.done()}
            for t in done:
                if t.exception():
                    raise t.exception()  # type: ignore[misc]
            active.difference_update(done)

        for job in resume:  # resumed jobs poll their saved Location; they are never re-POSTed
            active.add(asyncio.create_task(poll_job(job)))

        while not self.paused:
            reap()
            if len(active) >= self.slots:  # respect the adaptive slot estimate
                await asyncio.wait(active, return_when=asyncio.FIRST_COMPLETED)
                continue
            if max_new_posts is not None and posts >= max_new_posts:
                break
            job = self._claim_next()
            if job is None:
                break
            try:
                handle = await self.port.create_simulation(json.loads(job["body"]))
            except ConcurrencyLimited:
                self._set(job["job_id"], "queued")
                self.slots = max(1, self.slots - 1)  # multiplicative decrease (AIMD)
                self.ledger.event("broker.slots_decrease", job["job_id"], {"slots": self.slots})
                if active:
                    await asyncio.wait(active, return_when=asyncio.FIRST_COMPLETED)
                else:
                    await asyncio.sleep(self.poll_floor_s)
                continue
            except PersonaRequired as e:
                self._set(job["job_id"], "queued")  # POST was refused, safe to re-queue
                rid = self.ledger.request_approval("persona_reauth", e.location, {"location": e.location})
                self.paused = BrokerPaused(f"Persona re-authentication required: {e.location}", rid)
                break
            except DailyQuotaExhausted as e:
                self._set(job["job_id"], "queued")
                self.paused = BrokerPaused(f"daily quota exhausted (reset in {e.reset_s}s)")
                break
            except SimulationValidationFailed as e:
                self._set(job["job_id"], "error", error=str(e.detail))
                await finish(JobResult(job["job_id"], job["cand_id"], ok=False, error=str(e.detail), layer="platform"))
                continue
            except AmbiguousWrite as e:
                self._set(job["job_id"], "unknown", error=str(e))
                self.ledger.event("job.ambiguous", job["job_id"], str(e))
                continue
            posts += 1
            self._set(job["job_id"], "submitted", location=handle.location)  # persist BEFORE polling
            job["location"] = handle.location
            if self.slots < self.slots_max and posts % 10 == 0:
                self.slots += 1  # additive increase
            active.add(asyncio.create_task(poll_job(job)))

        if active:
            await asyncio.gather(*active, return_exceptions=False)
        if self.paused:
            raise self.paused
        return finished

    async def _poll_until_done(self, job: dict) -> JobResult:
        handle = SimHandle(location=job["location"])
        jid, cid = job["job_id"], job["cand_id"]
        while True:
            try:
                st = await self.port.poll(handle)
            except PlatformError as e:  # transient GET failure: retry with backoff, job stays 'submitted'
                await asyncio.sleep(max(self.poll_floor_s, 1.0))
                self.ledger.event("job.poll_error", jid, str(e))
                continue
            if not st.done:
                await asyncio.sleep(min(self.poll_cap_s, max(self.poll_floor_s, st.retry_after)))
                continue
            if st.status in ("ERROR", "FAIL") or not st.alpha_id:
                self._set(jid, "error", error=st.error or st.status)
                return JobResult(jid, cid, ok=False, error=st.error or str(st.status), layer="platform")
            alpha = await self.port.get_alpha(st.alpha_id)
            pnl = await self.port.get_daily_pnl(st.alpha_id)
            checks = await self.port.get_checks(st.alpha_id) if self.fetch_checks else alpha.checks
            self._set(jid, "done", alpha_id=st.alpha_id)
            return JobResult(jid, cid, ok=True, alpha=alpha, pnl=pnl, checks=checks)
