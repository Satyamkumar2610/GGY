"""Stable content hashing used for idempotency, dedup and config versioning."""

from __future__ import annotations

import hashlib
import json
from typing import Any


def stable_json(obj: Any) -> str:
    """Deterministic JSON: sorted keys, no whitespace. Pydantic models are dumped first."""
    if hasattr(obj, "model_dump"):
        obj = obj.model_dump(mode="json")
    return json.dumps(obj, sort_keys=True, separators=(",", ":"), default=str)


def sha(text: str, n: int = 16) -> str:
    return hashlib.sha256(text.encode("utf-8")).hexdigest()[:n]


def content_hash(obj: Any, n: int = 16) -> str:
    return sha(stable_json(obj), n)
