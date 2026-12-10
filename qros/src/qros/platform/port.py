"""The ONLY network boundary to BRAIN. Two implementations:
  - FakeBrain  (qros.platform.fake)      offline, deterministic, used by tests and dry runs
  - BrainHttp  (qros.platform.brain_http) live REST client [A]/[B] endpoints, needs contract tests

Submission is deliberately NOT on this port: see SubmitPort, which only qros.human.submit
may construct after an interactive human confirmation.
"""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import Any, Protocol, Sequence


@dataclass
class SimHandle:
    location: str


@dataclass
class SimStatus:
    done: bool
    retry_after: float = 0.0
    status: str | None = None  # COMPLETE | ERROR | FAIL | WARNING ... [A]
    alpha_id: str | None = None
    error: str | None = None
    progress: float | None = None


@dataclass
class AlphaResult:
    alpha_id: str
    train: dict[str, float]
    test_sealed: dict[str, float]  # handed to the ledger sealed; only the holdout gatekeeper may open it
    checks: list[dict]
    raw: dict[str, Any] = field(default_factory=dict)


def sim_request(expression: str, settings: dict) -> dict:
    """Body for POST /simulations, per the official example [A]."""
    return {"type": "REGULAR", "settings": settings, "regular": expression}


class BrainPort(Protocol):
    name: str

    async def authenticate(self) -> None: ...
    async def create_simulation(self, body: dict | Sequence[dict]) -> SimHandle: ...
    async def poll(self, handle: SimHandle) -> SimStatus: ...
    async def get_alpha(self, alpha_id: str) -> AlphaResult: ...
    async def get_daily_pnl(self, alpha_id: str) -> list[float]: ...
    async def get_checks(self, alpha_id: str) -> list[dict]: ...
    async def list_fields(self, region: str, delay: int, universe: str) -> list[dict]: ...
    async def list_operators(self) -> list[dict]: ...


class SubmitPort(Protocol):
    async def submit(self, alpha_id: str, confirmation_token: str) -> dict: ...
