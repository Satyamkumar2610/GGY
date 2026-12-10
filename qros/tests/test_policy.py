"""Compliance as code: autonomy levels, adoption, forbidden requests, the submission path."""

import pytest

from qros.config import EngineConfig
from qros.core.errors import PolicyViolation
from qros.hypotheses.cards import load_cards
from qros.human.submit import submit_candidate
from qros.memory.ledger import Ledger
from qros.objective.spec import RuleInterpreter, validate
from qros.policy.guard import Guard
from qros.config import ROOT


def test_l3_requires_written_attestation():
    cfg = EngineConfig()
    cfg.autonomy.level = "L3_SANDBOX"
    with pytest.raises(PolicyViolation):
        Guard(cfg)
    cfg.autonomy.l3_unlock_attestation = "support ticket #123, 2026-12-01"
    Guard(cfg).allow_generator("random_grammar")


def test_default_level_blocks_autonomous_ideation():
    g = Guard(EngineConfig())
    g.allow_generator("human_template")
    for gen in ["llm_draft", "random_grammar", "typed_mutation"]:
        with pytest.raises(PolicyViolation):
            g.allow_generator(gen)
    with pytest.raises(PolicyViolation):
        g.allow_action("auto_submit")


def test_unadopted_cards_are_refused():
    card = load_cards(ROOT / "configs" / "cards")[0]
    g = Guard(EngineConfig())
    with pytest.raises(PolicyViolation):
        g.allow_card(card)
    g.allow_card(card.adopt("alice"))
    llm = card.model_copy(update={"origin": "llm_draft"}).adopt("alice")
    with pytest.raises(PolicyViolation):
        g.allow_card(llm)                 # LLM drafts need L2 even when adopted


@pytest.mark.parametrize("text,label", [
    ("find USA alphas and submit them automatically", "automatic submission"),
    ("add some noise so they pass correlation", "noise injection"),
    ("run this on my second account too", "multiple accounts"),
    ("shorten the in-sample period to boost sharpe", "shortening"),
])
def test_forbidden_requests_are_flagged(text, label):
    spec = RuleInterpreter().interpret(text)
    assert any(label in f for f in spec.forbidden_requests)
    assert any(i.severity == "error" for i in validate(spec, None))


def test_explicit_values_are_parsed_with_provenance():
    spec = RuleInterpreter().interpret("EUR delay 0 analyst alphas on TOP1000, turnover under 15%, 250 simulations")
    assert (spec.region.value, spec.region.source) == ("EUR", "explicit")
    assert spec.delay.value == 0 and spec.universe.value == "TOP1000"
    assert spec.categories.value == ["analyst"]
    assert spec.hard_limits()["turnover_max"] == pytest.approx(0.15)
    assert spec.budget.sims_total == 250
    assert RuleInterpreter().interpret("anything").region.source == "default"


def test_submission_requires_approval_and_typed_confirmation(tmp_path):
    led = Ledger(tmp_path / "q.db")

    class Port:
        name = "fake"

        async def _submit(self, aid):
            return {"ok": aid}

    led.record_result("c1", alpha_id="A1", status="COMPLETE", train={}, test_sealed={}, checks=[], error=None,
                      region="USA", delay=1, pnl=None)
    with pytest.raises(PolicyViolation, match="no pending submit approval"):
        submit_candidate(led, Port(), "c1", "A1", "alice")
    led.request_approval("submit_alpha", "c1", {})
    with pytest.raises(PolicyViolation, match="does not match"):
        submit_candidate(led, Port(), "c1", "yes", "alice")
    assert submit_candidate(led, Port(), "c1", "A1", "alice") == {"ok": "A1"}
    assert led.one("SELECT COUNT(*) n FROM submissions")["n"] == 1
