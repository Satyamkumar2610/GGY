"""Failure taxonomy: every outcome maps to exactly one primary code in one layer.

Layers and what the engine does with them:
  expression      caught at compile time (parse/type/lint) -> never simulated, not a trial
  platform        400 validation / not entitled -> refresh catalog, fix the compiler; no repair
  infrastructure  persona / quota / concurrency / ambiguous POST -> broker handles; no repair
  financial       weak or mis-shaped signal -> repair only if the signal is not WEAK
  structural      turnover / concentration / sub-universe -> settings or smoothing repairs
  correlation     too similar to existing alphas -> terminal for this lineage (change idea or data)
  statistical     passes checks but fails DSR/PBO/plateau/holdout -> TERMINAL. Repairing a
                  selection-noise result is overfitting by definition.
"""

from __future__ import annotations

from dataclasses import dataclass, field

TERMINAL_CODES = {"WEAK_SIGNAL", "SELF_CORRELATION", "DSR_FAIL", "PBO_HIGH", "PLATEAU_FAIL", "HOLDOUT_FAIL",
                  "PLATFORM_VALIDATION", "SIM_ERROR", "DEPTH_LIMIT"}

LAYER = {
    "PLATFORM_VALIDATION": "platform", "SIM_ERROR": "platform",
    "WRONG_SIGN": "financial", "WEAK_SIGNAL": "financial", "LOW_SHARPE": "financial", "LOW_FITNESS": "financial",
    "HIGH_TURNOVER": "structural", "LOW_TURNOVER": "structural", "CONCENTRATED_WEIGHT": "structural",
    "LOW_SUB_UNIVERSE_SHARPE": "structural", "OBJECTIVE_TURNOVER": "structural",
    "SELF_CORRELATION": "correlation",
    "DSR_FAIL": "statistical", "PBO_HIGH": "statistical", "PLATEAU_FAIL": "statistical", "HOLDOUT_FAIL": "statistical",
    "DEPTH_LIMIT": "policy", "PASS": "none",
}

# priority when several checks fail: fix the cause most likely to dominate the others first
PRIORITY = ["WRONG_SIGN", "WEAK_SIGNAL", "HIGH_TURNOVER", "OBJECTIVE_TURNOVER", "LOW_SUB_UNIVERSE_SHARPE",
            "CONCENTRATED_WEIGHT", "LOW_SHARPE", "LOW_FITNESS", "LOW_TURNOVER", "SELF_CORRELATION", "DSR_FAIL"]


@dataclass
class Diagnosis:
    code: str
    layer: str
    terminal: bool
    evidence: dict = field(default_factory=dict)
    all_codes: list[str] = field(default_factory=list)


def diagnose(status: str, error: str | None, train: dict | None, failing_checks: list[str], dsr_failed: bool,
             sharpe_min: float, weak_abs_sharpe: float) -> Diagnosis:
    if status != "COMPLETE":
        code = "PLATFORM_VALIDATION" if error and ("field" in error or "operator" in error or "regular" in error) else "SIM_ERROR"
        return Diagnosis(code, LAYER[code], True, {"error": error}, [code])
    train = train or {}
    sr = float(train.get("sharpe", 0.0))
    codes = list(dict.fromkeys(failing_checks))
    if sr <= -sharpe_min:
        codes.insert(0, "WRONG_SIGN")
    elif abs(sr) < weak_abs_sharpe:
        codes.insert(0, "WEAK_SIGNAL")
    if not codes and dsr_failed:
        codes = ["DSR_FAIL"]
    if not codes:
        return Diagnosis("PASS", "none", False, {}, [])
    codes.sort(key=lambda c: PRIORITY.index(c) if c in PRIORITY else len(PRIORITY))
    primary = codes[0]
    return Diagnosis(primary, LAYER.get(primary, "financial"), primary in TERMINAL_CODES,
                     {k: train.get(k) for k in ("sharpe", "fitness", "turnover", "returns")}, codes)
