"""End to end on FakeBrain: the engine finds planted effects, rejects controls, never re-simulates,
counts every trial, and opens the lock-box only for validated candidates."""

import json

import numpy as np
import pytest

from qros.bench import FALSE_CARDS, TRUE_CARDS
from qros.campaign.runner import Campaign
from qros.config import ROOT
from qros.hypotheses.cards import load_cards
from qros.memory.ledger import Ledger
from qros.objective.spec import RuleInterpreter
from qros.platform.fake import FakeBrain
from qros.sim.backtest import simulate
from qros.ir.compiler import compile_expression


@pytest.fixture(scope="module")
def run(tmp_path_factory, market):
    from qros.config import load_config

    led = Ledger(tmp_path_factory.mktemp("c") / "q.db")
    port = FakeBrain(market)
    cards = [c.adopt("test") for c in load_cards(ROOT / "configs" / "cards")]
    spec = RuleInterpreter().interpret("USA delay 1, 150 simulations")
    camp = Campaign(spec, cards, port, led, load_config(), port.catalog, seed=0)
    camp.plan()
    rep = camp.run()
    return led, port, cards, spec, rep


def test_finds_planted_effects_and_no_false_discoveries(run):
    led, _, _, _, rep = run
    assert rep.finalists, rep.to_dict()
    cards = {led.candidate(c)["card_id"] for c in rep.finalists}
    assert cards <= TRUE_CARDS and not (cards & FALSE_CARDS)


def test_every_simulation_is_a_counted_trial(run):
    led, _, _, _, rep = run
    assert led.one("SELECT COUNT(*) n FROM simulations")["n"] == rep.sims_used
    assert rep.m_total == led.one("SELECT COUNT(*) n FROM simulations WHERE status='COMPLETE'")["n"]


def test_lockbox_opened_only_for_validated_candidates(run):
    led, *_ = run
    looked = {r["cand_id"] for r in led.q("SELECT cand_id FROM holdout_looks")}
    validated = {r["cand_id"] for r in led.q("SELECT cand_id, decision FROM gate_decisions WHERE stage='validation'")
                 if json.loads(r["decision"])["passed"]}
    assert looked and looked <= validated
    assert "test_sealed" not in (led.result(next(iter(looked))) or {})


def test_finalists_are_mutually_orthogonal(run):
    led, _, _, _, rep = run
    pnls = [led.pnl(c) for c in rep.finalists]
    for i in range(len(pnls)):
        for j in range(i + 1, len(pnls)):
            assert np.corrcoef(pnls[i], pnls[j])[0, 1] < 0.7


def test_rerun_never_resimulates(run):
    from qros.config import load_config

    led, port, cards, spec, _ = run
    posts = port.post_count
    camp = Campaign(spec, cards, port, led, load_config(), port.catalog, seed=1)
    plan = camp.plan()
    assert plan.candidates_planned == 0 and plan.duplicates_skipped > 0
    camp.run()
    assert port.post_count == posts


def test_finalists_have_submit_requests_and_nothing_was_submitted(run):
    led, _, _, _, rep = run
    reqs = {r["ref"] for r in led.q("SELECT ref FROM approvals WHERE kind='submit_alpha' AND status='pending'")}
    assert set(rep.finalists) == reqs
    assert led.one("SELECT COUNT(*) n FROM submissions")["n"] == 0


def test_no_lookahead_in_simulator(market, catalog):
    """Rewriting the FUTURE (all data from day k on) must not change any PnL before day k."""
    import copy

    tree = compile_expression("rank(-ts_sum(returns, 5)) + rank(gross_profit / assets)", catalog).tree
    settings = {"delay": 1, "neutralization": "INDUSTRY", "decay": 4, "truncation": 0.08}
    base = simulate(tree, settings, market)
    k_is = 600                                   # index inside the IS segment
    k = market.cfg.burn_days + k_is
    m2 = copy.copy(market)
    m2.fields = {n: v.copy() for n, v in market.fields.items()}
    m2.returns = market.returns.copy()
    rng = np.random.default_rng(0)
    m2.returns[k:] = rng.normal(0, 0.05, m2.returns[k:].shape)
    for name in ("returns", "gross_profit", "assets"):
        m2.fields[name][k:] = rng.normal(0, 1, m2.fields[name][k:].shape) * np.nanstd(m2.fields[name])
    out = simulate(tree, settings, m2)
    assert np.allclose(base.daily_pnl_is[:k_is], out.daily_pnl_is[:k_is])
    assert not np.allclose(base.daily_pnl_is[k_is:], out.daily_pnl_is[k_is:])


def test_campaigns_are_deterministic(tmp_path, market):
    """Same inputs -> same decisions. Required for benchmarks and for debugging the learner."""
    from qros.config import load_config

    def once(d):
        (tmp_path / d).mkdir()
        led = Ledger(tmp_path / d / "q.db")
        port = FakeBrain(market)
        cards = [c.adopt("t") for c in load_cards(ROOT / "configs" / "cards")]
        camp = Campaign(RuleInterpreter().interpret("USA delay 1, 60 simulations"), cards, port, led,
                        load_config(), port.catalog, seed=3)
        camp.plan()
        rep = camp.run()
        return [r["canonical"] for r in led.q("SELECT c.canonical FROM sim_jobs j JOIN candidates c USING(cand_id) "
                                              "ORDER BY j.rowid")], rep.finalists

    assert once("a") == once("b")
