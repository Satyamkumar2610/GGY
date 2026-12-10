"""Live BRAIN REST client.

STATUS: written against the documented request pattern [A] and community-observed behaviour [B]
(research notes brain_platform.md / brain_community_tooling.md). It has NOT been run against a
live account from this repository. Before relying on it (roadmap phase 0/1):
  1. run `qros verify-platform` and save recorded responses as fixtures under tests/contract/
  2. confirm: /data-fields query params + pagination, recordset format (daily vs cumulative pnl),
     how `testPeriod` appears in the alpha payload, the /check response shape
  3. replace every `# VERIFY` below with what the fixtures show

Rules this client enforces (do not relax them):
  - never auto-retry a POST (ambiguous write -> reconcile instead)
  - persist the Location BEFORE polling (the broker does this)
  - a Persona 401 pauses everything until a human completes the browser step
  - honour Retry-After; classify every 429
Credentials come from the environment / OS keyring, never from config files.
"""

from __future__ import annotations

import asyncio
import os
from typing import Any

import httpx

from qros.core.errors import (
    AmbiguousWrite,
    ConcurrencyLimited,
    DailyQuotaExhausted,
    PersonaRequired,
    PlatformError,
    SimulationValidationFailed,
)
from qros.platform.port import AlphaResult, SimHandle, SimStatus

BASE_URL = "https://api.worldquantbrain.com"  # [A]


def _credentials() -> tuple[str, str]:
    user, pwd = os.environ.get("QROS_BRAIN_USER"), os.environ.get("QROS_BRAIN_PASSWORD")
    if user and pwd:
        return user, pwd
    try:  # optional dependency
        import keyring  # type: ignore

        user = user or os.environ.get("QROS_BRAIN_USER") or ""
        pwd = keyring.get_password("qros-brain", user) if user else None
        if user and pwd:
            return user, pwd
    except ImportError:
        pass
    raise PlatformError("set QROS_BRAIN_USER and QROS_BRAIN_PASSWORD (or store the password in keyring 'qros-brain')")


def _retry_after(r: httpx.Response, default: float = 5.0, cap: float = 120.0) -> float:
    try:
        return min(cap, max(0.0, float(r.headers.get("Retry-After", default))))
    except ValueError:
        return default


def _detail(r: httpx.Response) -> str:
    try:
        body = r.json()
    except ValueError:
        return r.text[:200]
    if isinstance(body, dict):
        return str(body.get("detail") or body.get("message") or body)
    return str(body)


class BrainHttp:
    name = "live"

    def __init__(self, base_url: str = BASE_URL, timeout: float = 60.0):
        self.base = base_url.rstrip("/")
        self.client = httpx.AsyncClient(timeout=timeout)
        self.rate_headers: dict[str, str] = {}

    async def aclose(self) -> None:
        await self.client.aclose()

    # ------------------------------------------------------------------ transport
    async def _request(self, method: str, url: str, *, write: bool, _retried: bool = False, **kw: Any) -> httpx.Response:
        full = url if url.startswith("http") else f"{self.base}{url}"
        try:
            r = await self.client.request(method, full, **kw)
        except (httpx.TransportError, httpx.TimeoutException) as e:
            if write:
                raise AmbiguousWrite(full) from e
            raise PlatformError(f"transport error on {method} {full}: {e}") from e
        self.rate_headers.update({k: v for k, v in r.headers.items() if k.lower().startswith("x-ratelimit")})  # [A]
        if r.status_code == 401:
            if r.headers.get("WWW-Authenticate", "").lower().startswith("persona"):  # [A]
                raise PersonaRequired(r.headers.get("Location", ""))
            if write or _retried:
                raise AmbiguousWrite(full) if write else PlatformError("authentication failed")
            await self.authenticate()
            return await self._request(method, url, write=False, _retried=True, **kw)
        if r.status_code == 429:
            detail = _detail(r)
            if "CONCURRENT_SIMULATION_LIMIT" in detail:  # [B]
                raise ConcurrencyLimited(detail)
            if "DAILY" in detail.upper():  # VERIFY exact code on your account
                raise DailyQuotaExhausted(float(r.headers.get("X-Ratelimit-Reset", 0) or 0) or None)
            await asyncio.sleep(_retry_after(r, 5.0, 90.0))
            if write:
                raise AmbiguousWrite(full)  # throttled POST: the broker re-queues after reconciling
            return await self._request(method, url, write=False, _retried=_retried, **kw)
        if r.status_code >= 500 and not write:
            raise PlatformError(f"{r.status_code} on {method} {full}")
        return r

    # ------------------------------------------------------------------ API
    async def authenticate(self) -> None:
        user, pwd = _credentials()
        r = await self.client.post(f"{self.base}/authentication", auth=(user, pwd))  # [A] basic auth -> JWT cookie
        if r.status_code == 401 and r.headers.get("WWW-Authenticate", "").lower().startswith("persona"):
            raise PersonaRequired(r.headers.get("Location", ""))
        if r.status_code not in (200, 201):
            raise PlatformError(f"authentication failed: {r.status_code} {_detail(r)}")

    async def create_simulation(self, body) -> SimHandle:
        r = await self._request("POST", "/simulations", write=True, json=body)
        if r.status_code == 400:
            raise SimulationValidationFailed(r.json() if r.content else r.text)
        if r.status_code not in (200, 201, 202) or "Location" not in r.headers:
            raise AmbiguousWrite(f"unexpected POST /simulations response {r.status_code}")
        return SimHandle(location=r.headers["Location"])

    async def poll(self, handle: SimHandle) -> SimStatus:
        r = await self._request("GET", handle.location, write=False)
        body = r.json() if r.content else {}
        ra = r.headers.get("Retry-After")
        if ra is not None and float(ra) > 0:  # still running [A][B]
            return SimStatus(done=False, retry_after=_retry_after(r), progress=body.get("progress"))
        status = body.get("status")
        if status in ("ERROR", "FAIL"):
            return SimStatus(done=True, status=status, error=str(body.get("message") or body))
        return SimStatus(done=True, status=status or "COMPLETE", alpha_id=body.get("alpha"))

    async def get_alpha(self, alpha_id: str) -> AlphaResult:
        r = await self._request("GET", f"/alphas/{alpha_id}", write=False)
        a = r.json()
        is_ = a.get("is") or {}
        train = a.get("train") or is_  # VERIFY: with testPeriod set, where do train/test stats live?
        test = a.get("test") or {}
        keep = ("sharpe", "fitness", "returns", "turnover", "drawdown", "margin", "longCount", "shortCount")
        return AlphaResult(alpha_id=alpha_id, train={k: train.get(k) for k in keep if k in train},
                           test_sealed={k: test.get(k) for k in keep if k in test},
                           checks=list(is_.get("checks", [])), raw=a)

    async def get_daily_pnl(self, alpha_id: str) -> list[float]:
        # recordset name 'pnl' [A]; endpoint may answer with Retry-After while being computed [B]
        for _ in range(30):
            r = await self._request("GET", f"/alphas/{alpha_id}/recordsets/pnl", write=False)
            if r.headers.get("Retry-After"):
                await asyncio.sleep(_retry_after(r))
                continue
            rows = (r.json() or {}).get("records", [])
            cum = [float(row[1]) for row in rows if row and row[1] is not None]  # VERIFY column order
            # community reports the series is CUMULATIVE [B] -> difference it
            return [cum[0]] + [b - a for a, b in zip(cum, cum[1:])] if cum else []
        raise PlatformError("pnl recordset not ready")

    async def get_checks(self, alpha_id: str) -> list[dict]:
        for _ in range(30):
            r = await self._request("GET", f"/alphas/{alpha_id}/check", write=False)  # [B] via ace_lib
            if r.headers.get("Retry-After"):
                await asyncio.sleep(_retry_after(r))
                continue
            body = r.json() or {}
            return list((body.get("is") or {}).get("checks", []))
        raise PlatformError("check endpoint not ready")

    async def list_fields(self, region: str, delay: int, universe: str) -> list[dict]:
        out, offset = [], 0
        while True:  # VERIFY param names and page size (wqb uses limit<=50 [B])
            r = await self._request("GET", "/data-fields", write=False, params={
                "instrumentType": "EQUITY", "region": region, "delay": delay, "universe": universe,
                "limit": 50, "offset": offset})
            body = r.json()
            page = body.get("results", [])
            out.extend(page)
            if not page or len(out) >= body.get("count", 0):
                return out
            offset += len(page)
            await asyncio.sleep(1.1)  # data-fields reported at ~1 req/s [B]

    async def list_operators(self) -> list[dict]:
        r = await self._request("GET", "/operators", write=False)
        return list(r.json())


def fields_to_catalog_entries(rows: list[dict]) -> dict:
    """Map /data-fields rows to FieldInfo dicts. VERIFY key names against a recorded fixture."""
    from qros.catalog.model import FieldInfo

    out = {}
    for row in rows:
        fid = row.get("id")
        if not fid:
            continue
        cat = row.get("category")
        ds = row.get("dataset")
        out[fid] = FieldInfo(
            id=fid,
            type=str(row.get("type", "MATRIX")).upper() if str(row.get("type", "MATRIX")).upper() in ("MATRIX", "VECTOR", "GROUP") else "MATRIX",
            category=(cat.get("id") if isinstance(cat, dict) else cat) or "other",
            dataset=(ds.get("id") if isinstance(ds, dict) else ds) or "unknown",
            coverage=float(row.get("coverage") or 0.0),
            description=str(row.get("description", ""))[:200],
        )
    return out
