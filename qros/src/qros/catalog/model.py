"""Catalog: what THIS account can use in a given (region, delay, universe) scope.

The catalog is the single source of truth for field names, field types and operator
entitlement. Nothing is compiled against a field the catalog does not contain, which is how
the engine avoids the "hallucinated field" failure mode reported for LLM alpha miners.

Live catalogs come from the platform port (`refresh_catalog`); the offline FakeBrain builds
its own. Catalog snapshots are content-hashed so every candidate records which catalog it was
compiled against.
"""

from __future__ import annotations

import json
from pathlib import Path
from typing import Literal

from pydantic import BaseModel, Field

from qros.core.hashing import content_hash

FieldType = Literal["MATRIX", "VECTOR", "GROUP"]

# BRAIN data categories [A] plus "group" for group fields.
CATEGORIES = [
    "pv", "fundamental", "analyst", "model", "news", "sentiment", "option", "socialmedia",
    "shortinterest", "earnings", "macro", "risk", "institutions", "insiders", "imbalance", "other", "group",
]

DEFAULT_GROUPS = ["market", "sector", "industry", "subindustry"]


class FieldInfo(BaseModel):
    id: str
    type: FieldType = "MATRIX"
    category: str = "other"
    dataset: str = "unknown"
    coverage: float = Field(default=1.0, ge=0, le=1)
    description: str = ""


class Catalog(BaseModel):
    region: str
    delay: int
    universe: str
    fields: dict[str, FieldInfo]
    operators: list[str]  # entitled operator names (intersected with signatures at load)
    source: Literal["fake", "live", "file"] = "file"
    snapshot_id: str = ""

    def model_post_init(self, __context) -> None:  # noqa: D401
        for g in DEFAULT_GROUPS:
            self.fields.setdefault(g, FieldInfo(id=g, type="GROUP", category="group", dataset="groups"))
        if not self.snapshot_id:
            self.snapshot_id = "cat_" + content_hash(
                {"r": self.region, "d": self.delay, "u": self.universe,
                 "f": sorted(self.fields), "o": sorted(self.operators)}
            )

    # ---- queries ------------------------------------------------------------------
    def field(self, name: str) -> FieldInfo | None:
        return self.fields.get(name)

    def by_category(self, category: str, ftype: FieldType | None = "MATRIX", min_coverage: float = 0.0) -> list[FieldInfo]:
        out = [
            f for f in self.fields.values()
            if f.category == category and (ftype is None or f.type == ftype) and f.coverage >= min_coverage
        ]
        return sorted(out, key=lambda f: (-f.coverage, f.id))

    def categories(self) -> set[str]:
        return {f.category for f in self.fields.values()}

    def groups(self) -> list[str]:
        return sorted(f.id for f in self.fields.values() if f.type == "GROUP")

    # ---- persistence ----------------------------------------------------------------
    def save(self, path: str | Path) -> None:
        Path(path).parent.mkdir(parents=True, exist_ok=True)
        Path(path).write_text(self.model_dump_json(indent=1))

    @classmethod
    def load(cls, path: str | Path) -> "Catalog":
        return cls.model_validate(json.loads(Path(path).read_text()))
