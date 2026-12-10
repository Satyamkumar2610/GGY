# Prompt for Claude Code: ASI Power Pool + ATOM alphas with low prod correlation

Paste everything below the line into Claude Code, opened in the repository root.

---

Read `CLAUDE.md` fully, then `docs/research/notes/brain_platform.md` sections 4–8 and
`docs/research/REPORT.md` sections A, E, F and G. Every invariant in CLAUDE.md §4 stays in
force. If any instruction below conflicts with them, the invariant wins: stop and tell me.

## Goal

Extend the qros pipeline so that one objective such as

> "ASI delay 1 Power Pool and ATOM alphas, prod correlation under 0.4, 300 simulations"

runs a campaign whose finalists:
1. satisfy the **ASI** region rules,
2. qualify for **Power Pool** and/or **ATOM**, as requested,
3. have **prod correlation < 0.4**. This is my own target, stricter than the platform's 0.7
   prod rule and 0.5 Power Pool rule,
4. still pass the existing statistical gate (DSR, PBO, plateau, stability, lock-box).

Never lower the statistical gate to get more of these. Fewer, genuine alphas is the correct outcome.

## Rules as researched (mirror of the official docs, June 2026 — verify all of them in phase 0)

- **ASI**: Max Trade must be ON [A]. Use COUNTRY / EXCHANGE neutralization options for ASI [A].
  Extra tests: Robust Universe (retain ≥ 90% of returns and Sharpe), Japan Robustness
  Sharpe ≥ 1, investability (maxTrade ON, or IC Sharpe > 0.7 × Sharpe) [A]. ASI MINVOL1M
  sub-universe ratio 0.295 [A]. Universes include MINVOL1M, ILLIQUID_MINVOL1M, TOP500, MINVOL10M.
- **Power Pool**: Sharpe ≥ 1.0; ≤ 8 operators (`ts_backfill`, `group_backfill` not counted);
  ≤ 3 non-grouping data fields; POWER_POOL_CORRELATION < 0.5 (or 10% higher Sharpe); turnover,
  sub-universe and robust tests pass; a ≥ 100-character human-readable Idea/Rationale [A].
  Quota after 3 months: ≤ 10 pure Power Pool alphas per month, ≤ 1 per day [A].
  **Conflict [D]**: one page says Power Pool is "USA Delay 1"; another lists quota scopes across
  many regions. Whether ASI Power Pool exists for my account is UNKNOWN until verified.
- **ATOM**: single dataset (grouping fields excluded; `inst_pnl` counts as pv1); may skip the
  IS Ladder Sharpe test; must pass regular IS tests and the 2Y Sharpe test [A].
- **Prod correlation**: computed server-side against all BRAIN alphas; consultants only [A].
  The correlation endpoints allow about one in-flight calculation per account [B]. Window and
  method are undocumented.
- **Tagging** an alpha as Power Pool via `PATCH /alphas/{id}` is plausible but unverified [D].

## Phase 0 — verify on my account first (spend at most 10 simulations)

Build `qros verify-platform` if it does not exist yet (CLAUDE.md §6). Then verify and record
fixtures under `tests/contract/` for:
1. ASI entitlement: `OPTIONS /simulations` — regions, ASI universes, neutralization enum,
   maxTrade/maxPosition keys and allowed values.
2. One simulation each of a simple ASI fundamental alpha with maxTrade ON: its `/alphas/{id}`,
   `/alphas/{id}/check` (record the exact check names for Power Pool, ATOM, robust universe,
   Japan robustness, investability, 2Y Sharpe) and the pnl recordset.
3. Whether the check response shows Power Pool / ATOM eligibility for ASI at all.
4. The prod-correlation endpoint path, response shape and rate limit (headers, 429 detail).
5. `OPTIONS /alphas/{id}`: is there a supported way to set the Power Pool / ATOM tag?
6. Dataset metadata available from the API for crowding: alpha count, user count, value score,
   pyramid multiplier (field names as returned).

**STOP after phase 0** and report to me which rules are confirmed, which differ from the list
above, and whether ASI Power Pool is available to me. Do not build phases 1–4 against
unconfirmed behaviour; mark anything still unverified `# VERIFY [D]` in code.

## Phase 1 — target profiles (compile-time constraints)

- Add `configs/profiles/{asi,power_pool,atom}.yaml` and a `TargetProfile` model; an objective may
  combine several, and the strictest value wins.
- `ir/lint.py`: profile-aware rules: distinct operator count excluding backfills; non-grouping
  field count; **single-dataset** check for ATOM using `catalog.fields[f].dataset`, with the
  grouping and `inst_pnl` exceptions.
- `generate/fill.py`: add `same_dataset: true` support on templates and holes, so ATOM candidates
  draw every field from one dataset. Skip combinations that would violate a profile before
  compiling them.
- Settings: make `base_settings` region-aware (ASI → `maxTrade: "ON"`); make the neutralization
  options and the repair ladder region-aware (ASI adds COUNTRY, EXCHANGE).
- `objective/spec.py`: parse "power pool", "atom", "prod correlation under/below X" (into a hard
  constraint `prod_corr_max`), and theme names (validated against `configs/themes.yaml`, which I
  fill in by hand; never guess theme rules).

## Phase 2 — prod-correlation gate and decorrelation

- `platform/brain_http.py`: add `correlation(alpha_id, kind)` for `self|prod` (and Power Pool if
  it exists), with a **single-flight lock** plus a minimum interval from config. Handle Retry-After.
- `platform/fake.py`: add a synthetic "everyone else's" alpha pool (crowded variants of the
  planted signals plus noise), so prod correlation is testable offline, and a
  POWER_POOL_CORRELATION check.
- `evaluate/gate.py`: add stage **prod**, run only for candidates that passed validation and
  BEFORE the lock-box look: fail if prod correlation ≥ `prod_corr_max`. Record the value in the
  dossier.
- Allocator feedback: a family whose finalists fail prod correlation becomes "crowded"; down-weight
  it with the existing saturation mechanism. Up-weight under-used ASI datasets using the
  phase-0 metadata (low alpha/user count, high pyramid multiplier) through the card or arm
  prior. Never filter on in-sample performance here.
- Allowed decorrelation repairs (each one is a counted trial): CROWDING or STATISTICAL risk
  neutralization; regroup by a different group field; a different field from the SAME card and
  dataset. **Forbidden**: noise injection, tiny constants, sign games, shortening the IS period.

## Phase 3 — ASI idea cards (I own the ideas)

Draft 6–10 ASI card **skeletons** in `configs/cards/asi_*.yaml`. Base them on published
mechanisms from the research notes (`quant_finance_foundations.md`), choosing those that suit
under-used ASI datasets and single-dataset (ATOM) construction. For each card:
- `origin: llm_draft` and `adopted_by: null`;
- a mechanism of at least 100 characters, in plain English, usable as the Power Pool rationale;
- literature references.

Do NOT adopt them or simulate them. List them for me; I will edit and adopt the ones I believe.
(At the default autonomy L1, drafted cards cannot run until I adopt them. That is intended.)

## Phase 4 — dossier, submission, tests

- Dossier: add an eligibility checklist with values: ASI tests, Power Pool rules, ATOM rules,
  prod correlation, and the rationale text ready to paste.
- `human/submit.py`: if phase 0 found a supported tagging endpoint, set the Power Pool / ATOM tag
  only inside the existing human-confirmed submit flow, after the typed confirmation. Otherwise,
  print the manual steps.
- Tests (FakeBrain): profile lint; ATOM single-dataset filling; ASI settings include maxTrade ON;
  objective parsing of power pool / atom / prod limits; prod gate rejects crowded finalists;
  single-flight correlation calls; decorrelation repairs never produce forbidden patterns;
  determinism preserved.
- `qros bench`: report, per policy, the share of finalists passing prod < 0.4 on the synthetic pool.

## Definition of done

- `pytest -q` green, including all existing tests; CLAUDE.md §5 benchmark thresholds still hold.
- `qros run "ASI delay 1 Power Pool and ATOM alphas, prod correlation under 0.4, 300 simulations" --backend fake`
  completes and its dossiers show the eligibility checklist.
- CLAUDE.md updated (module map, invariants, new commands).
- Then a first live run with `--budget 50` that I start myself. Report: simulations used,
  failure codes, finalists, prod-correlation values, and what to change next.

Work in small commits, one phase per commit, and stop for my review after phases 0 and 3.
