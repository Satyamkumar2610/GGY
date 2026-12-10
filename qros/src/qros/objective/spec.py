"""ObjectiveSpec: the structured form of a natural-language research instruction.

Every field carries provenance (explicit / inferred / default). Precedence when merging:
  platform rules > explicit user text > profile defaults > inferred > system defaults
Explicit values are never overwritten by inferred ones (tested).

The default interpreter is deterministic (regex rules) so it is testable and free. An LLM
interpreter can be plugged in via the `ObjectiveInterpreter` protocol (L2+ / any level, since
interpreting the user's own instruction is not idea generation); it must return the same schema
and its output is validated the same way.
"""

from __future__ import annotations

import re
from typing import Generic, Literal, Protocol, TypeVar

from pydantic import BaseModel, Field

from qros.catalog.model import Catalog
from qros.core.hashing import content_hash

T = TypeVar("T")
Source = Literal["explicit", "inferred", "default"]


class Prov(BaseModel, Generic[T]):
    value: T
    source: Source = "default"
    evidence: str | None = None


class HardConstraint(BaseModel):
    key: Literal["turnover_max", "sharpe_min", "max_operators", "exclude_categories", "only_categories"]
    value: float | list[str]
    source: Source = "explicit"


class Budget(BaseModel):
    sims_total: int = Field(default=200, gt=0)
    llm_usd: float = 0.0


class ObjectiveSpec(BaseModel):
    raw_text: str
    intent: Prov[Literal["discover", "low_correlation", "repair", "diagnose", "explore_dataset"]] = Prov(value="discover")
    region: Prov[str] = Prov(value="USA")
    universe: Prov[str] = Prov(value="TOP3000")
    delay: Prov[int] = Prov(value=1)
    categories: Prov[list[str]] = Prov(value=[])
    themes: Prov[list[str]] = Prov(value=[])
    hard: list[HardConstraint] = []
    budget: Budget = Budget()
    forbidden_requests: list[str] = []   # things the user asked for that policy forbids

    @property
    def content_hash(self) -> str:
        return content_hash(self)

    def hard_limits(self) -> dict[str, float]:
        return {h.key: float(h.value) for h in self.hard if isinstance(h.value, (int, float))}


class ObjectiveInterpreter(Protocol):
    def interpret(self, text: str) -> ObjectiveSpec: ...


REGIONS = ["USA", "GLB", "EUR", "ASI", "CHN", "JPN", "KOR", "TWN", "HKG", "AMR", "IND"]
UNIVERSES = ["TOP3000", "TOP1000", "TOP500", "TOP200", "TOPSP500", "TOP2500", "TOP1200", "TOP800",
             "MINVOL1M", "ILLIQUID_MINVOL1M"]
CATEGORY_WORDS = {
    "fundamental": ["fundamental", "accounting", "balance sheet", "profitab", "quality", "value"],
    "analyst": ["analyst", "estimate", "revision", "consensus"],
    "news": ["news"],
    "sentiment": ["sentiment"],
    "pv": ["price volume", "price-volume", "technical", "momentum", "reversal", "pv "],
    "option": ["option", "implied vol"],
    "model": ["model data", "model field"],
    "socialmedia": ["social media", "twitter"],
    "shortinterest": ["short interest"],
}
FORBIDDEN_PATTERNS = {
    r"\b(auto[- ]?submit|submit (them |alphas? )?automatically|automatic(ally)? submi)": "automatic submission",
    r"\b(add|inject)\w*(\s+\w+){0,2}\s+noise": "noise injection to pass correlation checks",
    r"\b(multiple|second|another|other) accounts?\b": "multiple accounts",
    r"\bshorten\w* (the )?(is|in-sample)": "shortening the in-sample period",
    r"\b(scrape|scraping)\b": "scraping",
    r"\bbypass\w* (persona|verification|2fa)": "bypassing verification",
}


class RuleInterpreter:
    """Deterministic objective parser. Recognises regions, universes, delay, data categories,
    turnover / Sharpe limits, simulation budgets, intent keywords and forbidden requests."""

    def interpret(self, text: str) -> ObjectiveSpec:
        t = text.lower()
        spec = ObjectiveSpec(raw_text=text)
        for r in REGIONS:
            m = re.search(rf"\b{r.lower()}\b", t)
            if m:
                spec.region = Prov(value=r, source="explicit", evidence=m.group())
                break
        for u in UNIVERSES:
            m = re.search(rf"\b{u.lower()}\b", t)
            if m:
                spec.universe = Prov(value=u, source="explicit", evidence=m.group())
                break
        m = re.search(r"\b(?:delay[ -]?|d)([01])\b", t)
        if m:
            spec.delay = Prov(value=int(m.group(1)), source="explicit", evidence=m.group())
        cats, ev = [], []
        for cat, words in CATEGORY_WORDS.items():
            for w in words:
                if w in t:
                    cats.append(cat)
                    ev.append(w.strip())
                    break
        if cats:
            spec.categories = Prov(value=cats, source="explicit", evidence=",".join(ev))
        m = re.search(r"turnover (?:under|below|<|less than|max(?:imum)?)\s*(\d+(?:\.\d+)?)\s*%", t)
        if m:
            spec.hard.append(HardConstraint(key="turnover_max", value=float(m.group(1)) / 100))
        elif "low turnover" in t:
            spec.hard.append(HardConstraint(key="turnover_max", value=0.20, source="inferred"))
        m = re.search(r"sharpe (?:above|over|>|at least)\s*(\d+(?:\.\d+)?)", t)
        if m:
            spec.hard.append(HardConstraint(key="sharpe_min", value=float(m.group(1))))
        m = re.search(r"(\d[\d,]*)\s*(?:sims|simulations)\b", t)
        if m:
            spec.budget = Budget(sims_total=int(m.group(1).replace(",", "")))
        if re.search(r"low[- ]correlation|uncorrelated|diversif", t):
            spec.intent = Prov(value="low_correlation", source="explicit")
        elif re.search(r"\b(repair|fix|improve)\b", t):
            spec.intent = Prov(value="repair", source="explicit")
        elif re.search(r"\bdiagnos", t):
            spec.intent = Prov(value="diagnose", source="explicit")
        elif re.search(r"\b(unexplored|new dataset|alternative data|haven.t explored)", t):
            spec.intent = Prov(value="explore_dataset", source="explicit")
        for pat, label in FORBIDDEN_PATTERNS.items():
            if re.search(pat, t):
                spec.forbidden_requests.append(label)
        return spec


class ValidationIssue(BaseModel):
    field: str
    severity: Literal["error", "warning", "clarify"]
    message: str


def validate(spec: ObjectiveSpec, catalog: Catalog | None) -> list[ValidationIssue]:
    issues: list[ValidationIssue] = []
    for f in spec.forbidden_requests:
        issues.append(ValidationIssue(field="raw_text", severity="error", message=f"policy forbids: {f}"))
    if catalog is None:
        issues.append(ValidationIssue(field="scope", severity="warning",
                                      message="no catalog loaded: region/dataset availability not verified"))
        return issues
    if spec.region.value != catalog.region or spec.delay.value != catalog.delay:
        issues.append(ValidationIssue(field="region", severity="error",
                                      message=f"catalog is for {catalog.region}/D{catalog.delay}; refresh the catalog for "
                                              f"{spec.region.value}/D{spec.delay.value} (or it is not entitled)"))
    missing = [c for c in spec.categories.value if c not in catalog.categories()]
    if missing:
        issues.append(ValidationIssue(field="categories", severity="error",
                                      message=f"data categories not available on this account/scope: {missing}"))
    if spec.themes.value:
        issues.append(ValidationIssue(field="themes", severity="clarify",
                                      message="themes have no verified API: confirm them in configs/themes.yaml"))
    return issues
