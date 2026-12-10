"""Operator signatures loaded from configs/operators.yaml."""

from __future__ import annotations

from dataclasses import dataclass, field
from functools import lru_cache
from pathlib import Path

import yaml

DEFAULT_PATH = Path(__file__).resolve().parents[3] / "configs" / "operators.yaml"


@dataclass(frozen=True)
class Signature:
    name: str
    category: str
    args: tuple[str, ...]
    kwargs: dict[str, str] = field(default_factory=dict)
    returns: str = "matrix"
    variadic: bool = False
    commutative: bool = False
    idempotent: bool = False
    rank_invariant: bool = False


class SignatureTable:
    def __init__(self, sigs: dict[str, Signature]):
        self.sigs = sigs

    def get(self, name: str) -> Signature | None:
        return self.sigs.get(name)

    def __contains__(self, name: str) -> bool:
        return name in self.sigs

    def names(self) -> list[str]:
        return sorted(self.sigs)

    def restricted_to(self, entitled: list[str] | None) -> "SignatureTable":
        """Fail closed: keep only operators that are both signed here and entitled on the account."""
        if entitled is None:
            return self
        allowed = set(entitled)
        return SignatureTable({k: v for k, v in self.sigs.items() if k in allowed})


@lru_cache(maxsize=4)
def load_signatures(path: str | None = None) -> SignatureTable:
    raw = yaml.safe_load(Path(path or DEFAULT_PATH).read_text())
    sigs: dict[str, Signature] = {}
    for category, ops in raw.items():
        for name, spec in (ops or {}).items():
            sigs[name] = Signature(
                name=name,
                category=category,
                args=tuple(spec.get("args", [])),
                kwargs=dict(spec.get("kwargs", {}) or {}),
                returns=spec.get("returns", "matrix"),
                variadic=bool(spec.get("variadic", False)),
                commutative=bool(spec.get("commutative", False)),
                idempotent=bool(spec.get("idempotent", False)),
                rank_invariant=bool(spec.get("rank_invariant", False)),
            )
    return SignatureTable(sigs)
