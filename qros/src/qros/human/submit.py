"""The ONLY code path that can submit an alpha. Requirements, all enforced here:
  1. a pending `submit_alpha` approval request for the candidate (created by the validation gate)
  2. the human types the platform alpha id to confirm (no flags, no config can skip this)
  3. daily cap of 4 regular alphas per day [A]
The live submit endpoint (POST /alphas/{id}/submit) is taken from WorldQuant's consultant
library [A via ace_lib]; verify with a recorded fixture before first use.
"""

from __future__ import annotations

import asyncio
import datetime as dt
import json

from qros.core.errors import PolicyViolation
from qros.core.ids import now_iso
from qros.memory.ledger import Ledger

DAILY_SUBMIT_CAP = 4  # [A]


def submissions_today(ledger: Ledger) -> int:
    today = dt.datetime.now(dt.timezone.utc).date().isoformat()
    r = ledger.one("SELECT COUNT(*) n FROM submissions WHERE substr(submitted_at,1,10)=?", today)
    return int(r["n"]) if r else 0


def submit_candidate(ledger: Ledger, port, cand_id: str, typed_confirmation: str, by: str) -> dict:
    req = ledger.one("SELECT * FROM approvals WHERE kind='submit_alpha' AND ref=? AND status='pending'", cand_id)
    if req is None:
        raise PolicyViolation(f"no pending submit approval for {cand_id} (only validated finalists can be submitted)")
    res = ledger.result(cand_id)
    alpha_id = res and res.get("alpha_id")
    if not alpha_id:
        raise PolicyViolation("candidate has no platform alpha id")
    if typed_confirmation.strip() != alpha_id:
        raise PolicyViolation("confirmation text does not match the alpha id; nothing submitted")
    if submissions_today(ledger) >= DAILY_SUBMIT_CAP:
        raise PolicyViolation(f"daily submission cap ({DAILY_SUBMIT_CAP}) reached [A]")

    if getattr(port, "name", "") == "fake":
        response = asyncio.run(port._submit(alpha_id))
    else:
        response = asyncio.run(_live_submit(port, alpha_id))
    ledger.decide_approval(req["req_id"], "approved", by)
    ledger.db.execute("INSERT INTO submissions VALUES (?,?,?,?,?)",
                      (alpha_id, cand_id, req["req_id"], now_iso(), json.dumps(response, default=str)))
    ledger.set_state(cand_id, "submitted")
    ledger.event("alpha.submitted", cand_id, {"alpha_id": alpha_id}, actor=f"human:{by}")
    return response


async def _live_submit(port, alpha_id: str) -> dict:
    r = await port._request("POST", f"/alphas/{alpha_id}/submit", write=True)  # VERIFY with fixture
    return {"status_code": r.status_code, "body": (r.json() if r.content else None)}
