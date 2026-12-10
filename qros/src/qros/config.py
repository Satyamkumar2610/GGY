"""Typed engine configuration (configs/engine.yaml). The config content hash is recorded on every
campaign so results are attributable to an exact configuration."""

from __future__ import annotations

from pathlib import Path
from typing import Literal

import yaml
from pydantic import BaseModel, Field

from qros.core.hashing import content_hash

ROOT = Path(__file__).resolve().parents[2]
DEFAULT_CONFIG = ROOT / "configs" / "engine.yaml"


class PlatformCfg(BaseModel):
    backend: Literal["fake", "live"] = "fake"
    base_url: str = "https://api.worldquantbrain.com"
    slots_initial: int = 2
    slots_max: int = 8
    daily_sim_cap: int = 600
    poll_floor_s: float = 0.0
    poll_cap_s: float = 120.0


class AutonomyCfg(BaseModel):
    level: Literal["L0_ASSIST", "L1_HUMAN_SOURCED", "L2_LLM_ASSISTED", "L3_SANDBOX"] = "L1_HUMAN_SOURCED"
    l3_unlock_attestation: str | None = None


class BrainChecksCfg(BaseModel):
    sharpe_min: float = 1.25
    fitness_min: float = 1.0
    turnover_min: float = 0.01
    turnover_max: float = 0.70
    max_weight: float = 0.10
    self_corr_max: float = 0.70
    self_corr_sharpe_uplift: float = 1.10


class SearchCfg(BaseModel):
    window_grid: list[int] = [5, 20, 60, 120, 252]
    decay_grid: list[int] = [0, 2, 4, 8, 15]
    truncation_default: float = 0.08
    neutralization_by_category: dict[str, list[str]] = Field(default_factory=dict)
    max_fields_per_hole: int = 3
    max_candidates_per_template: int = 24
    max_distinct_fields: int = 4
    max_ops: int = 10
    max_depth: int = 8


class AllocationCfg(BaseModel):
    algorithm: str = "top_two_thompson"
    discount_gamma: float = 0.98
    explore_eps: float = 0.10
    top_two_beta: float = 0.5
    kappa: float = 2.0
    prior_mean: float = 0.15


class SearchGateCfg(BaseModel):
    dsr_min: float = 0.5


class ValidationGateCfg(BaseModel):
    dsr_min: float = 0.95
    pbo_max: float = 0.30
    pbo_min_variants: int = 4
    p_oos_loss_max: float = 0.20
    watchlist_dsr_min: float = 0.80
    plateau_ratio: float = 0.70
    positive_years_min: float = 0.60
    max_year_pnl_share: float = 0.50
    pool_corr_max: float = 0.70


class HoldoutCfg(BaseModel):
    test_sharpe_min: float = 0.0
    alpha_investing_wealth: float = 0.05
    alpha_investing_payout: float = 0.05


class GatesCfg(BaseModel):
    dsr_variance: Literal["null", "empirical"] = "null"
    search: SearchGateCfg = SearchGateCfg()
    validation: ValidationGateCfg = ValidationGateCfg()
    holdout: HoldoutCfg = HoldoutCfg()


class StoppingCfg(BaseModel):
    family_trials_max: int = 40
    family_stall_results: int = 10
    lineage_depth_max: int = 4
    weak_signal_abs_sharpe: float = 0.5


class EngineConfig(BaseModel):
    platform: PlatformCfg = PlatformCfg()
    autonomy: AutonomyCfg = AutonomyCfg()
    brain_checks: BrainChecksCfg = BrainChecksCfg()
    search: SearchCfg = SearchCfg()
    allocation: AllocationCfg = AllocationCfg()
    gates: GatesCfg = GatesCfg()
    stopping: StoppingCfg = StoppingCfg()
    storage: dict[str, str] = {"db": "qros.db"}

    @property
    def content_hash(self) -> str:
        return content_hash(self)


def load_config(path: str | Path | None = None) -> EngineConfig:
    p = Path(path) if path else DEFAULT_CONFIG
    raw = yaml.safe_load(p.read_text()) if p.exists() else {}
    return EngineConfig.model_validate(raw or {})
