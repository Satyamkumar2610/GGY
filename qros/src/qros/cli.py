"""qros command line. One entry point for every research workflow.

  qros demo                                  offline end-to-end demo (FakeBrain, temp workspace)
  qros bench --budget 200                    ground-truth benchmark: naive BRAIN-checks vs engine gate
  qros compile "rank(gross_profit/assets)"   parse, type check, canonicalize, hash, lint
  qros objective "USA fundamental alphas, turnover under 20%, 300 sims"
  qros cards list | show ID | adopt ID --by NAME
  qros run "USA delay 1 fundamental alphas, 200 simulations" [--backend fake|live] [--dry-run]
  qros status | inbox | dossier CAND | diagnose | ledger-stats
  qros submit CAND --by NAME                 interactive; the ONLY way anything is submitted
  qros catalog refresh --backend live --region USA --delay 1 --universe TOP3000
  qros persona-done                          after finishing the Persona browser step
"""

from __future__ import annotations

import argparse
import json
import sys
import tempfile
from pathlib import Path

import yaml

from qros.config import ROOT, load_config

CARDS_DIR = ROOT / "configs" / "cards"


def _ledger(cfg, path: str | None = None):
    from qros.memory.ledger import Ledger

    return Ledger(path or cfg.storage.get("db", "qros.db"))


def _catalog_path(region: str, delay: int, universe: str) -> Path:
    return Path("data") / f"catalog_{region}_D{delay}_{universe}.json"


def _backend(cfg, args, spec=None):
    """Returns (port, catalog)."""
    from qros.catalog.model import Catalog

    backend = getattr(args, "backend", None) or cfg.platform.backend
    if backend == "fake":
        from qros.platform.fake import FakeBrain

        port = FakeBrain()
        return port, port.catalog
    from qros.platform.brain_http import BrainHttp

    region = spec.region.value if spec else args.region
    delay = spec.delay.value if spec else args.delay
    universe = spec.universe.value if spec else args.universe
    p = _catalog_path(region, delay, universe)
    if not p.exists():
        sys.exit(f"no catalog at {p}: run `qros catalog refresh --backend live --region {region} --delay {delay} "
                 f"--universe {universe}` first")
    return BrainHttp(cfg.platform.base_url), Catalog.load(p)


def _print(obj) -> None:
    print(json.dumps(obj, indent=2, default=str))


# ---------------------------------------------------------------------- commands
def cmd_compile(args, cfg):
    from qros.core.errors import ExpressionError
    from qros.generate.fill import lint_config
    from qros.ir.compiler import compile_expression

    _, catalog = _backend(cfg, args)
    try:
        c = compile_expression(args.expr, catalog, lint_cfg=lint_config(cfg))
    except ExpressionError as e:
        _print({"ok": False, "layer": e.layer, "error": str(e)})
        return 1
    _print({"ok": True, "canonical": c.canonical, "hashes": c.fp.__dict__, "fields": sorted(c.fields),
            "categories": c.categories, "ops": c.ops, "windows": c.windows, "complexity": c.complexity,
            "warnings": c.warnings, "catalog": catalog.snapshot_id})
    return 0


def cmd_objective(args, cfg):
    from qros.objective.spec import RuleInterpreter, validate

    spec = RuleInterpreter().interpret(args.text)
    _, catalog = _backend(cfg, args, spec) if args.check_catalog else (None, None)
    _print({"spec": spec.model_dump(), "issues": [i.model_dump() for i in validate(spec, catalog)],
            "content_hash": spec.content_hash})
    return 0


def cmd_cards(args, cfg):
    from qros.hypotheses.cards import load_cards, save_card

    cards = {c.card_id: c for c in load_cards(args.dir)}
    if args.action == "list":
        for c in cards.values():
            print(f"{c.card_id:28s} {'ADOPTED by ' + c.adopted_by if c.adopted else 'not adopted':28s} "
                  f"{c.family:22s} {','.join(c.data_categories):14s} {c.title}")
    elif args.action == "show":
        print(yaml.safe_dump(cards[args.card_id].model_dump(mode="json"), sort_keys=False))
    elif args.action == "adopt":
        if not args.by:
            sys.exit("--by NAME is required: adoption records which human owns the idea")
        card = cards[args.card_id].adopt(args.by)
        print(f"adopted {card.card_id} by {args.by} -> {save_card(card, args.dir)}")
    return 0


def cmd_run(args, cfg):
    from qros.campaign.runner import Campaign
    from qros.hypotheses.cards import load_cards
    from qros.objective.spec import RuleInterpreter

    spec = RuleInterpreter().interpret(args.objective)
    if args.budget:
        spec.budget.sims_total = args.budget
    cards = load_cards(args.cards)
    if args.adopt_all_as:
        if (args.backend or cfg.platform.backend) != "fake":
            sys.exit("--adopt-all-as is only allowed with the fake backend; adopt cards individually for live runs")
        cards = [c.adopt(args.adopt_all_as) for c in cards]
    port, catalog = _backend(cfg, args, spec)
    ledger = _ledger(cfg, args.db)
    camp = Campaign(spec, [c for c in cards if c.adopted], port, ledger, cfg, catalog, seed=args.seed)
    skipped = [c.card_id for c in cards if not c.adopted]
    if skipped:
        print(f"skipping cards not adopted by a human: {skipped} (qros cards adopt ID --by NAME)")
    plan = camp.plan()
    print(f"planned {plan.candidates_planned} candidates ({plan.duplicates_skipped} duplicates skipped, "
          f"{plan.compile_errors} compile errors); budget {spec.budget.sims_total} sims; autonomy L{camp.guard.level}")
    if args.dry_run:
        return 0
    rep = camp.run()
    _print(rep.to_dict())
    if rep.paused:
        print(f"\nPAUSED: {rep.paused}\nFinish the step, then `qros persona-done` and re-run the same command to resume.")
    if rep.finalists:
        print(f"\n{len(rep.finalists)} finalist(s) await your decision: `qros inbox`, `qros dossier ID`, `qros submit ID --by NAME`")
    return 0


def cmd_status(args, cfg):
    led = _ledger(cfg, args.db)
    for r in led.q("SELECT campaign_id, status, started_at, stop_reason, summary FROM campaigns ORDER BY started_at"):
        s = json.loads(r["summary"] or "{}")
        print(f"{r['campaign_id']} {r['status']:7s} {r['started_at']} sims={s.get('sims_used')} "
              f"finalists={len(s.get('finalists', []))} watchlist={len(s.get('watchlist', []))} stop='{r['stop_reason']}'")
    return 0


def cmd_inbox(args, cfg):
    led = _ledger(cfg, args.db)
    rows = led.q("SELECT * FROM approvals WHERE status='pending' ORDER BY created_at")
    if not rows:
        print("inbox empty")
    for r in rows:
        print(f"{r['req_id']} {r['kind']:15s} {r['ref']}  {r['payload'][:140]}")
    wl = led.q("SELECT cand_id, canonical FROM candidates WHERE state='watchlist'")
    if wl:
        print("\nwatchlist (failed only the deflated-Sharpe bar; never submitted automatically):")
        for r in wl:
            print(f"  {r['cand_id']}  {r['canonical']}")
    return 0


def cmd_dossier(args, cfg):
    from qros.human.dossier import dossier

    print(dossier(_ledger(cfg, args.db), args.cand_id))
    return 0


def cmd_submit(args, cfg):
    from qros.human.dossier import dossier
    from qros.human.submit import submit_candidate

    led = _ledger(cfg, args.db)
    print(dossier(led, args.cand_id))
    res = led.result(args.cand_id) or {}
    typed = input(f"\nType the alpha id ({res.get('alpha_id')}) to submit it, anything else to cancel: ")
    port, _ = _backend(cfg, args)
    out = submit_candidate(led, port, args.cand_id, typed, args.by)
    _print(out)
    return 0


def cmd_diagnose(args, cfg):
    led = _ledger(cfg, args.db)
    print("failures by card and code:")
    for r in led.q("SELECT c.card_id, d.layer, d.code, COUNT(*) n FROM diagnoses d JOIN candidates c USING(cand_id) "
                   "GROUP BY 1,2,3 ORDER BY 1, n DESC"):
        print(f"  {r['card_id']:28s} {r['layer']:12s} {r['code']:26s} {r['n']}")
    print("\nrepair success posteriors (successes / failures):")
    for r in led.q("SELECT * FROM repair_posteriors ORDER BY code, action"):
        print(f"  {r['code']:26s} {r['action']:22s} {r['s']:.0f}/{r['f']:.0f}")
    print("\nfamily status:")
    for r in led.q("SELECT family_id, trials, status FROM families ORDER BY family_id"):
        print(f"  {r['family_id']:50s} trials={r['trials']:3d} {r['status']}")
    return 0


def cmd_ledger_stats(args, cfg):
    from qros.evaluate import stats
    from qros.evaluate.gate import Gate

    led = _ledger(cfg, args.db)
    gate = Gate(led, cfg)
    for r in led.q("SELECT region, delay, COUNT(*) n FROM simulations WHERE status='COMPLETE' GROUP BY 1,2"):
        m, n_eff, var_sr = gate.trial_stats(r["region"], r["delay"], force=True)
        noise = stats.expected_max_sr(n_eff, var_sr) * stats.ANN
        print(f"{r['region']}/D{r['delay']}: trials M={m}  N_eff={n_eff:.1f}  "
              f"expected best Sharpe from pure luck = {noise:.2f} (annualised)")
    return 0


def cmd_catalog(args, cfg):
    import asyncio

    from qros.catalog.model import Catalog
    from qros.platform.brain_http import fields_to_catalog_entries

    port, _ = (None, None)
    if args.backend == "fake":
        from qros.platform.fake import FakeBrain

        cat = FakeBrain().catalog
    else:
        from qros.platform.brain_http import BrainHttp

        port = BrainHttp(cfg.platform.base_url)

        async def go():
            await port.authenticate()
            rows = await port.list_fields(args.region, args.delay, args.universe)
            ops = await port.list_operators()
            await port.aclose()
            return rows, ops

        rows, ops = asyncio.run(go())
        cat = Catalog(region=args.region, delay=args.delay, universe=args.universe,
                      fields=fields_to_catalog_entries(rows), operators=[o.get("name") for o in ops if o.get("name")],
                      source="live")
    p = _catalog_path(cat.region, cat.delay, cat.universe)
    cat.save(p)
    print(f"saved {len(cat.fields)} fields / {len(cat.operators)} operators -> {p} ({cat.snapshot_id})")
    return 0


def cmd_persona_done(args, cfg):
    led = _ledger(cfg, args.db)
    for r in led.q("SELECT req_id FROM approvals WHERE kind='persona_reauth' AND status='pending'"):
        led.decide_approval(r["req_id"], "approved", args.by or "user")
        print(f"resolved {r['req_id']}; re-run your campaign command to resume (submitted jobs resume polling)")
    return 0


def cmd_demo(args, cfg):
    from qros.campaign.runner import Campaign
    from qros.human.dossier import dossier
    from qros.hypotheses.cards import load_cards
    from qros.memory.ledger import Ledger
    from qros.objective.spec import RuleInterpreter
    from qros.platform.fake import FakeBrain

    with tempfile.TemporaryDirectory() as tmp:
        ledger = Ledger(Path(tmp) / "demo.db")
        port = FakeBrain()
        cards = [c.adopt("demo-user") for c in load_cards(CARDS_DIR)]
        text = args.objective or "Research USA delay 1 alphas across fundamental, analyst, news and price-volume data, 200 simulations"
        spec = RuleInterpreter().interpret(text)
        print(f"objective: {text}\nparsed: region={spec.region.value} delay={spec.delay.value} "
              f"categories={spec.categories.value or 'any'} budget={spec.budget.sims_total}\n")
        camp = Campaign(spec, cards, port, ledger, cfg, port.catalog, seed=args.seed)
        camp.plan()
        rep = camp.run()
        _print(rep.to_dict())
        for cid in rep.finalists[:2]:
            print("\n" + dossier(ledger, cid))
        ledger.db.close()
    return 0


def cmd_bench(args, cfg):
    from qros.bench import run_bench

    _print(run_bench(budget=args.budget, seed=args.seed))
    return 0


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(prog="qros", description="Quantitative Research OS for WorldQuant BRAIN")
    ap.add_argument("--config", default=None)
    ap.add_argument("--db", default=None, help="ledger path (default from config)")
    sub = ap.add_subparsers(dest="cmd", required=True)

    p = sub.add_parser("compile"); p.add_argument("expr"); p.add_argument("--backend", choices=["fake", "live"])
    p.add_argument("--region", default="USA"); p.add_argument("--delay", type=int, default=1)
    p.add_argument("--universe", default="TOP3000"); p.set_defaults(fn=cmd_compile)

    p = sub.add_parser("objective"); p.add_argument("text"); p.add_argument("--check-catalog", action="store_true")
    p.add_argument("--backend", choices=["fake", "live"]); p.set_defaults(fn=cmd_objective)

    p = sub.add_parser("cards"); p.add_argument("action", choices=["list", "show", "adopt"])
    p.add_argument("card_id", nargs="?"); p.add_argument("--by"); p.add_argument("--dir", default=str(CARDS_DIR))
    p.set_defaults(fn=cmd_cards)

    p = sub.add_parser("run"); p.add_argument("objective"); p.add_argument("--backend", choices=["fake", "live"])
    p.add_argument("--budget", type=int); p.add_argument("--cards", default=str(CARDS_DIR))
    p.add_argument("--dry-run", action="store_true"); p.add_argument("--seed", type=int, default=0)
    p.add_argument("--adopt-all-as", help="fake backend only: adopt every card under this name for a trial run")
    p.set_defaults(fn=cmd_run)

    for name, fn in [("status", cmd_status), ("inbox", cmd_inbox), ("diagnose", cmd_diagnose),
                     ("ledger-stats", cmd_ledger_stats)]:
        sub.add_parser(name).set_defaults(fn=fn)

    p = sub.add_parser("dossier"); p.add_argument("cand_id"); p.set_defaults(fn=cmd_dossier)
    p = sub.add_parser("submit"); p.add_argument("cand_id"); p.add_argument("--by", required=True)
    p.add_argument("--backend", choices=["fake", "live"]); p.set_defaults(fn=cmd_submit)

    p = sub.add_parser("catalog"); p.add_argument("action", choices=["refresh"])
    p.add_argument("--backend", choices=["fake", "live"], default="fake")
    p.add_argument("--region", default="USA"); p.add_argument("--delay", type=int, default=1)
    p.add_argument("--universe", default="TOP3000"); p.set_defaults(fn=cmd_catalog)

    p = sub.add_parser("persona-done"); p.add_argument("--by"); p.set_defaults(fn=cmd_persona_done)
    p = sub.add_parser("demo"); p.add_argument("--objective"); p.add_argument("--seed", type=int, default=0)
    p.set_defaults(fn=cmd_demo)
    p = sub.add_parser("bench"); p.add_argument("--budget", type=int, default=200)
    p.add_argument("--seed", type=int, default=7); p.set_defaults(fn=cmd_bench)

    args = ap.parse_args(argv)
    cfg = load_config(args.config)
    return int(args.fn(args, cfg) or 0)


if __name__ == "__main__":
    sys.exit(main())
