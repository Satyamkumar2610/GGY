"""Compliance as code. The Guard is consulted before every consequential action.

Autonomy levels (report section A):
  L0_ASSIST         compile/diagnose only; every simulation needs a manual click
  L1_HUMAN_SOURCED  humans author/adopt hypothesis cards; engine compiles, sweeps the approved
                    grid, simulates, gates, repairs (DEFAULT)
  L2_LLM_ASSISTED   LLM may DRAFT cards; a human must adopt each one before quota is spent
  L3_SANDBOX        autonomous ideation; LOCKED unless a written WorldQuant confirmation is
                    recorded in config (WorldQuant: "DO NOT use automation as a source for
                    generating Alpha ideas" [A])
Submission is human-only at every level and cannot be configured otherwise.
"""

from __future__ import annotations

from qros.config import EngineConfig
from qros.core.errors import PolicyViolation
from qros.hypotheses.cards import HypothesisCard

LEVELS = {"L0_ASSIST": 0, "L1_HUMAN_SOURCED": 1, "L2_LLM_ASSISTED": 2, "L3_SANDBOX": 3}
GENERATOR_MIN_LEVEL = {"human_template": 1, "repair_rule": 1, "llm_sketch": 2, "llm_draft": 3,
                       "typed_mutation": 3, "random_grammar": 3}
FORBIDDEN_ALWAYS = {"auto_submit", "ui_scraping", "noise_injection", "multi_account", "publish_alphas",
                    "shorten_is_period", "persona_bypass"}


class Guard:
    def __init__(self, cfg: EngineConfig):
        self.cfg = cfg
        self.level = LEVELS[cfg.autonomy.level]
        if self.level >= 3 and not cfg.autonomy.l3_unlock_attestation:
            raise PolicyViolation("L3_SANDBOX requires autonomy.l3_unlock_attestation (written WorldQuant confirmation)")

    def allow_generator(self, name: str) -> None:
        need = GENERATOR_MIN_LEVEL.get(name)
        if need is None:
            raise PolicyViolation(f"unknown generator '{name}'")
        if self.level < need:
            raise PolicyViolation(f"generator '{name}' needs autonomy >= L{need}, current L{self.level}")

    def allow_card(self, card: HypothesisCard) -> None:
        if not card.adopted:
            raise PolicyViolation(f"card '{card.card_id}' has not been adopted by a human (qros cards adopt)")
        if card.origin == "llm_draft" and self.level < 2:
            raise PolicyViolation(f"card '{card.card_id}' is an LLM draft; needs L2 + human adoption")

    def allow_auto_simulation(self) -> None:
        if self.level < 1:
            raise PolicyViolation("L0_ASSIST: simulations require a manual action")

    def allow_action(self, action: str) -> None:
        if action in FORBIDDEN_ALWAYS:
            raise PolicyViolation(f"'{action}' is forbidden at every autonomy level")
