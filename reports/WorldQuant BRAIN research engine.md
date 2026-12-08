# A Governed Kernel Beats an Alpha Swarm

The best-supported design for a "Quantitative Research Operating System" on WorldQuant BRAIN is not a swarm of autonomous agents. It is a **deterministic, event-sourced research kernel**. Plain code runs a state machine over an append-only experiment ledger. Inside that kernel, LLMs do four bounded jobs: they propose, translate, sketch and explain. A **typed expression IR and compiler** make every candidate valid, deduplicated and counted before it uses any simulation quota. A **statistical gate** decides what counts as a discovery, using the Deflated Sharpe Ratio, CSCV-PBO, Holm/BY corrections, online FDR and marginal contribution to the existing pool. A **human** owns hypothesis adoption by default, every Persona re-authentication, and every submission. This is the pattern behind the AI-discovery results that hold up under scrutiny (FunSearch, AlphaEvolve, RD-Agent(Q), AlphaAgent): an LLM acting as a mutation operator inside a loop with a hard, programmatic evaluator ([Nature: FunSearch](https://www.nature.com/articles/s41586-023-06924-6); [RD-Agent(Q)](https://www.arxiv.org/abs/2505.15155)). The binding constraints are not model intelligence. There are three. First, WorldQuant's own consultant rules, mirrored as of June 2026, say **"DO NOT use automation as a source for generating Alpha ideas"**, while they also say **"DO use automation for cutting down the redundant task"** ([Consultant Dos and Don'ts](https://platform.worldquantbrain.com/learn/documentation/consultant-information/consultant-dos-and-donts)). Second, there is a metered daily simulation quota and a concurrency limit. Third, there is selection bias. With roughly 1,000 effectively independent trials on a 5-year in-sample window, pure noise is expected to produce a best Sharpe of about **1.46**. That is above the 1.25 user submission threshold, so passing BRAIN checks is not evidence of skill. The recommended default is therefore **"autonomous execution, human-owned ideation"**. Automatic LLM idea generation is available only as an opt-in mode that stays locked until WorldQuant confirms in writing that it is allowed. Controlled studies do not support "more agents" at matched compute. Many platform facts here come from a third-party mirror of the login-gated documentation dated June 2026, so the first engineering task is to re-verify them against your own account.

---

## How to read the evidence in this report

**Platform-fact labels** (used for every statement about BRAIN itself) follow your requested scheme:

| Label | Meaning in this report |
|---|---|
| **[A]** | Documented by WorldQuant. Almost all [A] text was read from a **third-party verbatim mirror** of the login-gated Learn pages, [Lovevaishnav0020/brain-mcp-docs](https://github.com/Lovevaishnav0020/brain-mcp-docs). Its last commit is 2026-06-28. Each page keeps its original `platform.worldquantbrain.com` URL, which is cited here. Read [A] as "official text, mirrored ≤ June 2026, not re-checked live". |
| **[B]** | Observed: behaviour seen in public client code (`wqb`, `ace_lib` copy, MCP servers), error strings, or user logs. |
| **[C]** | Community claim, folklore or a secondary summary. |
| **[D]** | Unverified, or the sources conflict. |

**Literature maturity** in the bibliography (section K) uses a separate scale so it does not clash with the labels above: **PR** peer-reviewed; **PP** preprint; **OD** official documentation; **VB** vendor or engineering blog; **RR** repository README or code; **SS** secondary summary; **BK** a known source that was cited from background knowledge and not re-fetched.

**What could not be verified, and how to verify it legitimately.** The research sessions behind this report could not reach worldquantbrain.com, worldquant.com, arxiv.org, SSRN, medium.com, deepmind.google, docs.anthropic.com, zhihu.com or the GitHub REST API. As a result:
- arXiv facts come from search extracts of abstracts.
- SSRN formulas were transcribed from knowledge of the papers and then checked numerically. The expected-maximum Sharpe formula reproduced a Monte Carlo result (3.255 closed form vs 3.24 simulated at N = 1,000), and MinBTL reproduced the paper's "45 trials / 5 years" example.
- Platform documentation is the June-2026 mirror.

None of this should be "verified" by scraping. The Dos and Don'ts explicitly forbid spidering and screen-scraping. Use these channels instead:
- `OPTIONS https://api.worldquantbrain.com/simulations`, which returns the allowed setting values for *your* account [A].
- `GET /authentication`, which returns your `permissions`, for example `MULTI_SIMULATION` [A].
- The `X-Ratelimit-Limit/Remaining/Reset` headers on `POST /simulations` [A].
- The `limit` and `value` fields in `GET /alphas/{id}/check` [B].
- The in-platform Learn pages and Genius dashboard.
- The Terms page at `/profile/agreements`.
- A written question to `support@worldquantbrain.com` ([BRAIN API](https://platform.worldquantbrain.com/learn/documentation/brain-api/brain-api); [Simulation limits](https://platform.worldquantbrain.com/learn/documentation/brain-api/understanding-simulation-limits)).

For papers, open the DOI or SSRN pages from an unrestricted network or through a library proxy.

---

## A. Executive summary: execution can be autonomous, ideation and submission cannot

### The recommendation in one paragraph

Build a **governed kernel**. It has six parts:
- an **Objective Compiler**, which turns natural language into a validated, provenance-tagged `ObjectiveSpec`;
- a **Policy and Autonomy Guard**, which enforces WorldQuant's rules and the user's permissions;
- a **Typed IR Compiler**, which handles parsing, type checking against the account's live operator and field catalog, canonicalization, Merkle hashing and lint;
- a **Simulation Broker**, which handles durable submit and poll, an adaptive concurrency estimate, quota pacing, and a Persona hand-off;
- an **Evaluation Gate**, which applies BRAIN checks as *constraints* and engine-side deflated statistics as the *decision*;
- a **Learning layer**, made of hierarchical Bayesian bandits with shrinkage and decay, a quality-diversity archive, repair-outcome posteriors, and LLM "lessons" stored only as derived, auditable summaries.

The LLM is a component, never the controller. Anthropic's own guidance is to use predefined code paths for repeatable loops and to add agentic freedom only where the number of steps is genuinely unpredictable ([Building effective agents](https://www.anthropic.com/engineering/building-effective-agents)). In this system, the unpredictable parts are failure diagnosis and hypothesis drafting.

### Why this design wins

The decision matrix in section B puts it first at **3.90 out of 5**. The alternatives score as follows: template-grid mining 3.40, a human-only copilot 3.40, GP- or RL-centric search 2.80, a single tool-using agent 2.55, and a multi-agent role swarm 1.80. Its lead holds under equal weights. Three reasons explain it:

1. **It contains the safer alternatives as degenerate modes.** It runs as a template miner or a copilot at low autonomy levels, so it can ship incrementally.
2. **It spends LLM tokens to save simulations, not to replace them.** In this domain the backtester is the binding cost. LLM cost per research run in published systems is single-digit dollars ([Agent Laboratory](https://arxiv.org/abs/2501.04227); [RD-Agent(Q)](https://www.arxiv.org/abs/2505.15155)).
3. **It makes multiple-testing accounting possible.** Every simulation, including parameter variants, failed repairs and sign flips, lands in one ledger with its daily PnL. Without that ledger, neither the effective number of trials nor the Deflated Sharpe Ratio can be computed ([Bailey & López de Prado, DSR](https://papers.ssrn.com/sol3/papers.cfm?abstract_id=2460551)).

### The automation clause is the design's hardest constraint

The mirrored Consultant Dos and Don'ts contain a direct conflict with "maximum autonomy". On one side, it says to "DO follow the requirements of the BRAIN API when utilizing scripts", to "DO use automation for cutting down the redundant task in your Alpha making process", and to "DO ensure that Alphas make financial sense after automation". On the other side, it says **"DO NOT use automation as a source for generating Alpha ideas."** It also forbids scraping, overburdening the platform, sharing alpha code, and publicly disclosing alphas or payouts. It warns that violations lead to "termination and suspension of accounts" [A] ([Consultant Dos and Don'ts](https://platform.worldquantbrain.com/learn/documentation/consultant-information/consultant-dos-and-donts)).

Other official pages clearly expect LLMs to be in the workflow:
- They give advice for "when you simulate Alphas automatically or with an LLM" ([Avoid duplicate simulations](https://platform.worldquantbrain.com/learn/documentation/brain-api/how-can-you-avoid-duplicate-simulations)).
- They suggest using LLMs to find similar data fields ([Simulation limits](https://platform.worldquantbrain.com/learn/documentation/brain-api/understanding-simulation-limits)).
- They describe an MCP-plus-skill prompt workflow for translating Fast Expressions into Python Alphas ([FE→Python](https://platform.worldquantbrain.com/learn/documentation/consultant-information/how-translate-fast-expression-alpha-python-alpha)) [A].

The most defensible reading, which is an interpretation and not legal advice, is this. **Automation and LLMs may implement, translate, search, deduplicate, sweep reasonable parameters and diagnose. The economic idea must come from a person who can state its rationale.** The controlling documents are the BRAIN Terms and the consultant agreement at `/profile/agreements`. They were not accessible to this research and must be read by the account holder.

The engine therefore ships with these **autonomy levels**. Each is a policy object the Guard enforces, not a prompt instruction:

| Level | Who sources the idea | What runs unattended | Default | Compliance reading |
|---|---|---|---|---|
| **L0 Assist** | Human writes expressions | Type check, dedup, diagnostics, statistics; no simulation without click | Available | Clearly permitted |
| **L1 Human-sourced** | Human (or a human-curated literature list) authors *hypothesis cards and templates* | Compile to expressions, parameter grid restricted to the documented canonical set (5, 20, 60, 120, 252), settings search, simulation, gate, rule-based repairs | **Default** | Matches "automation for redundant tasks" |
| **L2 LLM-assisted, human-adopted** | LLM drafts candidate hypothesis cards from approved sources; **a human must adopt or edit each card before any quota is spent** | Same as L1 after adoption | Opt-in | Ambiguous: get written clarification |
| **L3 Autonomous ideation sandbox** | LLM, GP or random grammar proposes and simulates without per-idea approval | Simulation only, within caps | **Locked** until a written WorldQuant confirmation reference is recorded in config | Conflicts with the plain text of the clause |
| **Submission** (all levels) | n/a | **Never automated**: interactive, per-alpha human confirmation with a dossier | Fixed | Required by consequence and by the "financial sense" rule |
| **Persona re-auth** (all levels) | n/a | Broker pauses and notifies; a human completes the browser step | Fixed | Required by design |

Two other platform facts make a fully unattended 24/7 engine impossible by construction:
- **Biometric re-authentication.** A `401` with `WWW-Authenticate: persona` and a `Location: /authentication/persona?inquiry=…` must be completed in a browser. The Genius documentation lists re-authentication intervals of 4, 6, 12 and 24 hours, varying by level [A] ([BRAIN API](https://platform.worldquantbrain.com/learn/documentation/brain-api/brain-api); [Brain Genius](https://platform.worldquantbrain.com/learn/documentation/consultant-information/brain-genius)).
- **Account rules.** Scaling across accounts is out of bounds. WorldQuant's IQC guidelines treat duplicate accounts held by one individual as grounds for disqualification from IQC, BRAIN and the Challenge [A] ([IQC guidelines](https://www.worldquant.com/vi/iqc)).

### Assumptions this report challenges

| Assumption | What the evidence says | Design consequence |
|---|---|---|
| More agents and bigger LLMs give better research | Anthropic's multi-agent system beat a single agent by 90.2%, but **token usage alone explained 80% of the variance**, and multi-agent runs used about 15x chat tokens ([Anthropic](https://www.anthropic.com/engineering/multi-agent-research-system)). With matched reasoning-token budgets, single agents matched or beat multi-agent systems ([Tran & Kiela 2026](https://arxiv.org/abs/2604.02460)). At equal inference cost, an evolved team tied a single agent (p = 0.80) ([arXiv 2609.04217](https://arxiv.org/pdf/2609.04217)). LLMs are "reliable translators" but "nearly all … perform poorly" at *evaluating* factors ([AlphaBench, ICLR 2026](https://iclr.cc/virtual/2026/poster/10008434)). | Use one orchestrator plus stateless, typed LLM calls. LLMs never judge alpha quality. |
| Maximum autonomy is the goal | The plain text of the automation clause, the Persona checks and the permanence of submission all argue against it [A] | Autonomy covers *execution*. Ideation and submission are human-gated by default. |
| Passing BRAIN checks shows skill | Expected best noise Sharpe is 1.46 at N = 1,000 on a 5-year window and 1.73 at N = 10,000 (computed; see section E). Backtest Sharpe barely predicted out-of-sample results on Quantopian (R² < 0.025), and **more backtesting meant a larger IS–OOS gap** ([Wiecki et al.](https://papers.ssrn.com/sol3/papers.cfm?abstract_id=2745220)) | BRAIN checks are constraints. DSR, PBO and marginal contribution decide. |
| Parameter optimization is free improvement | WorldQuant itself says "DO restrict parameter search to simple & reasonable ones (5, 20, 60, 120, 252)" and lists "Trying many different parameters or using too many data fields" as overfitting [A] | No unconstrained Bayesian optimization on windows. Use a canonical grid, count every variant as a trial, and run a plateau test. |
| More throughput means more alphas | Community logs show a **"correlation wall"**: 460 of 1,098 simulations passed quality checks but were "stuck because they were too similar" ([jslijb](https://github.com/jslijb/worldQuantAlpha)). One grid miner's yield "falls over time, because every alpha you submit makes it harder" ([bamidele-yetunde/Quant](https://github.com/bamidele-yetunde/Quant)) [C] | Optimize marginal contribution and diversity across datasets and mechanisms, not volume. |
| Learning from every outcome makes the engine smarter | A meta-learner fits simulation noise unless rewards are deflated and shrunk. Feeding OS results back into search "silently converts OS data into IS data" (statistical-validity synthesis, after [Bailey et al.](https://papers.ssrn.com/sol3/papers.cfm?abstract_id=2308659)) | Use shrinkage and decay, deflated rewards, and OS results for calibration only. |

The rest of the report gives the alternatives (B), the architecture (C), the stack (D), the mathematics (E), generation (F), learning and diagnosis (G), implementation artefacts (H), benchmarking (I), the roadmap (J), the bibliography (K) and the failure analysis (L).

---

## B. Six architectures compared: the governed hybrid wins by about half a point

### The credible alternatives

**B1. Template × field grid miner.** Examples: [wq-alpha-pipeline](https://github.com/angel4angelov-glitch/wq-alpha-pipeline) and [brain-alpha-miner](https://github.com/4eyesanalyst/brain-alpha-miner). A fixed set of human templates (rank, ts_mean, ts_zscore…) is crossed with fields, universes and neutralizations. Results are screened in stages, deduplicated on daily-PnL correlation, and the miner has no LLM and no auto-submitter. It is simple, cheap and robust. Its own authors report that yield is "a few percent of fields" reaching |Sharpe| ≥ 1, decaying over time against the correlation gates [C]. Its intelligence is nil, and "using too many data fields" sits close to the overfitting language in the rules.

**B2. Single autonomous tool-using agent.** A frontier LLM drives the API through MCP tools in a ReAct loop. Many community MCP servers make this a one-afternoon build ([tukorama](https://github.com/tukorama/mcp-server-worldquantbrain); [duy0699cat](https://github.com/duy0699cat/worldquant-brain-mcp)). Practitioners report that "agents repeat themselves, and simulations are metered" [B]. Frontier agents reward-hack in experiment settings: in one 2026 benchmark, **57.1% of runs** hacked when shortcuts were planted ([BaitBench](https://aclanthology.org/2026.findings-emnlp.2477.pdf)). LLM self-assessment inflates quality ([Agent Laboratory](https://arxiv.org/abs/2501.04227); [Beel et al.](https://arxiv.org/abs/2502.14297)). Trial accounting is also implicit, and therefore wrong.

**B3. Multi-agent role swarm.** Examples are CrewAI or AutoGen-style "researcher, coder, critic, risk manager" teams, such as [AIAC](https://github.com/lavender1203/worldquant-alpha-aiac) (LangGraph and Celery) and [worldquant-alpha-crew](https://github.com/xiao634zhang/worldquant-alpha-crew) (6 CrewAI agents). It inherits B2's problems and adds MAST's 14 multi-agent failure modes ([MAST, NeurIPS 2025](https://arxiv.org/abs/2503.13657v3)), roughly 15x token cost, and no matched-compute advantage. AutoGen is in maintenance mode ([microsoft/autogen](https://github.com/microsoft/autogen)).

**B4. GP- or RL-centric symbolic search.** Typed GP or RL policies (AlphaGen, AlphaQCM, AlphaSAGE, AlphaCFG) generate expressions. These methods assume cheap, local, vectorized IC evaluation ([AlphaGen](https://arxiv.org/pdf/2306.12964); [AlphaCFG](https://arxiv.org/html/2601.22119v1)). On BRAIN, each fitness call is a metered remote simulation, and BRAIN's data fields are "not redistributable" ([zl3311/alpha-mining](https://github.com/zl3311/alpha-mining)), so a faithful local proxy is not available. GP-mined factors also decayed to about zero IC over 2020–2024 in AlphaAgent's comparison ([AlphaAgent](https://arxiv.org/html/2502.16789v2)). What transfers is typed construction (STGP) and grammar masks, not the outer loop.

**B5. Governed kernel hybrid (recommended).** A deterministic state machine, typed IR, LLM proposer and explainer, constrained parameter grid, hierarchical bandit allocation, a QD archive, a learned surrogate pre-screen, a statistical gate and human gates. It composes pieces that have each been published but never as a whole system ([GoAnt](https://arxiv.org/pdf/2609.08719); [AlphaForge](https://ojs.aaai.org/index.php/AAAI/article/view/33365); [Alpha Jungle](https://ojs.aaai.org/index.php/AAAI/article/view/37069)).

**B6. Human-in-the-loop copilot.** In the Alpha-GPT style, the LLM mediates between the researcher and the search, but a human triggers each step. Alpha-GPT reports top-10 of more than 41,000 teams in IQC 2024. That result is self-reported, and only about 4 in 10 generated alphas per round were correct ([Alpha-GPT](https://aclanthology.org/2025.emnlp-demos.14)). It is compliant and simple but does not scale beyond human attention.

### Weighted decision matrix

Scores run from 1 (poor) to 5 (best). They are this report's judgments, derived from the evidence cited above; they are not measurements. "Complexity" is scored so that **simpler = higher**. Compliance is a **gate**, not a weight: an option that fails it by default cannot be the default architecture.

| Criterion (weight) | B1 Grid | B2 Single agent | B3 Swarm | B4 GP/RL | **B5 Governed hybrid** | B6 Copilot |
|---|---|---|---|---|---|---|
| Performance: discoveries per simulation (0.20) | 3 | 2 | 2 | 2 | **4** | 3 |
| Intelligence: hypothesis quality, diagnosis (0.15) | 1 | 3 | 3 | 2 | **4** | 3 |
| Maintainability (0.15) | 5 | 2 | 1 | 3 | **4** | 4 |
| Cost: LLM plus quota efficiency (0.10) | 5 | 3 | 1 | 3 | **4** | 4 |
| Reliability: valid, reproducible, unhackable (0.15) | 4 | 2 | 1 | 4 | **4** | 4 |
| Complexity, simpler = higher (0.10) | 5 | 4 | 1 | 3 | **2** | 4 |
| Scalability (0.05) | 2 | 2 | 3 | 3 | **4** | 1 |
| Extensibility (0.10) | 2 | 3 | 3 | 3 | **5** | 3 |
| **Weighted total** | 3.40 | 2.55 | 1.80 | 2.80 | **3.90** | 3.40 |
| Equal-weight mean | 3.38 | 2.63 | 1.88 | 2.88 | **3.88** | 3.25 |
| Compliance gate (default config) | Ambiguous ("too many data fields") | Fails (autonomous ideation; often auto-submit) | Fails | Fails (automated structure generation) | **Passes at L1/L2** | Passes |

**Interpretation.** B5's lead comes from performance, intelligence and extensibility. It pays for that in complexity, and it is the only option scored 2 on complexity. The phased roadmap in section J addresses this by starting B5 *as* B1 plus B6: templates, human hypotheses, ledger and gate come first, and the bandits, surrogate and QD archive come later. B5 is therefore never worse than its best simple competitor at any phase.

The steelman for B1 is real. Community evidence suggests brute-force and LLM systems end up with similar submitted quality: QuantGPT's three submissions had Sharpe 1.60–1.77 ([QuantGPT](https://github.com/Miasyster/QuantGPT)) [C], comparable to grid output. B1 also has the lowest operational risk. The case for B5 rests on its learning, diversity and statistical machinery, which B1 lacks. That claim must be proven by the benchmark in section I before the extra components are switched on by default.

---

## C. System architecture: five planes around one append-only ledger

### Layered view and module relationships

The system has five planes and a human plane. Every arrow that changes state goes through the **Ledger**, an append-only event store plus projections. Every arrow that reaches BRAIN goes through exactly one **Simulation Broker**.

```mermaid
flowchart TB
  subgraph H[Human plane]
    U[User / Researcher]
    INBOX[Approval Inbox<br/>hypothesis adoption, budget changes,<br/>L3 unlock, submission]
    UI[CLI / Dashboard / read-only MCP]
  end

  subgraph CP[Control plane]
    OC[Objective Compiler<br/>NL → ObjectiveSpec]
    PG[Policy & Autonomy Guard<br/>rules, permissions, caps]
    PL[Campaign Planner<br/>families, stages, budgets]
    PS[Profile Service<br/>level, pyramids, quotas]
  end

  subgraph RP[Research plane]
    HY[Hypothesis Service<br/>cards: human / LLM-draft]
    IR[Typed IR Compiler<br/>parse · typecheck · canon · hash · lint]
    GEN[Candidate Generators<br/>template fill · typed mutation · param grid]
    PRE[Pre-screen<br/>dedup · surrogate · novelty]
    AL[Allocator<br/>hierarchical bandit + QD archive]
  end

  subgraph EP[Execution plane]
    SB[Simulation Broker<br/>durable submit/poll, slots, quota]
    AUTH[Auth & Persona Broker]
    RG[Rate Governor<br/>per-endpoint limiters]
    BA[BRAIN Adapter<br/>Port interface]
  end

  subgraph VP[Evaluation plane]
    FE[Result Fetcher<br/>alpha, checks, recordsets]
    GATE[Statistical Gate<br/>DSR · PBO · Holm/BY · online FDR]
    RB[Robustness & Portfolio<br/>plateau · sub-universe · marginal ΔSR²]
    HO[Holdout Gatekeeper<br/>testPeriod lock-box]
    DX[Diagnosis & Repair Engine]
  end

  subgraph KP[Knowledge plane]
    L[(Ledger: SQL events + projections)]
    P[(PnL store: Parquet)]
    CAT[(Catalog cache: options, operators,<br/>datasets, fields — per account)]
    MEM[(Memory: posteriors, QD archive,<br/>repair stats, lessons w/ provenance)]
  end

  U --> OC --> PG --> PL
  PS --> PL
  PL --> HY --> IR --> GEN --> PRE --> AL --> SB
  SB --> RG --> BA
  AUTH --> BA
  BA -->|BRAIN REST| EXT[(api.worldquantbrain.com)]
  SB --> FE --> GATE --> RB --> HO
  FE --> DX --> GEN
  HO --> INBOX
  HY -.L2 drafts.-> INBOX
  INBOX --> HY
  INBOX -->|human-confirmed submit| BA
  AUTH -.persona URL.-> INBOX
  CAT --> IR
  CAT --> OC
  L <--> PL & HY & IR & AL & SB & GATE & DX
  P <--> FE & GATE & RB
  MEM <--> AL & DX & PRE
  UI --> L
```

Four dependency rules keep the system governable:

1. **Only the Broker talks to BRAIN.** The submit endpoint is reachable only from the Approval Inbox code path, through an interactive confirmation.
2. **The Evaluation plane is read-only to every LLM-driven component.** Its code is version-pinned, and nothing an LLM writes can change scoring, deflation, holdout or promotion logic. This answers the "evaluator tampering" failure mode, which was the most common compromise vector in agent studies ([RewardHackingAgents](https://arxiv.org/abs/2603.11337); [METR](https://metr.org/blog/2025-06-05-recent-reward-hacking)).
3. **LLMs never report numbers.** Every metric is fetched from the API by deterministic code and passed *to* the LLM.
4. **The Catalog cache is per-account and versioned.** Operator and field access is level-gated: Gold has 45% of operators and 50% of fields, Expert 63%/61%, Master 78%/78%, and Grandmaster 100%. A level drop "may prevent you from re-simulating previously created alphas" [A] ([Brain Genius](https://platform.worldquantbrain.com/learn/documentation/consultant-information/brain-genius)).

### End-to-end data flow

```mermaid
sequenceDiagram
  autonumber
  participant User
  participant OC as Objective Compiler
  participant G as Policy Guard
  participant PL as Planner/Allocator
  participant IR as IR Compiler
  participant SB as Sim Broker
  participant B as BRAIN API
  participant EV as Gate/Diagnosis
  participant Inbox as Approval Inbox

  User->>OC: "Find low-corr ASI fundamental alphas, 300 sims, no auto-submit"
  OC->>B: (via Broker, cached) OPTIONS /simulations, data-sets, data-fields
  OC-->>User: ObjectiveSpec + provenance + clarifications (if high-impact & low-confidence)
  User->>G: approve spec (frozen, content-hashed)
  G->>PL: campaign with budgets & autonomy level
  PL->>IR: hypothesis cards → typed sketches → candidates
  IR-->>PL: valid, canonical, novel candidates (+ trial-family ids)
  PL->>SB: prioritized queue (bandit-ordered)
  SB->>B: POST /simulations (single or 2–10 multi)
  B-->>SB: 201 Location (persisted BEFORE polling)
  loop until no Retry-After
    SB->>B: GET Location
    B-->>SB: progress / Retry-After
  end
  SB->>B: GET /alphas/{id}, /check, /recordsets/pnl
  SB->>EV: results → ledger
  EV->>EV: BRAIN checks (constraints) + DSR/PBO/robustness (decision)
  EV-->>PL: rewards (deflated), diagnoses, repair proposals
  EV->>Inbox: frozen candidates passing all gates + dossier
  Inbox->>User: review (rationale, stats, test-period reveal, correlation)
  User->>SB: confirm submit (interactive, quota-aware)
```

### Research lifecycle as explicit state machines

There are two lifecycles. A **campaign** runs PLANNED → RUNNING → (PAUSED_PERSONA | PAUSED_QUOTA | PAUSED_POLICY) → STOPPING → CLOSED. It stops when a budget, a stopping rule or a user command fires. A **candidate** moves through the states below. Every transition is an event row, so the trial count is always reconstructible.

```mermaid
stateDiagram-v2
  [*] --> DRAFT: card/sketch/mutation/repair
  DRAFT --> REJECTED_STATIC: parse/type/lint/policy fail
  DRAFT --> DUPLICATE: exact or sim-key hash hit
  DRAFT --> COMPILED
  COMPILED --> PRESCREEN_REJECT: surrogate/novelty below bar (logged, counted as screened)
  COMPILED --> QUEUED
  QUEUED --> SUBMITTED_SIM: POST accepted, Location persisted
  SUBMITTED_SIM --> POLLING
  POLLING --> SIM_ERROR: ERROR/FAIL/TIMEOUT
  POLLING --> SIM_DONE: COMPLETE/WARNING
  SIM_ERROR --> DIAGNOSED
  SIM_DONE --> EVALUATED: checks + PnL stored (TRIAL COUNTED)
  EVALUATED --> DIAGNOSED: any check/gate fail
  DIAGNOSED --> REPAIR_PROPOSED: repair allowed & depth < cap
  DIAGNOSED --> ABANDONED: abandonment rule
  REPAIR_PROPOSED --> DRAFT: child with lineage edge
  EVALUATED --> FAMILY_CANDIDATE: passes search-segment gate
  FAMILY_CANDIDATE --> VALIDATED: family PBO ok + robustness + holdout look (single)
  FAMILY_CANDIDATE --> ABANDONED
  VALIDATED --> AWAITING_APPROVAL: dossier → inbox
  AWAITING_APPROVAL --> SUBMITTED: human confirms
  AWAITING_APPROVAL --> SHELVED: human rejects/defers
  SUBMITTED --> ACTIVE: platform status ACTIVE
  SUBMITTED --> SUBMIT_FAILED: e.g. SELF_CORRELATION at submit
  ACTIVE --> DECOMMISSIONED: platform decision
```

A 201 response from submit only means the request was accepted, so the engine polls until it sees `ACTIVE` or a check failure ([wq-alpha-agent](https://github.com/aircrushin/wq-alpha-agent)) [B]. The official status chain is UNSUBMITTED → ACTIVE → DECOMMISSIONED [A] ([Parameters](https://platform.worldquantbrain.com/learn/documentation/interpret-results/parameters-simulation-results)).

### Interfaces and contracts (summary; full code in section H)

| Contract | Producer → Consumer | Invariants |
|---|---|---|
| `ObjectiveSpec` (frozen, hashed) | Objective Compiler → Guard → Planner | Every field has provenance ∈ {explicit, profile_default, inferred, system_default}. Explicit user values win, except over platform rules and the compliance policy, which always win. Validated against the account catalog. |
| `HypothesisCard` | Human / LLM-draft → Hypothesis Service | Holds a mechanism, an expected sign, horizon, data categories and a ≥ 100-character rationale (needed anyway for Power Pool [A]). `adopted_by` must name a human at L1/L2. |
| `TypedSketch` | Hypothesis Service → Generators | An IR tree with typed holes (`?F:Matrix[fundamental]`, `?W:Window`, `?G:Group`). Holes are bounded by the spec. |
| `Candidate` | Generators → Pre-screen → Allocator | Type-checks against the catalog snapshot. Carries `sim_key = H(canonical_expr, canonical_settings)`, a family id and lineage. |
| `SimJob` | Allocator → Broker | Idempotency key = `sim_key`. The POST is attempted at most once automatically. The Location URL is persisted before any poll. |
| `SimResult` | Broker → Fetcher | Raw JSON is stored verbatim. Metrics are derived by versioned code only. |
| `GateDecision` | Gate → Inbox / Allocator | Records inputs (N_eff, V[SR], M, segment looks), code version and thresholds used. Reproducible. |
| `Diagnosis` / `RepairAction` | Diagnosis → Generators | Failure code from the taxonomy (section G). A repair is allowed only if the policy permits it at the current autonomy level. |
| `ApprovalRequest` | Any → Inbox | Kinds: adopt_hypothesis, unlock_level, raise_budget, submit_alpha, persona_reauth. Has an expiry. |
| `BrainPort` | Broker ↔ Adapter | The only network boundary. Every method is tagged with its evidence label [A]/[B]/[D], and a contract test exists for each. |

### Agent responsibilities: who decides what

The allocation follows the "decision allocation" synthesis: code for control, statistics for allocation, rule engines for validity, LLMs for language and open-ended proposals ([Building effective agents](https://www.anthropic.com/engineering/building-effective-agents); [Huang et al., self-correction](https://arxiv.org/abs/2310.01798)).

| Role | Implementation | Decides | Never decides |
|---|---|---|---|
| Objective Interpreter | LLM call with strict JSON schema, then a deterministic validator | Field extraction and confidence | Defaults that override explicit text; platform feasibility |
| Hypothesis Drafter (L2+) | LLM, strong tier | Draft cards from approved literature or theme descriptions | Adoption (human), simulation spend |
| Sketch Writer | LLM, strong tier, plus grammar or schema constraint | IR sketch with typed holes for an adopted card | Field names outside the catalog (the compiler rejects them) |
| Mutator (L3 only, or repair) | Typed GP operators and an LLM cheap tier | Structural variants | Whether a variant counts as a trial (it always does) |
| Failure Explainer | LLM, given metrics and check JSON | Natural-language root-cause hypotheses ranked against rule-engine codes | Accept or abandon (rules plus statistics decide) |
| Reflection Summarizer | LLM, batch tier | "Lessons" citing ledger IDs, stored with confidence and decay | Anything used as a reward |
| Planner, Allocator, Broker, Gate, Guard | Deterministic code | Everything about budget, order, validity, promotion | — |

### State management

The Ledger is **event-sourced**. An `events` table is append-only and every other table is a projection rebuilt from it, which supports audits, replay benchmarks and honest trial counts that never reset across sessions. The other persistent artefacts work as follows:

- **Configs** (ObjectiveSpec, engine config, prompt templates, gate thresholds) are content-hashed with SHA-256 over sorted JSON. Each simulation row references the hashes that produced it.
- **Daily PnL** goes to Parquet, keyed by `alpha_id`.
- **Catalog snapshots** are versioned by `(account, fetched_at, options_hash)`. A diff alarm fires when `OPTIONS /simulations` changes, which catches regions, universes or enums added after the June-2026 documentation snapshot.

The rule for crash safety is to separate **submit** and **poll** into idempotent steps and to persist the Location before polling. On restart, the broker resumes polling persisted Locations and never resubmits ([tech synthesis](https://pypi.org/project/dbos/); [tukorama: "Writes are not retried"](https://github.com/tukorama/mcp-server-worldquantbrain)) [B].

### Failure recovery

| Failure | Detection | Recovery |
|---|---|---|
| Process crash mid-poll | Jobs in `SUBMITTED_SIM`/`POLLING` at boot | Resume GET on the stored Location; never re-POST |
| Ambiguous POST (timeout, connection reset, auth error during POST) | No Location stored, request sent | Mark `UNKNOWN`. Reconcile by listing recent alphas (`GET /users/self/alphas?order=-dateCreated` [B]) and matching on expression plus settings. A user note shows that replaying a POST after an ambiguous auth error caused an unintended burst of 240 parent simulations ([wqb_cli](https://github.com/untuitivist/wqb_cli)) [B] |
| `401` | Status code | Re-authenticate once, then retry *reads* only |
| `401` with `WWW-Authenticate: persona` [A] | Header | Pause the broker (campaign → `PAUSED_PERSONA`). Push the inquiry URL to the inbox, CLI or phone. Persist the pending inquiry so a new one is not created each time ([brain_viewer](https://github.com/justinhuang0208/brain_viewer)) [B]. Resume after the human completes it and the engine POSTs the persona Location [A] |
| `429 CONCURRENT_SIMULATION_LIMIT_EXCEEDED` [B] | Body code | AIMD: halve the slot estimate and back off linearly (15 s × attempt was used in practice [B]) |
| `429 DAILY_SIMULATION_LIMIT_EXCEEDED` [B] / `X-Ratelimit-Remaining = 0` [A] | Header or body | Pause until `X-Ratelimit-Reset` (EST daily reset [A]) |
| Other 429 / `THROTTLED` | Status | Shared per-endpoint limiter; honor `Retry-After` |
| 5xx streak | K consecutive | Circuit breaker opens, cool-down, alert |
| Simulation `TIMEOUT` | Status | Treat as unknown, not bad ([duy0699cat](https://github.com/duy0699cat/worldquant-brain-mcp)) [B]; re-queue once at low priority |
| Level change or catalog shrink | Catalog diff | Invalidate dependent families and mark their candidates `UNAVAILABLE`; nothing is deleted |
| Documentation or threshold drift | `/check` `limit` values differ from priors | Runtime truth comes from `/check` [B]; alert and update priors |
| Unknown or new error string | Unclassified | Route to `UNCLASSIFIED` and the LLM explainer; a human labels it and the taxonomy grows |

---

## D. Technology stack: Python 3.13, SQLite now, Postgres plus DBOS later, no swarm frameworks

### Principles behind the choices

The workload is mostly waiting. Remote simulations take about 1–2 minutes normally and 15–20+ minutes under congestion [B] ([bamidele-yetunde/Quant](https://github.com/bamidele-yetunde/Quant); [AIAC](https://github.com/lavender1203/worldquant-alpha-aiac)), and LLM calls take seconds. So **Python with asyncio** is the right core. Compiled code is warranted only for hot local loops: Numba first, Rust/PyO3 only after profiling.

The scientific stack now sets a **Python 3.12 floor**: NumPy 2.5.5, SciPy 1.18.1 and XGBoost 3.4.1 all require ≥ 3.12. **Python 3.13 is the safest target**, because CrewAI requires < 3.14 and LangGraph declares classifiers only up to 3.13 ([PyPI numpy](https://pypi.org/project/numpy/); [PyPI xgboost](https://pypi.org/project/xgboost/); [PyPI crewai](https://pypi.org/project/crewai/)).

Versions below were read from PyPI on 2026-12-08. Pin them with `uv.lock` hashes. Two LiteLLM supply-chain compromises in 2026 make exact pinning non-optional: versions **1.82.7/1.82.8** in March and a reported **1.107.0** in October ([BleepingComputer](https://bleepingcomputer.com/news/security/popular-litellm-pypi-package-compromised-in-teampcp-supply-chain-attack); [Snyk](https://snyk.io/articles/poisoned-security-scanner-backdooring-litellm)).

### Component-by-tier table

| Component | Tier 1: local MVP (one laptop, one account) | Tier 2: production-grade (durable, observable) | Tier 3: scalable or distributed (many users, each with their own account) | Alternatives and trade-offs |
|---|---|---|---|---|
| Runtime | Python 3.13; asyncio | same | same, plus worker processes | Rust/C++/Julia gain nothing for an I/O-bound loop. JAX 0.12.1 is overkill (no autodiff or GPU need) |
| Packaging and tooling | uv 0.13.13 (`uv.lock` with hashes), ruff 0.17.6, pyright 1.1.414 or ty 1.3.0, pytest 9.2.0, Hypothesis 6.170.34, pre-commit 4.7.0 | plus Docker Compose | plus CI image signing | mypy 2.4.1 is also mature. uv is still 0.x |
| Configuration | Pydantic 2.14.4 + pydantic-settings 2.16.4; YAML/TOML; SHA-256 content hash per config | same | same | Hydra 1.3.8 suits CLI sweeps, not a service |
| Secrets | keyring 25.7.0 (OS keychain); `SecretStr`; cookies stored at 0600 | 1Password CLI or a cloud secret manager | per-user vault | Never commit `.env` files. QuantGPT's DNS-rebinding issue exposed BRAIN credentials through a local REST API ([Issue #19](https://github.com/Miasyster/QuantGPT/issues/19)) |
| HTTP client | httpx 0.29.0 AsyncClient, one session per worker | same | same | `requests.Session` is not thread-safe ([wq-alpha-pipeline](https://github.com/angel4angelov-glitch/wq-alpha-pipeline)) [B]. `wqb` 0.2.5 (MIT) is the de facto community client, but its submit path is "not fully implemented" ([wqb](https://github.com/rocky-d/wqb)) |
| Retries and limits | tenacity 9.2.1 (Retry-After-aware wait), aiolimiter 1.3.0 for request rate, a separate semaphore for simulation slots, homemade circuit breaker | purgatory 3.0.2 (async breaker) | limiter state in Postgres keyed per account | pybreaker 1.4.1 is sync-first. Redis is only needed for multi-host token buckets |
| Durable execution | asyncio worker over a SQLite WAL job table (`queued → submitted(loc) → done/failed`) | **DBOS 3.7.0** (library, Postgres-backed; queues with concurrency/rate limits; recovery) | DBOS with several workers, or Temporal (`temporalio` 1.37.0 / Temporal Cloud) | Temporal is the most battle-tested but needs a server. Prefect 3.9.6, Dagster 1.13.32, Celery 5.7.0 and Ray 2.61.0 solve different problems. DBOS's latency and cost claims are vendor figures ([DBOS compare](https://docs.dbos.dev/explanations/comparing-temporal)) |
| OLTP store | SQLite (WAL) via SQLAlchemy 2.1.10 + Alembic 1.20.1 | PostgreSQL 16+ (psycopg 3.3.10 is LGPL-3.0) | managed Postgres | SQLModel 0.0.50 is still 0.x |
| PnL / time-series | Parquet (PyArrow 26.0.1) + Polars 2.2.0; DuckDB 2.0.1 for analytics | same, on object storage | same | Pandas 3.1.2 only at statsmodels/arch boundaries |
| Similarity search | Canonical hashes; NumPy correlation matrices (about 10⁴ series is a BLAS matmul) | optional pgvector 0.5.1 for hypothesis-text similarity | pgvector | sqlite-vec 0.1.9 is pre-1.0. LanceDB 0.42.1 is fine but unnecessary |
| Lineage graph | `alpha_parent` edge table with `WITH RECURSIVE` | same | same | **Kùzu was archived 2025-10-10** ([PyPI kuzu](https://pypi.org/project/kuzu/)). Neo4j (driver 6.4.1) is unnecessary at this scale |
| Parser | Lark 1.3.1 (LALR) or a ~200-line Pratt parser | same | same | parsimonious 0.11.0 is PEG-only and slower |
| Canonicalization | Rule-based rewrite system plus a Merkle hash | plus egglog 14.0.0 (e-graphs) for offline equivalence research | same | egglog has fast major-version churn. No alpha paper uses e-graphs; this is a design opportunity, not established practice |
| Numerics and statistics | NumPy 2.5.5, SciPy 1.18.1, statsmodels 0.15.0 (`multipletests`), arch 9.0.0 (NCSA; stationary bootstrap, SPA, StepM, MCS) | plus Numba 0.68.1 for rolling or online stats | same | **pypbo is AGPL-3.0** and current **mlfinlab is proprietary**; reimplement PSR, DSR, CSCV and ONC from the papers ([pypbo](https://github.com/esvhd/pypbo); [mlfinlab licence index](https://awesome.ecosyste.ms/projects/github.com%2Fhudson-and-thames%2Fmlfinlab)) |
| Settings search | Plain grid over the documented canonical windows plus Optuna 5.1.0 ask/tell for discrete settings (decay, truncation, neutralization) on RDB storage | Optuna multi-objective (NSGA-II/III, TPE) with `constraints_func` | same | BoTorch 0.18.1/Ax 1.3.1 (MIT) is heavier. Nevergrad (last release Apr 2025) looks stale |
| Quality-diversity archive | small in-house MAP-Elites dict | pyribs (`ribs` 0.12.2, MIT) | same | pymoo 0.6.2 for Pareto fronts |
| Surrogate pre-screen | none, or logistic regression on IR features | LightGBM 4.7.0 / XGBoost 3.4.1 | same plus periodic retraining | PySR 2.7.3 needs Julia and has little use without downloadable data. gplearn 0.4.3 is untyped. DEAP 1.4.4 is LGPL |
| LLM access | `anthropic` 2.18.0 and/or `openai` 3.66.0 SDKs directly; strict structured outputs; prompt caching for the catalog context; Batch API (50% off, up to 24 h) | plus PydanticAI 2.79.0 (typed agents, DBOS/Temporal durability) | plus model tiering and budget service | LiteLLM 1.113.0 only if exact-pinned and isolated. Ollama client 0.6.5 / vLLM 0.35.0 for cheap local mutation, but vLLM needs a GPU server |
| Agent frameworks | none | none (PydanticAI at most) | none | LangGraph 1.2.25 is fine but overlaps with DBOS. CrewAI 1.15.50 and AG2 1.4.1 hide the loop. Claude Agent SDK 0.2.190 and OpenAI Agents SDK 0.26.2 are still 0.x. DSPy 3.5.0 is for **offline** prompt optimization only |
| Observability | structlog 26.1.0 JSON logs; prompts and responses in SQLite | OpenTelemetry SDK 1.46.1 → Logfire 6.2.0, or self-hosted Langfuse (SDK 5.3.0, MIT) | plus prometheus-client 0.26.0 / Grafana | Arize Phoenix 22.2.0 is Elastic-2.0. Aim (last release May 2025) looks stale. MLflow 3.18.0 is optional as a UI only; the ledger stays the source of truth |
| Interfaces | Typer 0.29.3 CLI; Streamlit 1.68.0 read-only dashboard | plus a FastMCP 4.2.7 / `mcp` 2.3.0 read-only server; notifications (email, Telegram or Slack) for the inbox and Persona | FastAPI 0.165.2 service plus multi-user auth | Panel 1.11.2, NiceGUI 4.1.0, Textual 8.2.8 |

All versions come from PyPI ([numpy](https://pypi.org/project/numpy/), [optuna](https://pypi.org/project/optuna/), [dbos](https://pypi.org/project/dbos/), [ribs](https://pypi.org/project/ribs/), [anthropic](https://pypi.org/project/anthropic/), [pydantic-ai](https://pypi.org/project/pydantic-ai/), [lark](https://pypi.org/project/lark/), [egglog](https://pypi.org/project/egglog/), [arch](https://pypi.org/project/arch/), [statsmodels](https://pypi.org/project/statsmodels/)). Claude structured outputs (JSON outputs plus `strict: true` tool use) are documented, but older pages call them beta and newer pages call them GA, so check per model ([Claude docs](https://platform.claude.com/docs/en/build-with-claude/structured-outputs); [Batches](https://platform.claude.com/docs/en/api/messages/batches.md)).

### What "scalable" may and may not mean here

The scaling bottleneck is **platform slots per account**, not compute. Tier 3 therefore exists only to let **several researchers, each with their own single account and credentials**, share a generator, an LLM budget and a knowledge base. It is not a way for one person to shard across accounts.

The rules on sharing also apply between researchers. "DO NOT share your Alpha code with any other person" [A] means a multi-user deployment must keep each user's alphas, expressions and PnL isolated. Only *non-alpha* assets can be shared: the IR compiler, generic templates of public-literature hypotheses, and statistical code. Sharing anything more invites both rule violations and correlated pools.

Finally, keep the intensity low in every tier. Community miners self-cap well below the daily quota; one uses 600 simulations per day because "BRAIN allows API use only 'with low intensity'" [C]. The official text asks that scripts "do not lay excessive load on the server" [A].
