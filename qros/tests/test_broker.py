"""Durable broker: crash recovery without duplicate POSTs, 429 handling, Persona pause."""

import asyncio

import pytest

from qros.execution.broker import Broker, BrokerPaused
from qros.memory.ledger import Ledger
from qros.platform.fake import FakeBrain, FakeConfig
from qros.platform.port import sim_request

SETTINGS = {"delay": 1, "neutralization": "INDUSTRY", "decay": 0, "truncation": 0.08, "region": "USA",
            "universe": "TOP3000", "testPeriod": "P1Y6M"}


def _jobs(broker: Broker, n: int):
    exprs = ["rank(gross_profit / assets)", "rank(est_eps_rev)", "rank(-ts_sum(returns, 5))",
             "rank(news_sentiment)", "rank(cogs / assets)", "rank(revenue / assets)"]
    for i in range(n):
        broker.enqueue(f"c{i}", sim_request(exprs[i], SETTINGS), f"k{i}")


def test_enqueue_is_idempotent(tmp_path, market):
    led = Ledger(tmp_path / "q.db")
    b = Broker(led, FakeBrain(market))
    assert b.enqueue("c0", sim_request("rank(close)", SETTINGS), "same-key")
    assert b.enqueue("c0", sim_request("rank(close)", SETTINGS), "same-key") is None


def test_restart_resumes_polling_without_reposting(tmp_path, market):
    led = Ledger(tmp_path / "q.db")
    port = FakeBrain(market, FakeConfig(polls_until_done=3))
    b = Broker(led, port)
    _jobs(b, 2)
    # simulate a crash right after the POSTs were persisted (state=submitted, location saved)
    for job in led.q("SELECT * FROM sim_jobs"):
        handle = asyncio.run(port.create_simulation(__import__("json").loads(job["body"])))
        led.db.execute("UPDATE sim_jobs SET state='submitted', location=? WHERE job_id=?", (handle.location, job["job_id"]))
    posts_before = port.post_count
    done = []
    b2 = Broker(led, port)  # "new process"
    asyncio.run(b2.run(done.append))
    assert port.post_count == posts_before        # zero duplicate POSTs
    assert len(done) == 2 and all(r.ok for r in done)


def test_mid_post_crash_marks_unknown_and_never_reposts(tmp_path, market):
    led = Ledger(tmp_path / "q.db")
    port = FakeBrain(market)
    b = Broker(led, port)
    _jobs(b, 1)
    led.db.execute("UPDATE sim_jobs SET state='posting'")
    Broker(led, port)  # recovery on construction
    assert led.one("SELECT state FROM sim_jobs")["state"] == "unknown"
    asyncio.run(Broker(led, port).run(lambda r: None))
    assert port.post_count == 0


def test_concurrency_limit_requeues_and_shrinks_slots(tmp_path, market):
    led = Ledger(tmp_path / "q.db")
    port = FakeBrain(market, FakeConfig(slots=1, polls_until_done=2))
    b = Broker(led, port, slots=3, slots_max=3)
    _jobs(b, 4)
    done = []
    asyncio.run(b.run(done.append))
    assert len(done) == 4 and all(r.ok for r in done)
    assert b.slots == 1                              # learned the account limit (AIMD)
    assert port.post_count == 4                      # rejected POSTs were not counted as accepted


def test_persona_pauses_and_resumes(tmp_path, market):
    led = Ledger(tmp_path / "q.db")
    port = FakeBrain(market, FakeConfig(persona_every=2))
    b = Broker(led, port, slots=1)
    _jobs(b, 4)
    done = []
    with pytest.raises(BrokerPaused):
        asyncio.run(b.run(done.append))
    assert led.one("SELECT kind FROM approvals WHERE status='pending'")["kind"] == "persona_reauth"
    port.complete_persona()
    port.cfg.persona_every = None
    asyncio.run(Broker(led, port, slots=1).run(done.append))
    assert len(done) == 4


def test_platform_validation_error_is_reported_not_retried(tmp_path, market):
    led = Ledger(tmp_path / "q.db")
    port = FakeBrain(market)
    b = Broker(led, port)
    b.enqueue("bad", sim_request("rank(not_a_field)", SETTINGS), "kbad")
    done = []
    asyncio.run(b.run(done.append))
    assert done[0].ok is False and done[0].layer == "platform"
    assert led.one("SELECT state FROM sim_jobs")["state"] == "error"
