# CLAUDE.md — qros (Quantitative Research OS for WorldQuant BRAIN)

You are extending a WORKING proof of concept. Read this file fully before changing code.
The design rationale and evidence live in `../reports/WorldQuant BRAIN research engine.md`
("the report"); the per-topic research notes are in `../research_notes/WorldQuant BRAIN research engine/`.

## 1. What this is

One governed research loop that turns a plain-English objective into statistically defensible
alpha candidates for a human to approve:

```
objective text ─► ObjectiveSpec (provenance, validated) ─► Guard (autonomy policy)
   ─► adopted hypothesis cards ─► template fill ─► typed IR compiler (parse/typecheck/canon/hash/lint)
   ─► ledger (dedup by h_sim) ─► allocator (Thompson over families) ─► durable broker ─► BrainPort
   ─► ledger records the TRIAL + daily PnL ─► search gate (BRAIN checks + DSR)
        ├─ pass ─► promising ─► validation gate (DSR@final N, PBO, plateau, stability, orthogonality)
        │                       ─► lock-box (single look) + alpha-investing ─► human inbox ─► human submit
        └─ fail ─► diagnose (taxonomy) ─► learned repair (Thompson over repair outcomes) ─► child candidate
```

Deterministic code controls the loop. LLMs (not yet wired in) may only: interpret objectives,
draft hypothesis cards at L2+ for human adoption, sketch templates, explain diagnoses.
LLMs NEVER judge alpha quality, never control the loop, never submit.

## 2. Commands

```bash
cd qros
uv venv .venv --python 3.13 && uv pip install --python .venv/bin/python -e ".[dev]"
.venv/bin/python -m pytest -q            # 62 tests, ~30 s; MUST stay green
.venv/bin/qros demo                      # full offline loop on FakeBrain (~20 s)
.venv/bin/qros bench --budget 250        # ground-truth benchmark: naive BRAIN-checks vs engine gate
.venv/bin/qros compile "rank(gross_profit / assets)"
.venv/bin/qros objective "EUR fundamental alphas, turnover under 20%, 300 simulations"
.venv/bin/qros cards list && .venv/bin/qros cards adopt gross_profitability --by <name>
.venv/bin/qros run "USA delay 1 fundamental alphas, 200 simulations" --backend fake
.venv/bin/qros inbox | dossier <cand_id> | diagnose | ledger-stats | status
```

## 3. Module map (src/qros)

| Module | Responsibility | Status |
|---|---|---|
| `ir/` parser, printer, signatures, typecheck, canon, fingerprint, lint, compiler | Typed Fast Expression IR; the single choke point every generator goes through | working, tested |
| `catalog/model.py` | Fields/operators THIS account can use; content-hashed snapshot | working (live refresh untested) |
| `objective/spec.py` | NL → `ObjectiveSpec` with provenance; forbidden-request detection; validation vs catalog | rule-based working; LLM interpreter TODO |
| `policy/guard.py` | Autonomy levels L0–L3, adoption checks, forbidden actions | working, tested |
| `hypotheses/cards.py`, `configs/cards/*.yaml` | Human-owned hypothesis cards with category-based templates | working; 6 seed cards |
| `generate/fill.py` | Card × catalog × approved grids → compiled candidates in priority order | working |
| `plan/allocator.py` | Top-two Thompson, discounted Beta, hierarchical shrinkage to card mean, saturation | working |
| `execution/broker.py` | Durable job state machine, resume without re-POST, AIMD slots, Persona/quota pause | working, tested |
| `platform/port.py` | `BrainPort` protocol (the ONLY network boundary) | stable |
| `platform/fake.py` + `sim/` | FakeBrain: synthetic market with PLANTED effects + noise, numpy evaluator, BRAIN-like metrics/checks | working |
| `platform/brain_http.py` | Live REST client (documented pattern) | written, NOT run live — see §6 |
| `memory/ledger.py` | Append-only SQLite ledger + PnL store; sealed lock-box; trial accounting | working |
| `evaluate/stats.py`, `evaluate/gate.py` | PSR/DSR, N_eff, CSCV-PBO (+P[OOS loss]), Holm/BH, alpha-investing; 3-stage gate | working, tested |
| `diagnose/taxonomy.py`, `diagnose/repairs.py` | Failure taxonomy (7 layers), whitelisted repairs, learned repair policy | working |
| `campaign/runner.py` | Deterministic orchestrator; family stopping rules; validation + watchlist | working |
| `human/dossier.py`, `human/submit.py` | Decision dossier; the ONLY submission path | working (live submit unverified) |
| `bench.py` | Ground-truth benchmark + null calibration | working |
| `cli.py` | Single entry point | working |

## 4. Invariants — NEVER break these (tests enforce most of them)

1. **No submission without a human.** Only `human/submit.py` may submit, only with a pending
   `submit_alpha` approval created by the validation gate, and only after the human types the alpha id.
   No flag, config value, plugin or LLM output may bypass this.
2. **Every completed simulation is a trial** and is recorded with its daily PnL, including failures,
   repair children and sign flips. The trial counter for a region/delay is never reset or filtered.
3. **Nothing is simulated twice**: candidates are unique on `h_sim` (canonical expression + settings).
4. **Never auto-retry a POST.** Ambiguous writes become `unknown` and are reconciled, not replayed.
   Persist the Location before polling. 429 concurrency → requeue + shrink slots.
5. **The lock-box (testPeriod) is opened once per candidate, only by `Gate.holdout`**, only for
   candidates that passed validation. No search, allocation, repair or tuning code may read
   `test_sealed`. Never tune thresholds by looking at lock-box results.
6. **Generators, repairs, plugins and LLM calls can never write gate code, thresholds or the ledger's
   raw tables.** A gate change may only make the gate STRICTER unless a human edits `configs/engine.yaml`.
7. **Default autonomy is L1** (humans own hypotheses). L3 refuses to start without
   `autonomy.l3_unlock_attestation`. WorldQuant's consultant rules say "DO NOT use automation as a
   source for generating Alpha ideas" [A]; do not weaken this to get more alphas.
8. **Every expression goes through `ir/compiler.compile_expression`** against the account catalog.
   No string-built expression may reach the platform port directly.
9. **Window parameters stay on the approved grid** {5, 20, 60, 120, 252} [A] unless a human edits config.
10. **Forbidden always**: auto-submit, scraping, noise injection to dodge correlation, multiple accounts,
    publishing alphas, shortening the IS period, bypassing Persona.
11. **Only `platform/` touches the network.** Credentials come from env/keyring, never files or logs.
12. **FakeBrain numbers say nothing about live BRAIN.** Use FakeBrain for correctness and relative
    comparisons only; never quote its Sharpe values as expected live performance.

## 5. Definition of done for any change

- `pytest -q` green; new behaviour has a test (unit, or end-to-end on FakeBrain).
- Campaigns stay deterministic for a fixed seed (`test_campaigns_are_deterministic`): order by
  rowid/explicit keys, never by uuids or wall-clock time.
- `qros bench --budget 250`: engine finalists keep `false_discoveries == 0`; `null_calibration`
  keeps `dsr_accepts_ge_0.95 == 0`; finalists' mean pairwise correlation stays < 0.3.
- No new dependency without a reason in the commit message (prefer stdlib/numpy).
- Evidence labels ([A]/[B]/[C]/[D]) on any new platform-specific constant, with a source.

## 6. Going live: verify before trusting (roadmap phase 0)

`platform/brain_http.py` follows the documented request pattern but has never run against an
account. Lines marked `# VERIFY` are assumptions. Before the first live campaign:

1. Read the BRAIN Terms and your consultant agreement (`/profile/agreements`). If you plan any
   L2/L3 use, get written clarification from WorldQuant support on the automation clause.
2. `export QROS_BRAIN_USER=... QROS_BRAIN_PASSWORD=...` (or keyring service `qros-brain`).
3. Build `qros verify-platform` (TODO): `OPTIONS /simulations`, `GET /authentication`, record the
   `X-Ratelimit-*` headers, one known-good simulation, its `/alphas/{id}`, `/check` and `pnl`
   recordset. Save raw responses as fixtures in `tests/contract/` and write contract tests.
4. Confirm and fix in code: `/data-fields` params + pagination, recordset column order and whether
   PnL is cumulative, where train/test stats live when `testPeriod` is set, `/check` shape,
   429 detail codes, the submit endpoint.
5. `qros catalog refresh --backend live --region USA --delay 1 --universe TOP3000`, then a tiny run
   (`--budget 10`), then compare the engine's metrics with the platform UI for those alphas.
6. Set `brain_checks` from `/check` limits for YOUR level (consultants: Sharpe 1.58 D1 [A]).

## 7. How to extend (common tasks)

- **New research idea** → add `configs/cards/<id>.yaml` (mechanism ≥ 100 chars, literature refs,
  templates using `{F1:category}` holes, never hard-coded field ids), then `qros cards adopt`.
- **New operator** → add its signature to `configs/operators.yaml`; if FakeBrain should support
  it, implement it in `sim/evaluator.py` and add it to `SUPPORTED_OPS`; add a typecheck test.
- **New canonicalization rule** → only exact identities; add to `ir/canon.py` and a pair to
  `test_equivalent_forms_share_one_canonical`; the idempotence property test must stay green.
- **New repair** → add an action in `diagnose/repairs.py` + map it in `ACTIONS_FOR`. Repairs
  must never touch statistical-layer failures.
- **New generator (L2/L3)** → implement `propose(ctx, n) -> list[str]` producing expression text,
  register its name in `policy/guard.GENERATOR_MIN_LEVEL`, compile through `generate.fill.compile_candidate`.
- **LLM objective interpreter** → implement `objective.spec.ObjectiveInterpreter` with strict
  structured output into `ObjectiveSpec`; mark fields `inferred` unless the span is in the text;
  keep `RuleInterpreter` as fallback and run the same `validate()`.

## 8. Build roadmap (do these in order; each has an acceptance test)

| Phase | Build | Acceptance |
|---|---|---|
| 0 | `qros verify-platform`, contract fixtures, fix every `# VERIFY` | contract tests pass on recorded fixtures |
| 1 | Live broker hardening: reconcile `unknown` jobs via `/users/self/alphas`; multi-simulation batching (2–10) when entitled; X-Ratelimit-driven daily pacing | kill -9 mid-campaign → resume with 0 duplicate POSTs (live, 10 sims) |
| 2 | `catalog diff` (signatures vs live operators), `;`-statement expressions + string literals (`bucket`) in parser | round-trip + idempotence tests extended |
| 3 | Profile service: pull own ACTIVE alphas' PnL into the orthogonality pool; pyramids from `/users/{id}/activities/diversity` [A]; themes registry `configs/themes.yaml` | low-correlation objective biases allocator away from saturated clusters |
| 4 | LLM layer (Claude API, strict structured outputs, prompt-cached catalog context): objective interpreter; L2 card drafter → inbox for adoption; diagnosis explainer citing ledger ids | drafts never simulated before adoption (test); hallucinated-field rate logged |
| 5 | ONC clustering for N_eff, stationary-bootstrap Sharpe CIs, Ledoit–Wolf Sharpe-difference test for repairs | null-calibration Monte Carlo: false-pass rate ≤ nominal |
| 6 | Surrogate pre-screen (LightGBM on IR features) + QD archive (pyribs) — OFF by default | enabled only if the bench ablation shows gain without higher PBO |
| 7 | Benchmark arms R (random typed grammar), L (LLM-only), G (typed GP) in `bench.py` per docs/BENCHMARK.md | pre-registered report, all arms, Holm-corrected |
| 8 | Tier-2: Postgres + DBOS durable workflows, OpenTelemetry, Streamlit dashboard, read-only MCP server | chaos tests repeated on the new backend |

## 9. Anti-patterns (rejected by the research; do not reintroduce)

- Multi-agent "swarms" or an LLM controller loop: matched-compute studies show no gain; the
  backtest, not reasoning, is the bottleneck (report §B).
- LLM-as-judge of alpha quality (AlphaBench: LLMs are poor factor evaluators).
- Unconstrained Bayesian optimisation over windows/constants (WorldQuant lists it as overfitting [A]).
- Lowering DSR/PBO thresholds because "too few alphas pass": add evidence (longer IS, fewer trials,
  better hypotheses) instead. Near-misses go to the watchlist, never to submission.
- Learning from lock-box results (turns out-of-sample data into in-sample data).
- Volume over diversity: the binding constraint on BRAIN is correlation with your own pool.

## 10. Known limitations of this proof of concept

- FakeBrain approximates operator semantics; delay-0 is treated as delay-1; no multi-simulation.
- Live client, catalog refresh and submit are unverified against the real API.
- Single process, SQLite; no dashboard; no LLM integration yet.
- Expression syntax: single expressions only (no `;` statements, no string literals).
- Family PBO is computed over all variants of a family including repairs; interpret with P[OOS loss].
