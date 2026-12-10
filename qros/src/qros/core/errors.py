"""Exception hierarchy. Every failure the engine can see maps to exactly one of these layers,
which is also the first level of the diagnosis taxonomy (see qros.diagnose.taxonomy)."""

from __future__ import annotations


class QrosError(Exception):
    layer = "unknown"


# ---- expression layer (caught before any simulation quota is spent) -------------------
class ExpressionError(QrosError):
    layer = "expression"


class ParseError(ExpressionError):
    pass


class TypeCheckError(ExpressionError):
    def __init__(self, errors: list[str]):
        super().__init__("; ".join(errors))
        self.errors = errors


class LintError(ExpressionError):
    def __init__(self, errors: list[str]):
        super().__init__("; ".join(errors))
        self.errors = errors


# ---- policy layer (compliance as code) -------------------------------------------------
class PolicyViolation(QrosError):
    layer = "policy"


# ---- platform / infrastructure layer ---------------------------------------------------
class PlatformError(QrosError):
    layer = "platform"


class PersonaRequired(PlatformError):
    """401 + WWW-Authenticate: persona. A human must finish the browser step [A]."""

    def __init__(self, location: str):
        super().__init__(f"Persona re-authentication required: {location}")
        self.location = location


class ConcurrencyLimited(PlatformError):
    """429 CONCURRENT_SIMULATION_LIMIT_EXCEEDED [B]. The POST was rejected, so it is safe to requeue."""


class DailyQuotaExhausted(PlatformError):
    def __init__(self, reset_s: float | None = None):
        super().__init__(f"daily simulation quota exhausted (reset in {reset_s}s)")
        self.reset_s = reset_s


class AmbiguousWrite(PlatformError):
    """Transport failure during a POST: the platform may or may not have accepted it.
    NEVER auto-retry; reconcile instead."""


class SimulationValidationFailed(PlatformError):
    """400 from POST /simulations (bad field/operator/settings)."""

    def __init__(self, detail: object):
        super().__init__(str(detail))
        self.detail = detail
