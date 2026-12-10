"""Template filling: card x catalog x approved grids -> compiled, deduplicated candidates.

This is the L1 generator. Other generators (LLM sketches at L2, typed GP mutation at L3,
repairs) produce text and go through the same `compile_candidate` choke point.
Ordering matters: candidates are emitted in PRIORITY order (centre-of-grid windows and the
category-recommended neutralization first), and the allocator takes them in that order, so a
family's first simulations are its most defensible variants.
"""

from __future__ import annotations

import itertools
import re
from dataclasses import dataclass, field

from qros.catalog.model import Catalog
from qros.config import EngineConfig
from qros.core.errors import ExpressionError
from qros.core.hashing import content_hash
from qros.hypotheses.cards import HORIZON_WINDOWS, Hole, HypothesisCard, Template
from qros.ir.compiler import Compiled, compile_expression
from qros.ir.lint import LintConfig
from qros.platform.port import sim_request

_HOLE = re.compile(r"\{([A-Za-z][A-Za-z0-9_]*)\}")


@dataclass
class Candidate:
    cand_id: str
    family_id: str
    card_id: str | None
    compiled: Compiled
    settings: dict
    h_sim: str
    actor: str = "human_template"
    depth: int = 0
    priority: int = 0
    parent_id: str | None = None
    repair_action: str | None = None

    @property
    def body(self) -> dict:
        return sim_request(self.compiled.canonical, self.settings)


@dataclass
class FillReport:
    produced: int = 0
    compile_errors: list[str] = field(default_factory=list)
    duplicates: int = 0


def lint_config(cfg: EngineConfig) -> LintConfig:
    s = cfg.search
    return LintConfig(window_grid=tuple(s.window_grid), max_depth=s.max_depth,
                      max_distinct_fields=s.max_distinct_fields, max_ops=s.max_ops)


def base_settings(region: str, universe: str, delay: int, neutralization: str, decay: int, truncation: float) -> dict:
    # keys per the official simulation example [A]; testPeriod is the lock-box [A]
    return {"instrumentType": "EQUITY", "region": region, "universe": universe, "delay": delay, "decay": decay,
            "neutralization": neutralization, "truncation": truncation, "pasteurization": "ON",
            "unitHandling": "VERIFY", "nanHandling": "OFF", "language": "FASTEXPR", "visualization": False,
            "testPeriod": "P1Y6M"}


def compile_candidate(text: str, settings: dict, *, catalog: Catalog, cfg: EngineConfig, family_id: str,
                      card_id: str | None, actor: str, depth: int = 0, priority: int = 0) -> Candidate:
    c = compile_expression(text, catalog, lint_cfg=lint_config(cfg))
    h_sim = content_hash({"e": c.fp.h_expr, "s": settings})
    return Candidate(cand_id=f"cand_{h_sim[:12]}", family_id=family_id, card_id=card_id, compiled=c,
                     settings=settings, h_sim=h_sim, actor=actor, depth=depth, priority=priority)


def _field_options(hole_name: str, hole: Hole, card: HypothesisCard, catalog: Catalog, k: int) -> list[str]:
    cats = [hole.category] if hole.category else card.data_categories
    out: list[str] = []
    for cat in cats:
        fields = catalog.by_category(cat, ftype=None)
        if hole.name_regex:
            rx = re.compile(hole.name_regex, re.I)
            fields = [f for f in fields if rx.search(f.id)]
        # vector fields only where the template reduces them
        out.extend(f.id for f in fields)
    return out[:k]


def fill_template(card: HypothesisCard, t_idx: int, tpl: Template, *, catalog: Catalog, cfg: EngineConfig,
                  region: str, universe: str, delay: int, report: FillReport) -> list[Candidate]:
    holes = list(dict.fromkeys(_HOLE.findall(tpl.expr)))
    options: dict[str, list] = {}
    for h in holes:
        spec = tpl.holes.get(h)
        if h.startswith("W"):
            grid = (spec.windows if spec and spec.windows else HORIZON_WINDOWS[card.horizon])
            ws = [w for w in grid if w in cfg.search.window_grid]
            mid = (len(ws) - 1) / 2  # centre of the grid first (most defensible lookback)
            options[h] = sorted(ws, key=lambda w: (abs(ws.index(w) - mid), ws.index(w)))
        elif h.startswith("G"):
            options[h] = (spec.groups if spec and spec.groups else ["industry", "subindustry"])
        else:
            options[h] = _field_options(h, spec or Hole(), card, catalog, cfg.search.max_fields_per_hole)
        if not options[h]:
            report.compile_errors.append(f"{card.card_id}#{t_idx}: no catalog values for hole {{{h}}}")
            return []

    primary_cat = card.data_categories[0]
    neuts = tpl.neutralization or cfg.search.neutralization_by_category.get(primary_cat, ["INDUSTRY"])
    trunc = tpl.truncation or cfg.search.truncation_default
    family_id = f"fam_{card.card_id}_{t_idx}_{region}_{delay}"
    out: list[Candidate] = []
    combos = itertools.product(*(options[h] for h in holes)) if holes else [()]
    prio = 0
    for combo in combos:
        text = tpl.expr
        values = dict(zip(holes, combo))
        if len({v for k, v in values.items() if k.startswith("F")}) < sum(1 for k in values if k.startswith("F")):
            continue  # F1 == F2 is degenerate
        for k, v in values.items():
            text = text.replace("{" + k + "}", str(v))
        for neut, decay in itertools.product(neuts, tpl.decay):
            if len(out) >= cfg.search.max_candidates_per_template:
                return out
            settings = base_settings(region, universe, delay, neut, decay, trunc)
            try:
                cand = compile_candidate(text, settings, catalog=catalog, cfg=cfg, family_id=family_id,
                                         card_id=card.card_id, actor="human_template", priority=prio)
            except ExpressionError as e:
                report.compile_errors.append(f"{card.card_id}#{t_idx}: {text}: {e}")
                continue
            prio += 1
            out.append(cand)
            report.produced += 1
    return out
