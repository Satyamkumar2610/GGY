"""Hypothesis cards: the unit of research. A card states an ECONOMIC mechanism and the templates
that express it. Templates name data by CATEGORY (and an optional name hint), never by a
hard-coded field id, so one card works in any region / account: the catalog fills the holes.

Compliance: at L1 every card must be authored (or adopted) by a named human before any quota
is spent on it. WorldQuant's consultant rules say "DO NOT use automation as a source for
generating Alpha ideas" [A]; the card is where the human owns the idea.
"""

from __future__ import annotations

from pathlib import Path
from typing import Literal

import yaml
from pydantic import BaseModel, Field, field_validator

from qros.core.ids import now_iso


class Hole(BaseModel):
    category: str | None = None          # data category for field holes
    name_regex: str | None = None        # optional hint on field id
    groups: list[str] | None = None      # for group holes
    windows: list[int] | None = None     # for window holes (subset of the approved grid)


class Template(BaseModel):
    expr: str = Field(description="Fast Expression with holes {F1} {F2} {W} {W2} {G}")
    holes: dict[str, Hole] = {}
    neutralization: list[str] | None = None  # default: by category (engine.yaml)
    decay: list[int] = [0]
    truncation: float | None = None


class HypothesisCard(BaseModel):
    card_id: str
    title: str
    mechanism: str = Field(min_length=100, description="why this should predict returns (>=100 chars)")
    expected_sign: Literal["+", "-"] = "+"
    horizon: Literal["days", "weeks", "months", "quarters"]
    family: str
    data_categories: list[str]
    literature_refs: list[str] = []
    origin: Literal["human", "llm_draft", "literature_list"] = "human"
    adopted_by: str | None = None
    adopted_at: str | None = None
    templates: list[Template]
    regions: list[str] | None = None   # None = any

    @field_validator("templates")
    @classmethod
    def _nonempty(cls, v: list[Template]) -> list[Template]:
        if not v:
            raise ValueError("a card needs at least one template")
        return v

    @property
    def adopted(self) -> bool:
        return bool(self.adopted_by)

    def adopt(self, by: str) -> "HypothesisCard":
        return self.model_copy(update={"adopted_by": by, "adopted_at": now_iso()})


def load_cards(path: str | Path) -> list[HypothesisCard]:
    p = Path(path)
    files = sorted(p.glob("*.yaml")) if p.is_dir() else [p]
    return [HypothesisCard.model_validate(yaml.safe_load(f.read_text())) for f in files]


def save_card(card: HypothesisCard, directory: str | Path) -> Path:
    d = Path(directory)
    d.mkdir(parents=True, exist_ok=True)
    out = d / f"{card.card_id}.yaml"
    out.write_text(yaml.safe_dump(card.model_dump(mode="json", exclude_none=True), sort_keys=False, width=100))
    return out


HORIZON_WINDOWS = {"days": [5, 20], "weeks": [5, 20, 60], "months": [20, 60, 120], "quarters": [60, 120, 252]}
