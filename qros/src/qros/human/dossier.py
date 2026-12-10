"""Decision dossier: everything a human needs to accept or reject a finalist, citing ledger ids."""

from __future__ import annotations

import json

from qros.memory.ledger import Ledger


def dossier(ledger: Ledger, cand_id: str) -> str:
    c = ledger.candidate(cand_id)
    if c is None:
        return f"unknown candidate {cand_id}"
    res = ledger.result(cand_id) or {}
    card = ledger.one("SELECT card FROM hypotheses WHERE card_id=?", c["card_id"])
    card = json.loads(card["card"]) if card else {}
    decisions = {r["stage"]: json.loads(r["decision"]) for r in ledger.q(
        "SELECT stage, decision FROM gate_decisions WHERE cand_id=?", cand_id)}
    lineage = ledger.q("SELECT parent_id, op FROM lineage WHERE child_id=?", cand_id)
    settings = json.loads(c["settings"])
    train = res.get("train") or {}
    warn = []
    if any("sign_flip" in r["op"] for r in lineage) and card:
        warn.append(f"sign was flipped by repair: contradicts the card's expected sign '{card.get('expected_sign')}' - "
                    "re-examine the mechanism before submitting")
    for w in json.loads(c["tags"]).get("warnings", []):
        warn.append(w)

    lines = [
        f"# Dossier {cand_id}  (state: {c['state']})",
        "",
        f"**Expression**: `{c['canonical']}`",
        f"**Settings**: {settings.get('region')}/{settings.get('universe')}/D{settings.get('delay')} "
        f"neut={settings.get('neutralization')} decay={settings.get('decay')} trunc={settings.get('truncation')} "
        f"testPeriod={settings.get('testPeriod')}",
        f"**Platform alpha id**: {res.get('alpha_id')}",
        "",
        f"## Hypothesis: {card.get('title', c['card_id'])}",
        card.get("mechanism", "(no card)"),
        "",
        f"Adopted by: {card.get('adopted_by')} at {card.get('adopted_at')}; refs: {'; '.join(card.get('literature_refs', []))}",
        "",
        "## In-sample (train) metrics",
        "| metric | value |", "|---|---|",
        *[f"| {k} | {v} |" for k, v in train.items()],
        "",
        "## BRAIN checks (constraints)",
        *[f"- {ch['name']}: {ch['result']} (value {ch.get('value')}, limit {ch.get('limit')})" for ch in res.get("checks", [])],
        "",
        "## Engine gates (decision)",
    ]
    for stage in ("search", "validation", "holdout"):
        d = decisions.get(stage)
        if d:
            lines.append(f"- **{stage}**: {'PASS' if d['passed'] else 'FAIL'} {d['metrics']} {d['reasons'] or ''}")
    if lineage:
        lines += ["", "## Lineage", *[f"- from {r['parent_id']} via {r['op']}" for r in lineage]]
    if warn:
        lines += ["", "## Warnings", *[f"- {w}" for w in warn]]
    lines += ["", "_Submission is a human decision. `qros submit` requires typing the alpha id to confirm._"]
    return "\n".join(lines)
