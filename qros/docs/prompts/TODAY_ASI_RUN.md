# Prompt for Claude Code: today's ASI run (3 ATOM + 1 Power Pool, lowest prod)

Paste everything below the line into Claude Code, opened in the repository root.

---

**This is time-critical: I need submittable alphas from TODAY's run to stay competitive.**
The target is the current ASI theme: **3 ATOM alphas + 1 pure Power Pool alpha** (ATOM and Power
Pool alphas count toward the ASI theme), with the **lowest prod correlation possible**: under 0.4
as a hard gate, then lowest first.

Read `CLAUDE.md` first. Work fast, and build ONLY what today's run needs. Skip everything else in
the roadmap until tomorrow.

## Non-negotiable, even under time pressure

- Do NOT lower the statistical gate (DSR, PBO, plateau, lock-box) or the BRAIN checks to get more
  alphas. If fewer than 4 genuine finalists exist, tell me; never pad with near-misses.
- No noise injection, tiny constants or sign games to dodge correlation. No shortening the IS period.
- Do not adopt cards for me, and do not submit or tag anything yourself. I adopt the cards, I
  submit, and I finish Persona re-authentication when the broker pauses.
- Only the official API, within its rate limits; no scraping.

## Timeline: keep moving, report briefly at each checkpoint

### Step 1: mini phase 0 (at most 5 simulations, about 45 min)

Build a minimal `qros verify-platform` and confirm on my account:
- ASI access, the best ASI universe, the neutralization enum, and the `maxTrade` key and values;
- the exact check names for ATOM, Power Pool, POWER_POOL_CORRELATION, robust universe, Japan
  robustness, investability and 2Y Sharpe;
- the prod-correlation endpoint and its rate limit;
- my concurrency limit, daily simulation quota and its reset time (`X-Ratelimit-*`),
  MULTI_SIMULATION permission, and today's remaining submission slots;
- the current ASI theme from the Themes page or API. I write its rules into
  `configs/themes.yaml` if the API does not expose them; never guess them.

Fix the `# VERIFY` lines you confirmed. **Checkpoint 1:** a report of at most 10 lines, then continue
unless something blocks the run.

**Fallback:** if prod correlation is not available through the API, continue anyway. In step 5,
list the alpha ids so I can read prod correlation in the BRAIN UI.

### Step 2: minimal build, each item with a FakeBrain test (about 2 h)

1. ASI settings: `maxTrade: "ON"` always; COUNTRY and EXCHANGE in the neutralization options and
   the repair ladder.
2. Target profiles in lint:
   - **ATOM**: all non-grouping fields from ONE dataset (`inst_pnl` counts as pv1); must pass
     the regular IS checks plus the 2Y Sharpe check.
   - **POWER_POOL**: Sharpe ≥ 1.0; ≤ 8 operators (`ts_backfill` and `group_backfill` not
     counted); ≤ 3 non-grouping fields; POWER_POOL_CORRELATION < 0.5. Every Power Pool candidate
     must ALSO satisfy ATOM.
3. A `same_dataset` option in `generate/fill.py`, so one candidate's fields all come from one dataset.
4. Objective parsing: "atom", "power pool", "prod correlation under X" → `prod_corr_max`.
5. A prod-correlation stage after validation, finalists only, one call at a time with Retry-After.
   A finalist that fails gets at most 2 decorrelation repairs (CROWDING or STATISTICAL risk
   neutralization, or regroup by country/subindustry), each counted as a trial.
6. Concurrency: set `slots_initial` and `slots_max` to the limit measured in step 1; use
   multi-simulation batching (2–10 per POST) if I have the permission. Raise the daily cap to
   80% of my remaining quota.

`pytest -q` must stay green. **Checkpoint 2:** one line saying "build done, tests green".

### Step 3: data and cards (about 20 min, then wait for me)

- `qros catalog refresh --backend live --region ASI --delay 1 --universe <best universe>`
- Rank the ASI datasets by crowding (lowest alpha count / user count, highest pyramid
  multiplier). Show the top 10 with their categories and field counts.
- For the 6 least-crowded datasets that fit a known mechanism, draft one card skeleton each in
  `configs/cards/asi_*.yaml`:
  - `origin: llm_draft`, `adopted_by: null`;
  - single-dataset templates using `same_dataset`, windows from {20, 60, 120, 252},
    `group_rank` by subindustry or country;
  - a mechanism in plain English of 100+ characters (it becomes the Power Pool rationale).
  - Avoid price-volume reversal and momentum: they are the most crowded, so prod correlation runs high.
- **Checkpoint 3: STOP.** Show me the cards. I will edit and adopt 5–7 of them with
  `qros cards adopt <id> --by <me>`. Because drafts are LLM-originated, set
  `autonomy.level: L2_LLM_ASSISTED` in `configs/engine.yaml` only for cards I have adopted. Do
  not unlock L3.

### Step 4: the run (I start it; you watch)

```bash
qros run "ASI delay 1 ATOM and Power Pool alphas, prod correlation under 0.4, 200 simulations" --backend live
```

Monitor the run. If the broker pauses for Persona, tell me immediately with the URL. If quota or
time runs short, stop new simulations early: a smaller run with honest finalists beats a run that
dies mid-way.

### Step 5: pick the four

Add and run `qros pick --atom 3 --power-pool 1`, choosing from finalists only:
- **Power Pool slot**: the finalist meeting the Power Pool rules with the lowest
  POWER_POOL_CORRELATION and prod correlation.
- **ATOM slots**: the 3 finalists with the lowest prod correlation, keeping pairwise PnL
  correlation < 0.5 among all four, and preferring different datasets.
- For each pick, print a submission order, the dossier, the checks, prod and Power Pool
  correlation, and a rationale of 100+ characters ready to paste.
- If fewer than 4 qualify, list what exists and the best next step. Never fill a slot from the
  watchlist.

I submit each one with `qros submit <id> --by <me>` and set the ATOM / Power Pool / theme tags in
the BRAIN UI.

### Step 6: before I sleep

Commit everything (one commit per step), update CLAUDE.md with the new commands, and write
`docs/RUN_LOG_<date>.md`: simulations used, failure codes, finalists, prod values, picks, and
what to change in tomorrow's run.
