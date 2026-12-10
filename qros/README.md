# qros — Quantitative Research OS for WorldQuant BRAIN (proof of concept)

A governed, typed, statistically gated alpha research engine. One entry point takes a plain-English
objective ("EUR fundamental alphas, turnover under 20%, 300 simulations") and runs the full loop:
plan → compile → simulate → gate → diagnose → repair → learn → human approval.

**It runs today, offline**, against FakeBrain: a synthetic market with planted, known alphas and
pure-noise fields, so every claim about the engine's logic is testable. The live BRAIN client is
written to the documented API pattern but has not yet been run against an account (see CLAUDE.md §6).

```bash
uv venv .venv --python 3.13 && uv pip install --python .venv/bin/python -e ".[dev]"
.venv/bin/python -m pytest -q     # 62 tests
.venv/bin/qros demo               # end-to-end offline campaign + dossier
.venv/bin/qros bench              # naive "pass BRAIN checks" vs engine gate, with ground truth
```

What the offline benchmark shows (`qros bench --budget 250`, seed 7; synthetic data, so it says
nothing about live BRAIN returns):
- Naive acceptance (all BRAIN checks pass) accepted 17 alphas from 91 simulations, many of them
  variants of the same idea (mean pairwise PnL correlation 0.26).
- The engine sent 2 finalists to the human inbox, from two different planted effects and mutually
  orthogonal (PnL correlation 0.03), and put 1 near-miss on the watchlist (failed only the
  deflated-Sharpe bar). No false discoveries; the noise-control card spent 40 simulations and
  produced nothing. Runs are deterministic (tested).
- Null calibration: among 10,000 pure-noise strategies, 35 clear Sharpe ≥ 1.25 in-sample; the
  deflated-Sharpe gate accepts 0. The expected best noise Sharpe (1.73) matches the report's tables.

Read `CLAUDE.md` before extending; it contains the invariants, module map, verification protocol
and the phased build plan. Design rationale and evidence: `../reports/WorldQuant BRAIN research engine.md`.

Compliance defaults: autonomy L1 (humans own hypotheses), submission is human-only, Persona
re-authentication pauses the engine for a human, and all platform calls go through one rate-aware port.
