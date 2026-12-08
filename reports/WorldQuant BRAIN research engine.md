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

The rule for crash safety is to separate **submit** and **poll** into idempotent steps and to persist the Location before polling. On restart, the broker resumes polling persisted Locations and never resubmits ([DBOS](https://pypi.org/project/dbos/) durable steps; [tukorama: "Writes are not retried"](https://github.com/tukorama/mcp-server-worldquantbrain)) [B].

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

---

## E. Mathematical framework: from objective to submission

Section E sets out the mathematics for each stage. Notation: `r_t` is the daily alpha return, taken from BRAIN daily PnL divided by book size. BRAIN uses a $20M book with "Returns = Annualized PnL / Half of Book Size" [A] ([Parameters](https://platform.worldquantbrain.com/learn/documentation/interpret-results/parameters-simulation-results)). `SR̂` is the **daily, non-annualised** Sharpe, `T` the number of days, `γ3` the skewness and `γ4` the raw kurtosis. `Φ` and `Z⁻¹` are the normal CDF and its inverse, `γ ≈ 0.5772` is Euler's constant, and `N` is the number of trials.

Annualise only for display. BRAIN uses Sharpe = √252 × IR [A]; the consultant tests page uses √250. Community clients report that the `pnl` recordset is **cumulative** dollar PnL, so it must be differenced before computing returns or correlations: "correlation between cumulative series is meaningless" ([wq-alpha-pipeline](https://github.com/angel4angelov-glitch/wq-alpha-pipeline); [wq-alpha-agent](https://github.com/aircrushin/wq-alpha-agent)) [B]. Verify this against your own account.

### E1. Objective compilation as constrained resolution

Let `F` be the set of spec fields. Each candidate value `v_f` has a source `s ∈ {explicit, profile_default, inferred, system_default}` and a confidence `c_f`.

Values are resolved through a precedence lattice: **platform rules and the compliance policy > explicit > approved profile default > inferred > system default**. An explicit value that violates a platform rule is rejected with an explanation. Examples are D0 in a region without D0 [A] ([D0](https://platform.worldquantbrain.com/learn/documentation/advanced-topics/getting-started-d0)), Max Trade OFF where it is mandatory [A] ([Consultant Features](https://platform.worldquantbrain.com/learn/documentation/consultant-information/consultant-features)), and "auto-submit everything". Two explicit values that contradict each other trigger a clarification.

Feasibility is a set check against the account catalog `K`:

```
region ∈ K.regions(account), universe ∈ K.universes(region), delay ∈ K.delays(region),
dataset ∈ K.datasets(region, delay, universe), field ∈ K.fields(dataset, region, delay, universe),
operator ∈ K.operators(account_level)
```

The engine asks a clarifying question only when it is worth the user's time:

```
ask(f)  ⇔  s_f = inferred  ∧  c_f < τ_conf  ∧  BudgetShare(f) > κ
```

`BudgetShare(f)` is the fraction of planned simulations whose candidates depend on `f`. A wrong inferred region, for example, affects 100% of them. Defaults are τ_conf = 0.7 and κ = 0.2. These are design choices. No primary empirical study of clarification policies was found; autonomy-as-design-choice framing follows [Levels of Autonomy](https://arxiv.org/abs/2506.12469).

### E2. Budget arithmetic and throughput

Write `Q` for the daily quota, `c` for the effective concurrency and `L̄` for the mean simulation latency.

- `Q` is read from `X-Ratelimit-Limit` [A]. Users report 5,000 per day [B].
- Every successful simulation counts against `Q`, including multi-simulation children and **duplicates** [A] ([Simulation limits](https://platform.worldquantbrain.com/learn/documentation/brain-api/understanding-simulation-limits)).
- Throughput is roughly `λ ≈ c / L̄`. For example, c = 3 and L̄ = 1.5 min gives about 120 per hour; community reports were 80–100 per hour [B].
- Consultants may run up to **8 simultaneous multi-simulations of up to 10 alphas, which "run sequentially"** [A] ([Multi-simulation](https://platform.worldquantbrain.com/learn/documentation/consultant-information/multi-alpha-simulation)). Batching therefore mostly saves slots and request overhead rather than multiplying per-slot speed.

Concurrency limits for single simulations are undocumented, and community values conflict (2, 3, 5, 8–10) [B/D]. The broker discovers `c` adaptively with AIMD:

```
c ← c + 1 after W clean completions;  c ← max(1, ⌊c/2⌋) on CONCURRENT_SIMULATION_LIMIT_EXCEEDED
```

The pacing rule is `daily_cap = min(user_cap, ρ · X-Ratelimit-Remaining_at_day_start)`, with ρ ≤ 0.5 by default for "low intensity". The engine also reserves `Q_reserve` simulations for repairs and for human-requested runs.

### E3. Allocation: a hierarchical, discounted Bayesian bandit

An **arm** is `a = (family, dataset_category, region, universe/delay, settings_profile)`. The reward is a staged Bernoulli outcome, `y = 1` if the candidate passes BRAIN IS checks **and** the engine's search-segment gate (DSR_search ≥ 0.5). The reward is never raw IS Sharpe.

Arms are nested: arm → (dataset_category × region) → region → global. Each level shrinks toward its parent:

```
p_a ~ Beta(κ_a·μ_par(a) + S_a ,  κ_a·(1−μ_par(a)) + F_a)
S_a = Σ_i γ^{(t−t_i)} y_i ,   F_a = Σ_i γ^{(t−t_i)} (1−y_i)          (discount γ ≈ 0.98–0.995 per batch)
μ_par, κ estimated by empirical Bayes (method of moments over sibling arms), floor κ ≥ 2
```

The value of a slot weighs the hit rate by how much a hit would add to the existing pool:

```
v_a = p̃_a · E[ΔSR²_pool | hit, a] · (1 − sat(cluster(a)))  −  λ_cost · cost_a
```

Here `p̃_a` is a Thompson draw and `sat()` is the share of the user's ACTIVE pool already in the arm's correlation cluster. This term is the bandit's version of the correlation wall.

Selection uses **top-two Thompson sampling**, because the goal is to *identify* good arms, not to maximise cumulative reward ([Russo 2016](https://arxiv.org/abs/1602.08448)). With probability β = 0.5 the engine plays the best sample; otherwise it re-samples until a different arm wins. An exploration floor ε = 0.1 keeps some slots on uniformly chosen feasible arms. Discounting handles non-stationarity ([Garivier & Moulines](https://arxiv.org/abs/0805.3415)).

Evidence on how much this machinery helps is mixed. RD-Agent(Q) reports that a linear-Thompson scheduler beat random and LLM scheduling [C] ([Moonlight review](https://www.themoonlight.io/review/rd-agent-quant-a-multi-agent-framework-for-data-centric-factors-and-model-joint-optimization)). qbench found Thompson minus fixed alternation **negative, with a CI including zero** ([NeurIPS 2026](https://neurips.cc/virtual/2026/160281)). Expect modest gains, and keep the allocator simple.

### E4. Generation priors: a probabilistic typed grammar

Candidate structures are drawn from a typed PCFG. Writing `nt` for a nonterminal, its probability is:

```
P(tree | card) = Π_{nodes n} P(rule_n | nt_type(n), card_tags)
P(rule | nt, tags) ~ Dirichlet(α·P_human_template(rule) + counts_success(rule, tags))
```

Two penalties keep the search compact. A complexity penalty, `log P ← log P − η·(distinct_ops + distinct_fields)`, follows the Genius tie-break, which rewards fewer operators and fields per alpha [A]. A frequent-subtree penalty, `−ζ·log(1 + freq(subtree in archive))`, follows Alpha Jungle's anti-homogenization rule ([AAAI 2026](https://ojs.aaai.org/index.php/AAAI/article/view/37069)).

### E5. Surrogate pre-screening without surrogate bias

The surrogate is a gradient-boosted classifier `g(x) ≈ P(y = 1 | IR features, settings, field stats)`. Its features include operator counts, depth, windows, data category, field coverage and date coverage. It is calibrated isotonically and judged by Brier score against a base-rate predictor.

The risk is that the surrogate's training set only contains candidates it already admitted. The 2026 EC survey names this **surrogate bias** as the main risk ([arXiv 2608.01789](https://arxiv.org/pdf/2608.01789)). Admission is therefore randomised:

```
admit(x) with prob  π(x) = max(ε_s, min(1, g(x)/g*))      ε_s = 0.1
train with inverse-propensity weights 1/π(x)
disable surrogate if rolling AUC < 0.6 or Brier ≥ Brier(base rate)
```

**The surrogate is never an LLM.** AlphaBench shows that LLMs evaluate factors poorly ([ICLR 2026](https://iclr.cc/virtual/2026/poster/10008434)).

### E6. Single-candidate inference: PSR, DSR, effective N, MinTRL

The core formulas come from Bailey and López de Prado ([PSR/MinTRL, SSRN 1821643](https://papers.ssrn.com/sol3/papers.cfm?abstract_id=1821643); [DSR, SSRN 2460551](https://papers.ssrn.com/sol3/papers.cfm?abstract_id=2460551); [False Strategy Theorem, SSRN 3221798](https://papers.ssrn.com/sol3/papers.cfm?abstract_id=3221798)):

```
PSR(SR*) = Φ( (SR̂ − SR*)·√(T−1) / √(1 − γ3·SR̂ + ((γ4−1)/4)·SR̂²) )
SR0      = √V[{SR̂_n}] · ( (1−γ)·Z⁻¹(1 − 1/N) + γ·Z⁻¹(1 − 1/(N·e)) )
DSR      = PSR(SR0)
MinTRL   = 1 + (1 − γ3·SR̂ + ((γ4−1)/4)·SR̂²) · ( Z⁻¹(1−α) / (SR̂ − SR*) )²
```

**Effective N** is computed with the cheapest adequate estimator. The first option is the average-correlation form `N̂ ≈ ρ̄ + (1−ρ̄)·M`; verify its exact form in the paper. The second is ONC clustering of the correlation matrix of **every** trial's daily PnL. ONC uses the distance `d = √(½(1−ρ))`, k-means with a silhouette t-stat, and recursive re-clustering, and sets N = K clusters and V = the variance of cluster Sharpes ([López de Prado & Lewis](https://ideas.repec.org/a/taf/quantf/v19y2019i9p1555-1565.html)). Families are clustered first, then the clusters are clustered across families. Counters are **never reset** across sessions.

The table below gives the expected best annualised Sharpe from pure noise. It assumes N independent zero-skill trials and √V ≈ 1/√Y for annualised Sharpe (Y = years). The values were recomputed in this report and match the statistical-validity notes.

| N independent trials | E[max]/√V | Noise best SR, 5-yr IS (users' window [A]) | Noise best SR, 10-yr IS (consultants' window [A]) |
|---|---|---|---|
| 10 | 1.575 | 0.70 | 0.50 |
| 100 | 2.531 | 1.13 | 0.80 |
| 1,000 | 3.255 | **1.46** | 1.03 |
| 10,000 | 3.861 | 1.73 | 1.22 |
| 100,000 | 4.391 | 1.96 | 1.39 |
| 1,000,000 | 4.868 | 2.18 | 1.54 |

User accounts see a rolling 5-year IS ("begins seven years ago and ends two years ago") with 2 hidden semi-OS years. Consultants see 10 years [A] ([Parameters](https://platform.worldquantbrain.com/learn/documentation/interpret-results/parameters-simulation-results)). On a user account, the 1.25 D1 Sharpe gate [A] is exceeded by noise alone after about **219 effective trials**. On a consultant account, the 1.58 D1 gate [A] holds until roughly 1.9 million effective trials, but only under the idealised null variance. Deflation still matters for marginal candidates:

| Candidate | N_eff = 1,000 | N_eff = 10,000 | N_eff = 100,000 |
|---|---|---|---|
| SR 1.5, 5-yr, normal returns | DSR 0.54 | — | — |
| SR 1.6, 10-yr | 0.96 | 0.88 | 0.75 |
| SR 2.0, 10-yr | — | 0.99 | — |

These are computed values. At daily frequency, fat tails barely move the DSR; N and V dominate. Estimate V from the ledger, not from the null: real trial sets mix in genuine signals, and V will typically be larger.

### E7. Selection-process overfitting: CSCV-PBO

Within a family (all variants among which the engine chose), PBO measures how often the in-sample winner falls below the median out of sample ([Bailey et al., SSRN 2326253](https://papers.ssrn.com/sol3/papers.cfm?abstract_id=2326253)):

```
M ∈ ℝ^{T×N} daily returns of the family's N variants; split rows into S even contiguous blocks.
for each of C(S, S/2) combos c: J = S/2 blocks (IS), J̄ = rest (OOS)
   n* = argmax_n SR_J(n);  ω̄_c = rank_{J̄}(n*)/(N+1);  λ_c = ln(ω̄_c/(1−ω̄_c))
PBO = #{c: λ_c ≤ 0} / C(S, S/2)
```

S = 10 gives 252 splits; S = 16 gives 12,870. Drop max(decay, holding period) days at block junctions as an embargo; the published CSCV has no purging. The heuristic gates are PBO < 0.3, an OOS-on-IS slope > 0, and P(OOS SR < 0) < 0.2. N must include every variant tried.

### E8. Error-rate control across the ledger

Each trial's Sharpe is converted to a test statistic, `t ≈ SR_ann·√Y`, or `SR̂_daily·√T` under IID returns. A Lo/HAC standard error is better when returns are autocorrelated ([Lo 2002](https://doi.org/10.2469/faj.v58.n4.2453)).

- **Holm** controls the family-wise error rate (FWER) for "submit-eligible" status ([Holm](https://www.jstor.org/stable/4615733)).
- **Benjamini–Yekutieli** (α / Σ1/j) controls the false discovery rate (FDR) under arbitrary dependence, for "promote to validation" ([BY](https://doi.org/10.1214/aos/1013699998)).
- **Harvey–Liu haircut Sharpe** is used for reporting ([Harvey & Liu](https://people.duke.edu/~charvey/Research/Published_Papers/P120_Backtesting.PDF)).
- **t > 3.0** is a floor ([HLZ](https://nber.org/papers/w20592)): SR > 1.34 on 5 years and 0.95 on 10 years.
- When full-matrix inference is needed, use **Hansen SPA** or **Romano–Wolf StepM** on the stored T×M PnL matrix, via `arch` ([Hansen](https://doi.org/10.1198/073500105000000063); [Romano–Wolf](https://doi.org/10.1111/j.1468-0262.2005.00615.x); [arch](https://github.com/bashtage/arch)).

A worked example: SR 1.5 over 5 years gives t ≈ 3.35 (p ≈ 8×10⁻⁴). With M = 1,000, Bonferroni needs t ≈ 4.06, so this candidate fails FWER control.

### E9. Robustness, cost and portfolio fit

- **Plateau test.** Neighbours on the canonical grid must keep median SR ≥ 0.7 × the candidate's SR, and ≥ 60–70% of neighbours must be positive. These thresholds are heuristics. Neighbour simulations are counted as trials.
- **Subperiod stability.** At least 75% of IS years must be positive, no single year may contribute more than 40% of PnL, and the last IS year must not be the worst.
- **Breakeven cost.** `c* = mean(r_t)/mean(τ_t)`, where τ_t is daily turnover. BRAIN's Margin = PnL / total dollars traded is the same quantity [A].
- **Sub-universe.** The official check is `SR_sub ≥ 0.75·√(n_sub/n_alpha)·SR_alpha` [A] ([alpha-submission](https://platform.worldquantbrain.com/learn/documentation/interpret-results/alpha-submission)). For TOP3000 → TOP1000 that is **0.43 × SR**, not the "≈ 87%" figure in one secondary summary.
- **Marginal contribution.** Using the GRS identity ([Gibbons–Ross–Shanken](https://doi.org/10.2307/1913625)):

```
regress r_c,t = α_c + Σ_k β_k r_k,t + ε_t   over own ACTIVE alphas k (or their first PCs)
ΔSR²_max = (α_c / σ_ε)²     → require annualised appraisal ratio to clear its own DSR-style hurdle
```

Marginal contribution is stricter than pairwise correlation below 0.7. A candidate whose correlation is 0.5 with each of three existing alphas can still be fully spanned by them. The BRAIN rule itself is: PnL correlation < 0.7 with each prior submission over a 4-year window, **or** Sharpe ≥ 10% higher [A] ([alpha-submission](https://platform.worldquantbrain.com/learn/documentation/interpret-results/alpha-submission)).

- **Parent versus child.** A child replaces its parent only if the Ledoit–Wolf HAC or bootstrap test of `SR_child − SR_parent` is significant at a level adjusted for the number of siblings ([Ledoit & Wolf 2008](https://doi.org/10.1016/j.jempfin.2008.03.002)).

### E10. Holdout and sequential promotion

BRAIN's **Test Period** setting is an ISO-8601 duration covering the last 0–6 years of IS, for example `P1Y6M`. It splits the reported statistics into Train and Test. It does not change the simulation, and "an Alpha … can only be submitted when the Test Period is revealed" [A] ([Consultant Features](https://platform.worldquantbrain.com/learn/documentation/consultant-information/consultant-features)).

The engine uses this as its lock-box:

- The search loop sees **Train statistics only**. Because the API returns both, the hiding is enforced in software by the Holdout Gatekeeper.
- Test statistics are revealed **once per frozen candidate**. Each reveal consumes alpha-wealth under alpha-investing, `α_j ≤ W/(1+W)`, with a payout on rejection ([Foster & Stine](https://doi.org/10.1111/j.1467-9868.2007.00643.x)), or under LORD ([Javanmard & Montanari](https://doi.org/10.1214/17-AOS1559)).
- For repeated queries, the gatekeeper answers pass/fail only, Thresholdout-style ([Dwork et al.](https://doi.org/10.1126/science.aaa9375)).
- MinTRL sets the minimum test length. A 1.5-SR alpha needs about 1.2 years for PSR(0) ≥ 95%, so `P1Y6M` is a sensible default.
- BRAIN's hidden OS period is the only truly untouched data. OS outcomes feed **calibration only**: the engine's realised OS/IS ratio, with a prior of 0.3–0.5 based on the 26%/58% decay in [McLean & Pontiff](https://doi.org/10.1111/jofi.12365) and the ~73% median haircut in [Suhonen et al.](https://alphaarchitect.com/?p=36892). OS outcomes are never a search reward.

### E11. Learning updates and E12 stopping rules

Repair outcomes, template success and lesson confidence all use the same discounted Beta-Binomial with hierarchical shrinkage as E3. Lessons also decay: confidence is multiplied by γ_L per week unless the lesson is re-verified against SQL aggregates.

The stopping rules are:

1. **Global window budget.** `M_max(region, delay, IS window)` is the largest effective N for which the noise best SR stays below the submission gate (E6 table). Once it is reached, the engine stops opening new families on that window.
2. **Family stop.** A family stops if its best DSR has not improved by δ = 0.05 over k = 3 batches, if PBO > 0.5, or if more than 30–50 variants have been tried without DSR > 0.5. The expected noise maximum grows like √(2 ln N), so late gains are increasingly noise.
3. **Lineage depth cap.** Repair and mutation chains are capped at 5. Each step must pass E9's parent-versus-child test.
4. **Online-FDR wealth.** When alpha-wealth is exhausted, promotions stop until new evidence pays out.
5. **Value of information.** An arm is deprioritised when `p̃_a·value_hit < cost_slot`.
6. **Campaign budgets** (simulations, LLM dollars, wall-clock) are hard stops.

---

## F. Alpha generation: a typed IR that cooperating generators share

### F1. The typed expression IR

BRAIN's main language, Fast Expression (`language: "FASTEXPR"`), has these features [A] ([Intro to Expression Language](https://platform.worldquantbrain.com/learn/documentation/discover-brain/introduction-brain-expression-language)):
- it is functional and produces a single output;
- it allows `;`-separated assignments, `/* */` comments and the ternary `?:`;
- it has no functions or classes;
- "the last sentence … is the Alpha expression".

Data fields come in three types [A] ([Understanding Data](https://platform.worldquantbrain.com/learn/documentation/understanding-data/data); [Vector Data Fields](https://platform.worldquantbrain.com/learn/documentation/understanding-data/vector-datafields)):
- **Matrix**: one value per date and instrument.
- **Vector**: several values per date and instrument. These must pass through a `vec_*` reducer, "otherwise, an error message will be returned".
- **Group**: inputs to `group_*` operators.

This is exactly the situation strongly-typed GP was invented for: functions only ever receive arguments of the right type ([Montana 1995](https://gpbib.cs.ucl.ac.uk/gp-html/montana_stgpEC.html)). A Python Alpha language also exists [A]. Version 1 targets FASTEXPR, and the IR keeps a backend slot so Python can be added later.

**Type system.** Unit tags support BRAIN's `unitHandling: VERIFY` warnings about incompatible units [A]. The units are this report's extension, not a documented BRAIN type system.

```
Type      ::= Matrix[Unit] | Vector[Unit] | Group | Bool | Scalar | Window | Enum[name] | Str
Unit      ::= price | volume | dollar | ratio | return | count | score | days | unknown
Bool      ⊂ Matrix  (comparisons; masks for trade_when / if_else)
Window    ::= Int ∈ policy.grid  (default {5, 20, 60, 120, 252}, per official "simple & reasonable" guidance [A])
```

**Operator signatures.** The account's `GET /operators` catalog [B] tells the engine which operators exist and in which category. Human-curated signatures then refine those entries, because the per-operator argument semantics live on an in-platform Operators page that was not mirrored [D]. The signatures below are illustrative, and each one must be checked against your catalog:

```
ts_mean(x: Matrix[u], d: Window) -> Matrix[u]
ts_rank(x: Matrix[u], d: Window) -> Matrix[score]
ts_zscore(x: Matrix[u], d: Window) -> Matrix[score]
ts_delta(x: Matrix[u], d: Window) -> Matrix[u]
ts_corr(x: Matrix, y: Matrix, d: Window) -> Matrix[score]
ts_regression(y: Matrix, x: Matrix, d: Window, rettype: Enum[rettype]?) -> Matrix
rank(x: Matrix) -> Matrix[score]          zscore(x: Matrix) -> Matrix[score]
vec_avg(x: Vector[u]) -> Matrix[u]        vec_sum(x: Vector[u]) -> Matrix[u]   (and other vec_* reducers [A])
group_rank(x: Matrix, g: Group) -> Matrix[score]
group_neutralize(x: Matrix[u], g: Group) -> Matrix[u]
bucket(x: Matrix, range: Str) -> Group    group_cartesian_product(g1: Group, g2: Group) -> Group   [A examples]
trade_when(c: Bool, a: Matrix, exit: Bool|Scalar) -> Matrix
divide(a: Matrix[u1], b: Matrix[u2]) -> Matrix[u1/u2 → ratio if u1==u2]
add(a: Matrix[u], b: Matrix[u]) -> Matrix[u]       (unit mismatch ⇒ lint warning, mirrors VERIFY)
```

**Canonicalization.** The canonicalizer is a confluent rewrite system that runs to a fixpoint, followed by a Merkle hash. Rules marked † hold only under assumptions (NaN handling, ties) and are applied only for *hashing*, never to the expression that is actually submitted.

| Rule | Example | Rationale |
|---|---|---|
| Inline `;` assignments; drop comments | `a = ts_mean(x,20); rank(a)` → `rank(ts_mean(x,20))` | Identity of the alpha, not its formatting |
| Flatten and sort commutative n-ary ops | `add(b, add(a, c))` → `add(a, b, c)` | Order independence |
| Normalize subtraction and negation | `subtract(a,b)` ≡ `add(a, negate(b))`; `-1*x` ≡ `negate(x)` | One form for sign |
| Constant folding | `multiply(2, 3, x)` → `multiply(6, x)` | Literal noise |
| Idempotence † | `rank(rank(x))` → `rank(x)` | Rank of ranks is unchanged |
| Monotone invariance under rank † | `rank(log(x))` (x > 0) → `rank(x)` | Rank is monotone-invariant |
| Positive top-level scale | `multiply(c>0, x)` at the root → `x` | BRAIN rescales positions to the book |
| Final neutralization to settings | `group_neutralize(x, industry)` at the root with Neutralization NONE ≡ `x` with INDUSTRY | Documented equivalence: settings neutralization "is the last step and equals `group_neutralize(x, group)`" [A] ([Neutralization](https://platform.worldquantbrain.com/learn/documentation/advanced-topics/neut-cons)) |
| Default arguments made explicit | `ts_regression(y,x,d)` → `…, rettype=0` | Two spellings, one alpha |

**Hash family.** Every hash is SHA-256 over the canonical s-expression.

| Hash | Content | Used for |
|---|---|---|
| `h_sim` (sim-key) | canonical expression + canonical settings JSON | Exact-duplicate cache. This is WorldQuant's own recommendation ("A simulation hash cache can help you detect these exact duplicates") [A] ([Avoid duplicates](https://platform.worldquantbrain.com/learn/documentation/brain-api/how-can-you-avoid-duplicate-simulations)) |
| `h_expr` | canonical expression | Same alpha under different settings |
| `h_skel` | literals replaced by typed placeholders | "Same structure, different lookback" family, as in duy0699cat's literal-matching novelty score [B]; the unit of plateau tests |
| `h_shape` | fields replaced by `⟨category⟩` placeholders | Template-level family; trial counting per template |
| `h_abs` | top-level `negate` stripped | Links sign-flip pairs, so each flip counts as a trial |
| Subtree multiset | Merkle hashes of every subtree | Jaccard similarity (AlphaAgent-style AST originality) and frequent-subtree statistics (Alpha Jungle) |

**Dedup tiers.** Tier 0 is an exact `h_sim` match, which is refused. Tier 1 is an `h_expr` match with different settings; it is allowed only if the settings change is part of the plan. Tier 2 is structural near-duplication, where subtree Jaccard ≥ 0.8 within the same data category is penalised in the prior. Tier 3 is behavioural: after simulation, daily-PnL correlation ≥ 0.7 with any ledger alpha marks the candidate as a behavioural duplicate. Structural similarity is only a cheap pre-filter, because behavioural similarity is what BRAIN actually enforces.

**Lineage.** Every candidate has edges `(child, parent, op, actor)`, where `op ∈ {fill, param_step, op_swap, crossover, repair:<code>, sign_flip, settings_change, wrap_group, wrap_smooth}` and `actor ∈ {human, llm, gp, rule}`. This records who sourced an idea, which is the provenance the compliance policy needs.

**Complexity vector.** It holds node count, depth, distinct operators (excluding `ts_backfill`/`group_backfill`, which "are not counted" [A]), distinct fields, non-grouping fields, free numeric parameters, and conditional count (`if_else`, `?:`, `trade_when`). The rules flag "using too many if else" [A]. Power Pool eligibility is computed exactly as documented: ≤ 8 operators, ≤ 3 non-grouping fields, and a ≥ 100-character rationale [A] ([Power Pool](https://platform.worldquantbrain.com/learn/documentation/consultant-information/getting-started-power-pool-alphas)).

**Semantic tags.** Each candidate carries:
- `family` (momentum, residual momentum, reversal, value, profitability, investment, accruals, PEAD, revisions, dispersion, low-vol, short interest, options-implied, sentiment/news, and others);
- `data_category`, one of BRAIN's 17 categories [A];
- `horizon_bucket`, from windows and realised turnover;
- `neutralization_level`;
- `mechanism`, a short text from the card.

Tags serve as QD descriptors and as hypothesis-alignment checks.

**Lints, which run before quota is spent.** They catch:
- a vector field without a reducer, or a constant passed into a vector operator (both documented errors [A]);
- an operator or field missing from the account catalog;
- D0 outside the documented regions (USA, EUR, CHN [A]; the Power Pool page conflicts [D]);
- Max Trade OFF in ASI, JPN, HKG, KOR or TWN [A] (the investability-test text conflicts [D]);
- a root `group_neutralize` with non-zero decay or truncation (the documentation advises None/0/0 [A]);
- windows off the grid;
- identifier or timestamp fields, which the documentation advises avoiding [A];
- low field coverage or low date coverage;
- **noise-injection patterns** in repairs aimed at correlation. "DO NOT incorporate noise in the Alpha to reduce production correlation" [A].

### F2. How the generators cooperate under one budget

```mermaid
flowchart LR
  C[Hypothesis card<br/>human-authored (L1) or<br/>LLM-drafted + human-adopted (L2)] --> SK[Sketch writer<br/>IR with typed holes]
  TL[Human template library<br/>e.g. group_rank(ts_rank(?F,?W),?G)] --> SK
  SK --> FILL[Grammar-constrained filler<br/>fields from catalog ∩ spec<br/>windows from grid · groups]
  FILL --> CAN[Canonicalize · hash · dedup · lint]
  MUT[Typed mutation ops<br/>(repair / L3 only)] --> CAN
  CAN --> SUR[Surrogate P(pass)<br/>+ ε-random admission]
  SUR --> GRID[Settings grid<br/>decay · truncation · neutralization]
  GRID --> BAN[Hierarchical bandit<br/>slot allocation across families]
  BAN --> SIM[BRAIN simulation]
  SIM --> QD[QD archive<br/>cells = category × horizon × neut × corr-cluster]
  SIM --> GATE[Statistical gate]
  QD --> MUT
  QD --> BAN
  GATE --> MEM[Memory: posteriors, repair stats, lessons]
  MEM --> SK
  MEM --> BAN
```

Each component has a defined job and an evidence basis.

**Hypothesis-driven LLM proposals.** The LLM writes rationale and sketches, not final strings. AlphaAgent's hypothesis alignment, originality and complexity regularisers report an **81% higher hit ratio with 30% fewer tokens**, and IC that held flat while GP and Alpha158 factors decayed. This is author-reported, on CSI 500 and S&P 500, not on BRAIN ([AlphaAgent](https://arxiv.org/html/2502.16789v2)). No study isolates "hypothesis versus no hypothesis" in a matched-budget ablation, so the hypothesis requirement rests mainly on compliance and on multiple-testing logic: a prior shrinks the effective search. AlphaAgent's result is supporting evidence, not proof.

**Grammar-constrained construction.** Hosted APIs use JSON-schema-constrained output plus a post-hoc parser with a repair loop. Local models can enforce a CFG at decode time with XGrammar or llguidance. The LLM reasons in free text first, then emits the constrained object. This addresses the evidence that strict formats can degrade reasoning ([Tam et al.](https://aclanthology.org/2024.emnlp-industry.91)), which is itself contested ([dottxt](https://blog.dottxt.co/say-what-you-mean.html)). Holes are filled **from the catalog**. With 85,000+ fields [A], hallucinated field names are the most likely invalidity. Alpha-GPT reported only about 4 in 10 alphas correct per round without such constraints ([Alpha-GPT](https://aclanthology.org/2025.emnlp-demos.14)).

**Parameter optimisation, deliberately narrow.** Windows come from the documented grid. Settings (decay ≥ 0 integer, truncation in [0, 1] with 0.05–0.1 recommended [A], neutralization including the SLOW, FAST, SLOW_AND_FAST, REVERSION_AND_MOMENTUM, STATISTICAL and CROWDING risk models [A]) are explored with Optuna ask/tell over *discrete* choices. Every evaluated combination is a trial in the family. The recommended neutralization by data category [A], for example Fundamental → Industry, News → Subindustry, and Price-Volume → Market/Sector, seeds the priors ([Neutralization](https://platform.worldquantbrain.com/learn/documentation/advanced-topics/neut-cons)).

**Bandit budget allocation** (E3). It decides which family or arm gets the next slot. Within an arm, candidates are ordered by surrogate score.

**Quality-diversity archive.** MAP-Elites cells are defined by `(data_category, horizon_bucket, neutralization_level, PnL-corr cluster)`. Each cell keeps its single best candidate by *deflated* score. The archive supplies parents for repair or mutation and maintains coverage, which pre-empts the correlation wall. GoAnt frames fixed-budget QD with an orchestrator allocating across generator islands, the closest published pattern ([GoAnt](https://arxiv.org/pdf/2609.08719)). No peer-reviewed head-to-head of MAP-Elites on trading performance was found.

**Surrogate pre-screening** (E5). It is supported in spirit by AlphaForge's generator-surrogate and AlphaEval's backtest-free scorer, which reports scores "highly consistent with precision backtesting" ([AlphaForge](https://ojs.aaai.org/index.php/AAAI/article/view/33365); [AlphaEval](https://arxiv.org/html/2508.13174v1)). No paper reports surrogate accuracy on BRAIN metrics, so the surrogate starts disabled and must earn its place in the benchmark.

**Typed GP operators.** These are subtree swap within a type, operator swap within an operator class (for example `ts_mean ↔ ts_median ↔ ts_decay_linear`), window step on the grid, group swap and wrap-smooth. They are used for **repairs** at all levels and for exploration only at L3. GP is not the outer loop: vanilla GP needs very many evaluations and "struggles … due to its vast search space" ([warm-start GP](https://ar5iv.labs.arxiv.org/html/2412.00896); [AutoAlpha](https://arxiv.org/abs/2002.08245v1)).

**Strategy-family priors.** The literature grades families by robustness, and these grades set the initial priors and the diversity targets in the planner:
- **Strong:** profitability and quality ([Novy-Marx](https://ideas.repec.org/a/eee/jfinec/v108y2013i1p1-28.html)); residual and industry momentum ([Blitz et al.](https://econpapers.repec.org/RePEc:eee:empfin:v:18:y:2011:i:3:p:506-521)); low and idiosyncratic volatility ([Ang et al.](https://econpapers.repec.org/RePEc:bla:jfinan:v:61:y:2006:i:1:p:259-299)); earnings and revision signals.
- **Fragile:** trading-friction anomalies, where 96% fail under value weighting ([Hou-Xue-Zhang](https://ideas.repec.org/a/oup/rfinst/v33y2020i5p2019-2133..html)).
- **Community data:** pass rates of 40% for fundamental, 12.7% for hybrid and 5.3% for pure technical families, from 600+ simulations ([wq-alpha-agent](https://github.com/aircrushin/wq-alpha-agent)) [C].
- **Diversify by data source:** "low correlation usually needs a different data source or economic logic" ([QuantML SKILL.md](https://github.com/QuantML-Research/wq-alpha-research/blob/main/SKILL.md)) [C].
- **Prefer under-utilised data:** the documented crowding signals are Alpha Count, User Count, the Dataset Value Score and the Dynamic Pyramid Multiplier [A] ([Understanding Data](https://platform.worldquantbrain.com/learn/documentation/understanding-data/data); [Themes overview](https://platform.worldquantbrain.com/learn/documentation/themes/overview-themes)).

**What not to seed from.** Public repositories that publish other users' submitted expressions, for example a public set of 1,098 expressions ([jslijb](https://github.com/jslijb/worldQuantAlpha)), conflict with "DO NOT share your Alpha code" [A]. Building on them risks both a rules violation and instant prod-correlation. Public academic formulas such as *101 Formulaic Alphas* are fair inputs for hypotheses, but expect rediscovery and crowding ([Kakushadze et al.](https://arxiv.org/abs/1601.00991)).

---

## G. Learning and diagnosis: six failure layers, explicit repairs, explicit abandonment

### G1. Failure taxonomy

The diagnosis engine sorts every failure into one of six layers before deciding what to do. This prevents a common pattern: "fixing" an infrastructure or statistical problem with expression tinkering, which burns trials and inflates N. Check names marked [B] were observed in client code and UI message maps ([alpha-harness messages](https://github.com/residual-lab/alpha-harness/blob/main/frontend/src/screens/alpha/messages.ts); [ace_lib copy](https://github.com/bjeong991212/BJ46158_WQBrain_API/blob/main/ace_lib.py)). Runtime thresholds always come from the `limit` field of `/check`.

| Layer | Code | Detector | Typical root cause | Repair (autonomy) | Abandon when |
|---|---|---|---|---|---|
| **Infrastructure** | `AUTH_EXPIRED` | 401, or 204 from `GET /authentication` [A] | Session expired (body `expiry` ≤ 14,400 s [A]) | Re-authenticate once (auto) | 3 rejected passwords. Stop to avoid lockout or reCAPTCHA [A]; stopping after 3 is the practice in [tukorama](https://github.com/tukorama/mcp-server-worldquantbrain) [B] |
| | `PERSONA_REQUIRED` | 401 + `WWW-Authenticate: persona` [A] | Periodic biometric check | **Human** completes the browser step; the engine POSTs the Location | — |
| | `CONCURRENCY_429` | `CONCURRENT_SIMULATION_LIMIT_EXCEEDED` [B] | Slot estimate too high | AIMD back-off (auto) | — |
| | `DAILY_QUOTA` | `DAILY_SIMULATION_LIMIT_EXCEEDED` [B], Remaining = 0 [A] | Budget exhausted | Pause until reset (auto) | — |
| | `TIMEOUT` / `SIM_ERROR_TRANSIENT` | status TIMEOUT/ERROR without a validation location | Congestion | One low-priority retry (auto) | Second timeout → `UNKNOWN`, no further spend |
| | `AMBIGUOUS_POST` | Exception after send | Network or auth race | Reconcile (auto); never re-POST | Unreconcilable → human |
| **Platform / account** | `VALIDATION_400` | 400 with per-field errors; error `location` (property/line/start/end) [A] | Compiler bug, or enum not allowed | Map the location to an IR node; fix the compiler rule (dev) | — |
| | `NOT_ENTITLED` | Operator or field missing from the catalog, or region not allowed | Level gating [A] | Substitute an entitled equivalent (auto, if the substitution is in the same operator class) | No equivalent |
| | `NO_MULTI_PERMISSION` | Missing `MULTI_SIMULATION` [A]; single-element multi-sim returns 400 [B] | Account type | Fall back to single simulations (auto) | — |
| | `REGION_RULE` | Max Trade, D0 or GLB-delay violation [A] | Settings | Fix the settings (auto) | — |
| | `CHECK_PENDING` | PENDING/ERROR check results [B] | Asynchronous checks | Re-poll later. Note the SQL `NULL` pitfall: use `COALESCE(result,'PASS')` only where intended ([wq-alpha-pipeline](https://github.com/angel4angelov-glitch/wq-alpha-pipeline)) [B] | — |
| | `SUBMIT_QUOTA` | 4 alpha submissions per day for consultants [A] | Quota | Queue in the inbox | — |
| **Expression** | `TYPE_VECTOR` | Vector field in a matrix position [A] | Missing reducer | Wrap with the `vec_*` reducer implied by the card, `vec_avg` by default (auto; lint should prevent this) | — |
| | `LOW_COVERAGE` | Low Long/Short Count; coverage profile recipes [A] | Sparse field | `ts_backfill`, `group_backfill` or `kth_element` [A] (auto) | Coverage below the floor after backfill |
| | `DEGENERATE` | Turnover ≈ 0, constant positions | Field updates rarely | Check update frequency with the documented `ts_std_dev(field,N)!=0` recipe [A] | Field is static at the needed horizon |
| | `UNIT_WARNING` | `unitHandling: VERIFY` warning [A] | Adding incompatible units | Restructure as a ratio or rank (auto) | — |
| **Statistical** | `LOW_SHARPE` (90.7% of failures in one community dataset [C]) | Check | No signal | **No local tinkering.** Allow at most one canonical-grid neighbour step if the result is a near-miss inside the family budget | Not a near-miss, or family stop rule |
| | `LOW_SUB_UNIVERSE_SHARPE` (51% [C]) | Check | Signal concentrated in small names | Cap conditioning (`rank(cap)` interaction) or a larger-cap universe test (L1 auto) | Persists after one repair |
| | `IS_LADDER_SHARPE` / `LOW_2Y_SHARPE` [B] | Check | Decay in recent years | **None.** Shortening the IS period is listed as overfitting [A] | Immediately |
| | `DSR_LOW` / `HOLM_FAIL` | Engine gate | Selection among many trials | None | Immediately; counts toward the family stop |
| | `PBO_HIGH` | Engine CSCV | Selection process does not generalise | None | Family abandoned |
| | `SPIKE` | Plateau test fails | Parameter overfit | None | Skeleton abandoned at that parameterisation |
| **Financial / economic** | `HIGH_TURNOVER` / `LOW_FITNESS` | Checks; "Fitness failures are often turnover problems in disguise" [C] ([QuantML](https://github.com/QuantML-Research/wq-alpha-research/blob/main/SKILL.md)) | Too-fast signal relative to cost | Increase decay, `ts_decay_linear`/`ts_mean` smoothing, `hump`, `trade_when` gating (auto) | Margin stays below the cost floor |
| | `LOW_TURNOVER` | Check (< 1% [A]) | Too static | Shorter window on the grid (auto) | — |
| | `CONCENTRATED_WEIGHT` | Check (< 10% max weight [A]) | Outliers | `rank`/`zscore`/`winsorize`, truncation 0.05–0.1 (auto) | — |
| | `THIN_MARGIN` | Breakeven `c*` below the plausible cost for the universe | Cost-dominated | Smoothing | Still thin after smoothing |
| | `FACTOR_REPACKAGING` | High loading on risk-model neutralization or factor proxies | Known factor, not alpha | Risk-neutralized settings (SLOW/FAST/… [A]) or `vector_neut` | Residual Sharpe vanishes |
| | `ASYMMETRIC_MARKET` | Region KOR, TWN or CHN | "(-1) * Alpha is not the opposite" [A] ([HKG/KOR/TWN](https://platform.worldquantbrain.com/learn/documentation/regions-and-universes/getting-started-hkgkortwn)) | **No sign-flip repair** | — |
| **Portfolio / correlation** | `SELF_CORRELATION` | Check, or local daily-PnL correlation ≥ 0.7 | Same mechanism as an existing alpha | Route to a different dataset or mechanism (planner). "Rescue is ineffective" [C] ([ChenNachuan](https://github.com/ChenNachuan/WorldQuant)). **Never add noise** [A] | Immediately for this lineage |
| | `PROD_CORRELATION` | `/correlations/prod` (one in-flight per account; space the calls ≥ 180 s [B] ([lavender1203](https://github.com/lavender1203/world-quant-brain-mcp))) | Crowded idea platform-wide | Deprioritise the arm (raise `sat`) | Immediately |
| | `SPANNED` | Low ΔSR² (E9) | Linear combination of the pool | None | Immediately |

Sign flips deserve their own rule. Community tools routinely flip negative-Sharpe signals ([AIAC](https://github.com/lavender1203/worldquant-alpha-aiac); [ChenNachuan](https://github.com/ChenNachuan/WorldQuant)) [C]. The engine allows a flip only when three conditions hold: the hypothesis is restated with the opposite economic sign, the market is not KOR, TWN or CHN [A], and the flip is counted as a new trial linked by `h_abs`.

### G2. The diagnosis pipeline

The pipeline runs in a fixed order:

1. A **deterministic rule engine** maps raw status, check JSON and metrics to taxonomy codes. Each code has a severity and a layer.
2. **Statistical tests** run (E6–E9).
3. An **LLM Failure Explainer** receives the codes, metrics and expression. It ranks candidate root causes *within the code set* and drafts a repair rationale. It cannot invent new codes. Unknown failures go to `UNCLASSIFIED` for a human to label.
4. The **Repair Planner** selects actions from a whitelist keyed by code.

The design follows two findings. Self-correction helps only with **external** feedback ([Reflexion](https://arxiv.org/abs/2303.11366); [Huang et al.](https://arxiv.org/abs/2310.01798)). LLM interpretive claims are the least reliable layer: Kosmos's interpretation statements were only 57.9% accurate ([Kosmos](https://arxiv.org/abs/2511.02824)).

### G3. Learning from repair outcomes

Each `(code, action, context)` triple has a discounted Beta posterior. The context is the family type × data category × region. The posterior is shrunk toward the action's global success rate:

```
θ_{code,action,ctx} ~ Beta(κ·μ_{code,action} + s, κ·(1−μ_{code,action}) + f)   with γ-discounted s,f
choose action = argmax Thompson draw  subject to whitelist(code, autonomy) and remaining lineage depth
success := child passes the failing check AND passes the parent-vs-child LW test AND DSR_child ≥ DSR_parent
```

The engine stops repairing a lineage when any of these holds:
- depth ≥ 5;
- the posterior mean of the best action is below 0.1 with at least 20 discounted observations;
- the family stop rule fires;
- a single repair would cost more slots than its expected value.

Every repair attempt is a trial.

### G4. Memory layers and anti-overfitting controls

The memory follows the "relational source of truth, derived summaries" design. Complex memory architectures often fail to beat simple baselines ([memory survey](https://www.arxiv.org/pdf/2602.19320)), and executable, verified procedural memory has the strongest evidence ([Voyager](https://arxiv.org/abs/2305.16291); [FunSearch](https://www.nature.com/articles/s41586-023-06924-6)).

| Layer | Store | Content | Write rule |
|---|---|---|---|
| Episodic | SQL ledger + Parquet | Every simulation: expression, hashes, settings, raw JSON, checks, daily PnL, which segments were shown | Append-only, deterministic code only |
| Statistical | SQL projections | Bandit posteriors, repair posteriors, family DSR/PBO, N_eff, V[SR], alpha-wealth | Recomputed from episodic data; versioned code |
| Procedural | Template and recipe library | Human templates plus *validated* skeletons, with measured hit rates | A human promotes them (L1/L2) |
| Semantic | Lessons table | LLM-written summaries **citing ledger IDs**, with confidence and decay | Re-verified against SQL aggregates before use; never used as a reward |
| Negative | Failure constraints | Deprecated skeletons and "do-not-try" field × operator pairs | From abandonment events (after Chain-of-Alpha's deprecated pool [Chain-of-Alpha](https://arxiv.org/abs/2508.06312v2) and FactorMiner's failure constraints [FactorMiner](https://arxiv.org/html/2602.14670v1)) |
| Similarity | Hash and subtree index (optional pgvector over card text) | Near-duplicate retrieval | Derived |

Five controls guard against meta-overfitting:
- **Rewards are deflated** and come from search-segment statistics only.
- **OS and live outcomes are calibration-only.** They are never a bandit reward, because that would convert OS data into IS data.
- **Priors and minimum-evidence thresholds** apply before pruning an arm.
- **Top arms and "dead" arms are re-evaluated periodically**, to correct the winner's curse.
- **Any change to prompts, templates or the scheduler is A/B tested on a frozen replay set** before a human approves its rollout. DSPy-style prompt optimisation is allowed offline only, and only against a deflated, held-out metric ([DSPy](https://arxiv.org/abs/2310.03714)).

---

## H. Implementation blueprint: repository, contracts, schemas and workflows

The code below is a **design skeleton** to implement against: it was written for this report and has not been run. The endpoint paths carry evidence labels, and each one needs a contract test against recorded responses from *your* account before you rely on it.

### H1. Repository layout

```
qros/                                   # "Quantitative Research OS"
├── pyproject.toml                      # requires-python = ">=3.12,<3.15"; dev on 3.13
├── uv.lock                             # hashes pinned; dependency cooldown policy
├── configs/
│   ├── engine.yaml                     # platform, rate, budgets, gates, llm tiers
│   ├── autonomy.yaml                   # level, unlock attestations, whitelists
│   ├── grids.yaml                      # windows {5,20,60,120,252}, settings grids
│   ├── templates/*.yaml                # human-authored hypothesis templates
│   └── signatures/operators.yaml       # curated operator signatures (types, units)
├── src/qros/
│   ├── core/        ids.py events.py hashing.py clock.py errors.py
│   ├── objective/   schema.py interpret_llm.py validate.py resolve.py clarify.py
│   ├── policy/      autonomy.py guard.py rules.py           # compliance as code
│   ├── catalog/     options.py operators.py datasets.py fields.py snapshot.py diff.py
│   ├── profile/     genius.py pyramids.py quotas.py
│   ├── ir/          types.py ast.py grammar.lark parser.py printer.py typecheck.py
│   │                canon.py merkle.py complexity.py tags.py lint.py
│   ├── hypotheses/  cards.py drafter_llm.py sketch_llm.py sources.py
│   ├── generate/    fill.py mutate.py grid.py qd_archive.py
│   ├── prescreen/   features.py surrogate.py novelty.py
│   ├── plan/        planner.py allocator.py budget.py stopping.py
│   ├── platform/    port.py brain_http.py auth.py persona.py ratelimit.py errors.py fake.py
│   ├── execution/   broker.py jobs.py reconcile.py recovery.py
│   ├── evaluate/    fetch.py returns.py psr_dsr.py onc.py cscv.py multitest.py
│   │                bootstrap.py ledoit_wolf.py robustness.py portfolio.py holdout.py gate.py
│   ├── diagnose/    taxonomy.py rules.py repairs.py explainer_llm.py learning.py
│   ├── memory/      ledger.py projections.py posteriors.py lessons.py
│   ├── human/       inbox.py dossier.py notify.py submit.py      # only path to submit
│   ├── llm/         client.py prompts/ schemas.py cache.py budget.py
│   ├── plugins/     registry.py capability.py
│   └── interfaces/  cli.py mcp_readonly.py dashboard/
├── migrations/                         # Alembic
├── tests/
│   ├── unit/  property/ (Hypothesis: round-trip, canon idempotence, typecheck closure)
│   ├── contract/ (recorded BRAIN fixtures per endpoint, with evidence label)
│   ├── chaos/ (kill -9 mid-poll, 429 storms, persona mid-campaign)
│   ├── stats/ (null-calibration Monte Carlo for DSR/PBO/Holm gates)
│   └── replay/ (frozen ledger slices for scheduler/prompt A/B)
└── bench/  arms/ protocol.yaml analysis.py
```

### H2. Core Python Protocols

```python
# src/qros/platform/port.py
from typing import Protocol, Sequence, Mapping, Any
from qros.core.types import SimRequest, SimHandle, SimStatus, AlphaRecord, CheckReport, RecordSet, Catalog

class BrainPort(Protocol):
    """The ONLY network boundary to BRAIN. Evidence labels per method."""
    async def authenticate(self) -> "AuthState": ...                     # POST /authentication  [A]
    async def auth_state(self) -> "AuthState": ...                       # GET  /authentication  [A]
    async def complete_persona(self, location: str) -> "AuthState": ...  # POST persona Location [A] (after human browser step)
    async def simulation_options(self) -> Mapping[str, Any]: ...         # OPTIONS /simulations  [A]
    async def list_operators(self) -> Sequence[Mapping[str, Any]]: ...   # GET /operators        [B]
    async def list_datasets(self, **flt) -> Sequence[Mapping[str, Any]]: ... # GET /data-sets or /datasets [B/D: path conflict]
    async def list_fields(self, **flt) -> Sequence[Mapping[str, Any]]: ...   # GET /data-fields     [B] (limit<=50 in wqb [B])
    async def create_simulation(self, reqs: Sequence[SimRequest]) -> SimHandle: ...  # POST /simulations (1, or 2..10) [A]
    async def poll(self, handle: SimHandle) -> SimStatus: ...            # GET Location + Retry-After [A]
    async def get_alpha(self, alpha_id: str) -> AlphaRecord: ...        # GET /alphas/{id}      [A]
    async def get_checks(self, alpha_id: str) -> CheckReport: ...        # GET /alphas/{id}/check [B]
    async def get_recordset(self, alpha_id: str, name: str) -> RecordSet: ...  # /alphas/{id}/recordsets/{name} [A]
    async def correlation(self, alpha_id: str, kind: str) -> Mapping[str, Any]: ...  # /correlations/{self|prod} [A via ace_lib]
    async def diversity(self, user_id: str) -> Mapping[str, Any]: ...    # /users/{id}/activities/diversity [A]
    async def list_my_alphas(self, **flt) -> Sequence[AlphaRecord]: ...  # GET /users/self/alphas [B]

class SubmitPort(Protocol):
    """Separate capability object; constructed ONLY by human/submit.py after interactive confirm."""
    async def submit(self, alpha_id: str, confirmation: "HumanConfirmation") -> "SubmitOutcome": ...  # POST /alphas/{id}/submit [A via ace_lib]

class Generator(Protocol):
    name: str
    min_autonomy: "AutonomyLevel"
    def propose(self, ctx: "GenContext", n: int) -> list["Candidate"]: ...

class Scorer(Protocol):                     # surrogate / novelty; never an LLM judge
    def score(self, cands: Sequence["Candidate"]) -> list[float]: ...

class Gate(Protocol):
    version: str
    def decide(self, cand_id: str, ledger: "LedgerView") -> "GateDecision": ...

class RepairPolicy(Protocol):
    def propose(self, diag: "Diagnosis", ctx: "RepairContext") -> list["RepairAction"]: ...

class Allocator(Protocol):
    def next_batch(self, queue: "CandidateQueue", slots: int, budget: "BudgetState") -> list["Candidate"]: ...

class Notifier(Protocol):
    async def notify(self, req: "ApprovalRequest") -> None: ...
```

### H3. Pydantic data models

```python
# src/qros/objective/schema.py
from enum import Enum
from typing import Literal, Optional, Generic, TypeVar
from pydantic import BaseModel, Field, model_validator
T = TypeVar("T")

class Source(str, Enum):
    EXPLICIT = "explicit"; PROFILE = "profile_default"; INFERRED = "inferred"; SYSTEM = "system_default"

class Prov(BaseModel, Generic[T]):
    value: T
    source: Source
    confidence: float = Field(ge=0, le=1, default=1.0)
    evidence: Optional[str] = None          # quoted span from the user's text

class Intent(str, Enum):
    DISCOVER="discover"; PROFILE_PROGRESSION="profile_progression"; LOW_CORRELATION="low_correlation"
    REPAIR="repair"; OPTIMIZE="optimize"; DIAGNOSE="diagnose"; EXPLORE_DATASET="explore_dataset"; BENCHMARK="benchmark"

class AutonomyLevel(int, Enum):
    L0_ASSIST=0; L1_HUMAN_SOURCED=1; L2_LLM_ASSISTED=2; L3_SANDBOX=3

class Scope(BaseModel):
    instrument_type: Literal["EQUITY"] = "EQUITY"     # only equity today [A]
    regions: Prov[list[str]]
    universes: Prov[list[str]]
    delays: Prov[list[int]]
    datasets: Prov[list[str]] = Prov(value=[], source=Source.SYSTEM)
    data_categories: Prov[list[str]] = Prov(value=[], source=Source.SYSTEM)
    themes: Prov[list[str]] = Prov(value=[], source=Source.SYSTEM)       # validated against human-entered theme registry
    families: Prov[list[str]] = Prov(value=[], source=Source.SYSTEM)

class HardConstraint(BaseModel):
    key: str                      # e.g. "turnover_max", "max_operators", "neutralization_in", "exclude_datasets"
    op: Literal["<=", ">=", "==", "in", "not_in"]
    value: float | int | str | list[str]
    source: Source

class SoftPreference(BaseModel):
    key: str; target: float | str; weight: float = Field(gt=0, le=1); source: Source

class Target(BaseModel):
    metric: Literal["gate_passing_count", "marginal_dsr2", "pyramid_coverage_gain",
                    "power_pool_eligible_count", "repair_success", "diagnosis_report"]
    direction: Literal["max", "min"] = "max"

class Budget(BaseModel):
    sims_total: int = Field(gt=0)
    sims_per_day: int = Field(gt=0)
    llm_usd: float = Field(ge=0)
    wall_clock_hours: float = Field(gt=0)
    family_trials_max: int = 50
    lineage_depth_max: int = 5
    @model_validator(mode="after")
    def _sane(self):
        assert self.sims_per_day <= self.sims_total
        return self

class Permissions(BaseModel):
    autonomy: AutonomyLevel = AutonomyLevel.L1_HUMAN_SOURCED
    submission: Literal["human_only"] = "human_only"     # not configurable
    allow_sign_flip: bool = True
    allow_settings_search: bool = True

class ObjectiveSpec(BaseModel):
    spec_id: str; version: int = 1; raw_text: str
    intent: Prov[Intent]
    scope: Scope
    hard: list[HardConstraint] = []
    soft: list[SoftPreference] = []
    targets: list[Target]
    budget: Budget
    permissions: Permissions
    validation: Optional["ValidationReport"] = None
    content_hash: Optional[str] = None                 # sha256(json.dumps(model_dump(mode="json"), sort_keys=True))

class ValidationIssue(BaseModel):
    field: str; severity: Literal["error", "warning", "clarify"]; message: str; evidence_label: Literal["A","B","C","D"]

class ValidationReport(BaseModel):
    feasible: bool; issues: list[ValidationIssue]; catalog_snapshot_id: str

class HypothesisCard(BaseModel):
    card_id: str; title: str
    mechanism: str = Field(min_length=100)             # >=100 chars mirrors Power Pool rationale [A]
    expected_sign: Literal["+", "-"]; horizon: Literal["days", "weeks", "months", "quarters"]
    data_categories: list[str]; family: str
    literature_refs: list[str] = []
    origin: Literal["human", "llm_draft", "literature_list"]
    adopted_by: Optional[str] = None                    # REQUIRED before simulation at L1/L2
    adopted_at: Optional[str] = None

class SimSettings(BaseModel):
    instrumentType: Literal["EQUITY"] = "EQUITY"; region: str; universe: str; delay: int
    decay: int = Field(ge=0); neutralization: str; truncation: float = Field(ge=0, le=1)
    pasteurization: str = "ON"; unitHandling: str = "VERIFY"; nanHandling: str = "OFF"
    language: str = "FASTEXPR"; visualization: bool = False
    testPeriod: str = "P1Y6M"; maxTrade: str = "OFF"; maxPosition: Optional[str] = None   # keys per official example [A]

class Candidate(BaseModel):
    cand_id: str; card_id: Optional[str]; family_id: str
    expression: str; canonical: str
    h_sim: str; h_expr: str; h_skel: str; h_shape: str; h_abs: str
    settings: SimSettings
    complexity: dict[str, int]; tags: dict[str, str]
    parents: list[tuple[str, str]] = []                 # (parent_id, op)
    actor: Literal["human", "llm", "gp", "rule"]

class GateDecision(BaseModel):
    cand_id: str; stage: Literal["search", "family", "validation"]
    passed: bool; reasons: list[str]
    dsr: Optional[float]; n_eff: Optional[float]; v_sr: Optional[float]
    pbo: Optional[float]; holm_p: Optional[float]; by_q: Optional[float]
    delta_sr2: Optional[float]; gate_version: str; thresholds_hash: str

class ApprovalRequest(BaseModel):
    req_id: str
    kind: Literal["adopt_hypothesis", "submit_alpha", "persona_reauth", "raise_budget", "unlock_level", "promote_template"]
    payload_ref: str; expires_at: str; created_at: str
```

### H4. SQL schema (SQLite/Postgres-compatible DDL, core tables)

```sql
CREATE TABLE events (                      -- append-only source of truth
  event_id      TEXT PRIMARY KEY, ts TIMESTAMP NOT NULL, actor TEXT NOT NULL,   -- human:<id>|llm:<model>|rule|gp
  kind          TEXT NOT NULL,             -- objective.created, cand.compiled, sim.submitted, gate.decided ...
  entity_id     TEXT NOT NULL, payload JSON NOT NULL, code_version TEXT NOT NULL, config_hash TEXT
);
CREATE TABLE objectives (spec_id TEXT PRIMARY KEY, version INT, raw_text TEXT, spec JSON, content_hash TEXT,
  approved_by TEXT, approved_at TIMESTAMP, status TEXT);
CREATE TABLE campaigns (campaign_id TEXT PRIMARY KEY, spec_id TEXT REFERENCES objectives, autonomy INT,
  status TEXT, budget JSON, started_at TIMESTAMP, stopped_at TIMESTAMP, stop_reason TEXT);
CREATE TABLE hypotheses (card_id TEXT PRIMARY KEY, card JSON, origin TEXT, adopted_by TEXT, adopted_at TIMESTAMP);
CREATE TABLE families (family_id TEXT PRIMARY KEY, card_id TEXT, h_shape TEXT, region TEXT, delay INT,
  is_window TEXT, trials INT DEFAULT 0, best_dsr REAL, pbo REAL, status TEXT);
CREATE TABLE candidates (cand_id TEXT PRIMARY KEY, campaign_id TEXT, family_id TEXT REFERENCES families,
  expression TEXT, canonical TEXT, h_sim TEXT UNIQUE, h_expr TEXT, h_skel TEXT, h_shape TEXT, h_abs TEXT,
  settings JSON, complexity JSON, tags JSON, actor TEXT, state TEXT, created_at TIMESTAMP);
CREATE INDEX ix_cand_skel ON candidates(h_skel);  CREATE INDEX ix_cand_state ON candidates(state);
CREATE TABLE lineage (child_id TEXT, parent_id TEXT, op TEXT, actor TEXT, PRIMARY KEY(child_id, parent_id));
CREATE TABLE sim_jobs (job_id TEXT PRIMARY KEY, cand_ids JSON, idempotency_key TEXT UNIQUE,
  state TEXT CHECK (state IN ('queued','posting','submitted','polling','done','error','unknown')),
  location TEXT, posted_at TIMESTAMP, last_poll_at TIMESTAMP, attempts INT DEFAULT 0, error JSON);
CREATE TABLE simulations (sim_id TEXT PRIMARY KEY, cand_id TEXT REFERENCES candidates, alpha_id TEXT,
  status TEXT, raw JSON, is_metrics JSON, train_metrics JSON, test_metrics_sealed JSON,   -- sealed: gatekeeper only
  completed_at TIMESTAMP, pnl_path TEXT, counted_as_trial BOOLEAN DEFAULT TRUE);
CREATE TABLE checks (alpha_id TEXT, name TEXT, result TEXT, limit_val REAL, value REAL, year INT, fetched_at TIMESTAMP,
  PRIMARY KEY(alpha_id, name, year));
CREATE TABLE gate_decisions (cand_id TEXT, stage TEXT, decision JSON, gate_version TEXT, decided_at TIMESTAMP,
  PRIMARY KEY(cand_id, stage));
CREATE TABLE holdout_looks (cand_id TEXT PRIMARY KEY, segment TEXT, looked_at TIMESTAMP, wealth_before REAL,
  alpha_spent REAL, passed BOOLEAN);
CREATE TABLE diagnoses (diag_id TEXT PRIMARY KEY, cand_id TEXT, layer TEXT, code TEXT, evidence JSON, explainer_text TEXT);
CREATE TABLE repairs (repair_id TEXT PRIMARY KEY, diag_id TEXT, action TEXT, child_cand_id TEXT, success BOOLEAN);
CREATE TABLE arm_posteriors (arm_key TEXT PRIMARY KEY, parent_key TEXT, s REAL, f REAL, kappa REAL, mu_parent REAL,
  updated_at TIMESTAMP);
CREATE TABLE repair_posteriors (code TEXT, action TEXT, ctx TEXT, s REAL, f REAL, PRIMARY KEY(code, action, ctx));
CREATE TABLE trial_counters (region TEXT, delay INT, is_window TEXT, m_total INT, n_eff REAL, v_sr REAL,
  computed_at TIMESTAMP, PRIMARY KEY(region, delay, is_window));        -- NEVER reset
CREATE TABLE lessons (lesson_id TEXT PRIMARY KEY, text TEXT, cites JSON, confidence REAL, verified_at TIMESTAMP, decay REAL);
CREATE TABLE approvals (req_id TEXT PRIMARY KEY, kind TEXT, payload_ref TEXT, status TEXT, decided_by TEXT, decided_at TIMESTAMP);
CREATE TABLE submissions (alpha_id TEXT PRIMARY KEY, req_id TEXT REFERENCES approvals, submitted_at TIMESTAMP,
  platform_status TEXT, final_checks JSON);
CREATE TABLE catalog_snapshots (snapshot_id TEXT PRIMARY KEY, fetched_at TIMESTAMP, options_hash TEXT, level TEXT, payload_path TEXT);
CREATE TABLE llm_calls (call_id TEXT PRIMARY KEY, role TEXT, model TEXT, prompt_hash TEXT, input_tokens INT,
  output_tokens INT, cached_tokens INT, usd REAL, response JSON, ts TIMESTAMP);
CREATE TABLE rate_state (account TEXT, endpoint TEXT, limit_val INT, remaining INT, reset_at TIMESTAMP, slots_est INT,
  PRIMARY KEY(account, endpoint));
```

### H5. Configuration (YAML example; every numeric default is a design choice unless labelled)

```yaml
# configs/engine.yaml
platform:
  base_url: "https://api.worldquantbrain.com"     # [A]
  account_alias: "me"                             # credentials via OS keyring, never in YAML
  catalog_refresh: "daily"                        # plus on any 400 NOT_ENTITLED
  verify_on_start: [options, auth_permissions, ratelimit_headers]
rate:
  daily_cap_fraction_of_remaining: 0.5            # "low intensity" posture
  daily_cap_absolute: 600                         # community self-cap example [C]; raise deliberately
  slots_initial: 2                                # adaptive (AIMD); community reports 2–10 [B/D]
  slots_max: 8                                    # consultants: up to 8 multi-sims [A]
  multi_sim_batch: 10                             # 2..10, needs MULTI_SIMULATION [A]
  poll_min_s: 5
  poll_max_s: 120
  correlation_min_interval_s: 180                 # one in-flight per account [B]
  circuit_breaker: {consecutive_5xx: 5, cooldown_s: 600}
autonomy:
  level: L1_HUMAN_SOURCED
  l3_unlock_attestation: null                     # must reference written WorldQuant confirmation to unlock
  submission: human_only                          # immutable
search:
  window_grid: [5, 20, 60, 120, 252]              # official guidance [A]
  decay_grid: [0, 2, 4, 8, 15]
  truncation_grid: [0.05, 0.08, 0.10]             # recommended range 0.05–0.1 [A]
  neutralization_by_category:                     # official recommendation [A]
    fundamental: [INDUSTRY]; analyst: [INDUSTRY]; earnings: [INDUSTRY]; shortinterest: [INDUSTRY]
    news: [SUBINDUSTRY]; option: [MARKET, SECTOR]; pv: [MARKET, SECTOR]
    sentiment: [INDUSTRY, SUBINDUSTRY]; macro: [MARKET, SECTOR, INDUSTRY]; model: [ANY]
  max_fields_per_family: 10
  test_period: "P1Y6M"                            # lock-box [A setting]
allocation:
  algorithm: top_two_thompson
  discount_gamma: 0.99
  explore_floor: 0.10
  kappa_min: 2
gates:
  brain_checks: constraints_from_check_endpoint    # runtime truth: /check limits [B]
  search: {dsr_min: 0.5}
  family: {pbo_max: 0.3, oos_is_slope_min: 0.0, p_oos_loss_max: 0.2, cscv_S: 10, embargo_days: auto}
  validation: {dsr_min: 0.95, holm_alpha: 0.05, by_q: 0.10, t_floor: 3.0,
               plateau_ratio: 0.7, positive_years_min: 0.75, max_year_pnl_share: 0.40,
               delta_sr2_min_ann: 0.0, bootstrap_B: 2000}
  online_fdr: {method: alpha_investing, initial_wealth: 0.05, payout: 0.05}
stopping:
  family_dsr_stall: {delta: 0.05, batches: 3}
  family_variants_without_progress: 40
  lineage_depth_max: 5
llm:
  provider: anthropic
  tiers: {bulk: "<cheap-model-id>", reasoning: "<strong-model-id>"}   # verify model ids at implementation time
  structured_outputs: strict
  prompt_cache: {catalog_context: true, ttl: "1h"}
  batch_api_for: [hypothesis_drafts, reflections]
  usd_daily_cap: 10
storage: {ledger: "sqlite:///qros.db", pnl_dir: "data/pnl", wal: true}
notify: {channels: [cli, email], persona_ttl_min: 30}
```

The autonomy policy (`configs/autonomy.yaml`) is checked by the Guard on every action:

```yaml
levels:
  L0_ASSIST:        {simulate: manual_click, generate: none, repair: suggest_only}
  L1_HUMAN_SOURCED: {simulate: auto, generate: [template_fill, grid], repair: [whitelist_rule], card_adoption: human}
  L2_LLM_ASSISTED:  {simulate: auto_after_adoption, generate: [template_fill, grid, llm_sketch], repair: [whitelist_rule, llm_ranked],
                     card_adoption: human, banner: "Ambiguous under 'DO NOT use automation as a source for generating Alpha ideas'"}
  L3_SANDBOX:       {simulate: auto, generate: [llm_draft, typed_mutation, random_grammar], repair: all,
                     requires: l3_unlock_attestation, submit: never}
forbidden_always: [auto_submit, ui_scraping, forum_scraping, noise_injection_for_correlation,
                   multi_account, publish_alphas, shorten_is_period, persona_bypass]
```

### H6. API adapter: POST once, poll on Retry-After, classify every 429

```python
# src/qros/platform/brain_http.py  (abridged)
class PersonaRequired(Exception):
    def __init__(self, location: str): self.location = location
class ConcurrencyLimited(Exception): ...
class DailyQuotaExhausted(Exception):
    def __init__(self, reset_s: float | None): self.reset_s = reset_s
class AmbiguousWrite(Exception): ...

class BrainHttp(BrainPort):
    def __init__(self, client: httpx.AsyncClient, creds: "CredentialSource", rate: "RateGovernor", ledger: "Ledger"):
        ...

    async def _request(self, method: str, url: str, *, write: bool, **kw) -> httpx.Response:
        await self.rate.acquire(endpoint_family(url))                     # per-endpoint limiter (account-wide)
        try:
            r = await self.client.request(method, url, **kw)
        except (httpx.TransportError, httpx.TimeoutException) as e:
            if write: raise AmbiguousWrite(url) from e                    # NEVER auto-retry a POST
            raise
        self.rate.observe(url, r.headers)                                 # X-Ratelimit-* [A]
        if r.status_code == 401:
            if r.headers.get("WWW-Authenticate", "").lower().startswith("persona"):
                raise PersonaRequired(r.headers["Location"])              # [A]
            if write: raise AmbiguousWrite(url)                           # re-auth, then reconcile; no replay
            await self.authenticate(); return await self._request(method, url, write=False, **kw)
        if r.status_code == 429:
            code = _detail_code(r)                                        # body detail [B]
            if code == "CONCURRENT_SIMULATION_LIMIT_EXCEEDED": raise ConcurrencyLimited()
            if code == "DAILY_SIMULATION_LIMIT_EXCEEDED":
                raise DailyQuotaExhausted(_float(r.headers.get("X-Ratelimit-Reset")))
            await asyncio.sleep(_retry_after(r, default=5.0, cap=90.0))  # THROTTLED / other
            if write: raise AmbiguousWrite(url)
            return await self._request(method, url, write=False, **kw)
        return r

    async def create_simulation(self, reqs):
        body = reqs[0].model_dump() if len(reqs) == 1 else [q.model_dump() for q in reqs]   # 2..10 for multi [A]
        r = await self._request("POST", f"{self.base}/simulations", write=True, json=body)
        if r.status_code == 400: raise ValidationFailed(r.json())        # per-field errors [A]
        return SimHandle(location=r.headers["Location"])                 # caller persists BEFORE polling

    async def poll(self, h):
        r = await self._request("GET", h.location, write=False)
        ra = r.headers.get("Retry-After")
        body = r.json() if r.content else {}
        if ra is not None:                                               # still running [A][B]
            return SimStatus(done=False, retry_after=clamp(float(ra), 5, 120), progress=body.get("progress"))
        return SimStatus(done=True, status=body.get("status"), alpha_id=body.get("alpha"),
                         children=body.get("children"), error=body.get("message"), location=body.get("location"))
```

The **Broker** wraps this adapter in a durable loop (DBOS steps in tier 2, the job table in tier 1). Each job moves through `queued → posting → submitted(location persisted) → polling → done/error/unknown`. The concurrency semaphore is enforced in the database, never in memory alone, because 429s are account-scoped, not process-scoped ([lavender1203 MCP](https://github.com/lavender1203/world-quant-brain-mcp)) [B].

### H7. Plugin and capability interface

```python
# src/qros/plugins/capability.py
class CapabilityManifest(BaseModel):
    name: str; version: str
    kind: Literal["generator", "scorer", "repair", "dataset_advisor", "gate_extension", "notifier", "backend"]
    min_autonomy: AutonomyLevel                 # Guard refuses to load above current level
    needs_network: bool = False                 # only 'backend' kind may be True
    writes: list[Literal["candidates", "lessons", "templates"]] = []   # never 'gate', 'ledger.events.raw'
    evidence: list[str] = []                    # citations backing the capability

class Capability(Protocol):
    manifest: CapabilityManifest
    def register(self, registry: "Registry") -> None: ...

# Discovery: decorator registry in-tree; importlib.metadata entry points group "qros.capabilities" for third parties.
```

The sandboxing rule follows from the self-modification evidence. Plugins may add generators, scorers, repairs and notifiers. **No plugin may register code in the Evaluation plane's decision path.** `gate_extension` plugins can only *add* rejections, never approvals, and they need human approval to enable. Systems that rewrite their own code demonstrably hack their objectives even when the checkers are hidden ([Darwin Gödel Machine](https://arxiv.org/abs/2505.22954)).

### H8. Key algorithms (pseudocode)

**Campaign loop.** A deterministic orchestrator in which the LLM appears only inside the `draft`/`sketch`/`explain` calls.

```
run_campaign(spec):
  guard.assert_allowed(spec)                               # autonomy, forbidden list, platform rules
  cat ← catalog.snapshot(); prof ← profile.load()
  plan ← planner.plan(spec, cat, prof)                     # families from adopted cards/templates, stage budgets
  while not stopping.any(plan, ledger, spec.budget):
      if broker.paused(): wait_event(persona_done | quota_reset | human_resume); continue
      for card in plan.cards_needing_candidates():
          sketches ← card.sketches or llm.sketch(card, cat)              # schema-constrained
          for s in sketches: cands += fill(s, cat, spec, grids)          # holes from catalog ∩ spec
      cands ← [c for c in canonicalize_all(cands) if not ledger.seen(c.h_sim) and lint(c).ok and guard.ok(c)]
      admitted ← prescreen.admit(cands)                    # surrogate + ε-random, logs propensities
      batch ← allocator.next_batch(admitted, broker.free_slots(), budget)
      broker.enqueue(batch)                                # durable; returns immediately
      for res in broker.completed():                       # async completions
          ledger.record_trial(res)                         # TRIAL COUNTED here, incl. failures
          fetch_checks_and_pnl(res)
          d ← gate.search_stage(res)                       # BRAIN checks as constraints + DSR_search
          allocator.update(res.arm, reward=d.passed)
          if not d.passed:
              diag ← diagnose(res); for a in repair_policy.propose(diag): queue_child(a)
          else:
              family.update(res)
              if family.ready_for_selection(): run_family_stage(family)
  close(campaign)

run_family_stage(fam):
  pbo ← cscv(fam.pnl_matrix(all_variants), S=10, embargo=fam.max_holding())
  for c in fam.top_by_dsr():
      if pbo > θ_pbo or not robustness(c) or delta_sr2(c, own_pool) ≤ θ_Δ: abandon(c); continue
      if holdout.look_once(c) and online_fdr.test(c.p_value):        # sealed test-period reveal
          inbox.request("submit_alpha", dossier(c))                   # human decides
```

**Top-two Thompson allocation with hierarchical shrinkage.**

```
next_batch(queue, slots):
  arms ← feasible_arms(queue)
  for a in arms: μp ← shrunk_parent_mean(a); κ ← max(κ_min, eb_kappa(siblings(a)))
                 post[a] ← Beta(κ·μp + S_a, κ·(1−μp) + F_a)
  picks ← []
  while |picks| < slots:
      if rand() < ε: a ← uniform(arms)
      else: θ ← {a: sample(post[a]) · value_hit(a) · (1 − sat(a))}
            a1 ← argmax θ; a ← a1 if rand() < β else argmax_{a≠a1} resample(θ)
      picks.append(queue.best_in_arm(a, by=surrogate_score))
  return picks
update(a, y): S_a ← γ·S_a + y; F_a ← γ·F_a + (1−y)        # discount all arms per batch
```

**Deflated Sharpe gate.**

```
dsr(c):
  r ← daily_returns(c, segment="train")                     # diff cumulative PnL [B], / book
  sr ← mean(r)/std(r); g3 ← skew(r); g4 ← kurt_raw(r); T ← len(r)
  N, V ← ledger.n_eff_and_var(region, delay, window)        # ONC or ρ̄ estimator over ALL trials
  sr0 ← sqrt(V)·((1−γ)·Z⁻¹(1−1/N) + γ·Z⁻¹(1−1/(N·e)))
  return Φ((sr − sr0)·sqrt(T−1) / sqrt(1 − g3·sr + (g4−1)/4·sr²))
```

**Repair loop with stopping.**

```
repair(cand, diag):
  if diag.layer in {statistical-terminal, correlation-terminal}: return abandon
  if depth(cand) ≥ D_max or family.stopped: return abandon
  actions ← whitelist(diag.code, autonomy) ∩ not_tried(cand)
  a ← argmax_a ThompsonDraw(repair_post[diag.code, a, ctx(cand)])
  child ← apply(a, cand) ; assert lint(child).ok and not ledger.seen(child.h_sim)
  enqueue(child, lineage=(cand, "repair:"+diag.code))
on_result(child): success ← passes(diag.check) ∧ LW_test(child, parent, α/siblings) ∧ dsr(child) ≥ dsr(parent)
                  repair_post.update(diag.code, a, ctx, success)
```

**Objective resolution.**

```
resolve(nl_text, profile, catalog):
  draft ← llm.extract(nl_text, schema=ObjectiveSpec, reason_first=True)   # strict structured output
  for f in fields(draft): draft[f].source ← explicit if span_found(nl_text, f) else inferred
  spec ← merge(precedence=[platform_rules, explicit, profile_defaults, inferred, system_defaults])
  issues ← validate(spec, catalog)                       # regions/universes/delays via OPTIONS; datasets/fields via catalog
  issues += validate_themes(spec, theme_registry)       # no verified theme API → human-maintained registry [D]
  questions ← [f for f in spec if f.source==inferred ∧ f.confidence<τ ∧ budget_share(f)>κ]
  return spec, issues, questions                         # user approves → frozen + hashed
```

### H9. CLI commands

```bash
qros verify-platform                 # OPTIONS /simulations, auth permissions, X-Ratelimit snapshot; writes facts table
qros catalog refresh --region USA --delay 1 --universe TOP3000
qros objective parse "Find low-correlation EUR fundamental alphas for my weakest pyramid. 300 sims, \
     turnover under 20%, max 6 operators. Do not submit anything."
qros objective show obj_7f3c --provenance     # explicit/inferred/default per field + validation issues
qros objective approve obj_7f3c               # freezes + hashes spec
qros cards add configs/templates/gross_profitability.yaml     # human-authored hypothesis (L1)
qros cards draft --theme "analyst revisions" --n 5            # L2 only: LLM drafts → inbox for adoption
qros campaign run obj_7f3c --level L1 --dry-run               # shows plan, families, trial budgets, est. sims/day
qros campaign run obj_7f3c --level L1
qros campaign status cmp_19a --watch
qros auth persona                                             # prints pending inquiry URL; resumes after completion
qros inbox list && qros inbox review req_44                   # dossier: rationale, train stats, DSR, PBO, corr, plateau
qros submit alp_XXXX                                          # interactive; shows quota, final /check; requires typed confirm
qros diagnose --campaign cmp_19a --since 7d                   # failure taxonomy report, repair success posteriors
qros ledger stats --region EUR --delay 1                      # M_total, N_eff, V[SR], MinBTL headroom, alpha-wealth
qros bench run bench/protocol.yaml --arms T,H,Y --budget 700 --interleave daily
```

### H10. Example workflows

**1. Region, theme and dataset discovery.** The user types: *"Explore EUR news data this week for the current news theme; 200 simulations."*

1. The Objective Compiler resolves EUR from explicit text and checks it against `OPTIONS`.
2. "news" maps to data category `news` [A] and to the news datasets available in the EUR/D1/TOP2500 catalog.
3. "this week's theme" is checked against the human-maintained theme registry. Themes run 1–3 weeks, Monday to Sunday EST, and multiple-theme multipliers combine as sum − count + 1 [A] ([Multiplier Rules](https://platform.worldquantbrain.com/learn/documentation/themes/multiplier-rules)). If no theme is registered, the compiler asks.
4. The neutralization prior is Subindustry, as recommended for News [A].
5. Cards come from the user's template library, for example tone underreaction. The news and sentiment family is graded B in the research notes' family table. Its standard reference, Tetlock (2007), comes from background knowledge and was not verified.
6. Vector news fields are auto-reduced by `vec_*` at compile time.

**2. Low-correlation search.**
1. The planner loads the user's ACTIVE alphas' daily PnL and clusters them (ONC).
2. It marks saturated clusters and sets `sat(a)` high for arms mapping to them.
3. It biases toward under-utilised data categories, using Alpha Count, User Count, Dataset Value Score and the pyramid multiplier [A].
4. The `marginal_dsr2` target replaces raw Sharpe.
5. Prod-correlation is checked only for validated finalists, because the endpoint allows one in-flight call per account [B].

**3. Repair or optimise an existing alpha.**
1. The alpha is imported (`qros import alp_X`), and its expression is parsed, canonicalised and placed in a new family whose trial counter *includes all prior variants the user remembers or the ledger holds*.
2. Diagnosis runs on its checks.
3. Only whitelisted repairs for the failing codes run, with lineage depth ≤ 5.
4. Plateau and Ledoit–Wolf tests prevent "improvements" that are noise.
5. A "shorten IS" or "add noise" request is refused with a citation of the rule [A].

**4. Diagnose failures.** `qros diagnose` aggregates the taxonomy codes by family, dataset and settings. It reports repair posteriors and the explainer's ranked root causes, each citing ledger IDs. It spends **zero simulations** unless the user approves a targeted probe, for example the documented field-profiling recipes such as `datafield != 0 ? 1 : 0` with neutralization NONE and decay 0 [A] ([Understanding Data](https://platform.worldquantbrain.com/learn/documentation/understanding-data/data)).

**5. Profile progression.** The Profile Service gathers the inputs:
- pyramid counts from `GET /users/<id>/activities/diversity?grouping=region,delay,dataCategory` [A];
- the Genius level and operator and field access from the catalog;
- the quarterly thresholds, which are not public, so the user enters them from the Genius dashboard;
- the submission quota of 4 per day [A].

A pyramid needs ≥ 3 alphas in a region × delay × category [A]. The planner sets `pyramid_coverage_gain` as a target and turns on the Genius tie-break preference for fewer distinct operators and fields per alpha but more distinct ones overall [A] ([Brain Genius](https://platform.worldquantbrain.com/learn/documentation/consultant-information/brain-genius)).

The statistical gate is **never relaxed** for profile goals. A pyramid filled with deflation-failing alphas still counts toward signals, but it threatens Combined Alpha Performance, which is measured on OS Sharpe [A], and it risks decommissioning for "prolonged underperformance" [A]. Payment and quality-factor formulas are not public [D]. The engine does not optimise for them.

---

## I. Benchmarking: six generators, one simulation budget, no invented results

No public benchmark runs on WorldQuant BRAIN. BRAIN's data fields cannot be redistributed, so results only reproduce inside an account holder's own environment ([zl3311/alpha-mining](https://github.com/zl3311/alpha-mining)). Most alpha-mining papers report IC/RankIC on Qlib CSI300/500, and few equalise the evaluation budget across methods ([AlphaBench](https://iclr.cc/virtual/2026/poster/10008434); [AlphaEval](https://arxiv.org/html/2508.13174v1)). A 2026 audit warns that "simple untrained references also show positive associations", so a positive distribution of results "does not establish incremental agent skill" ([Auditing LLM Alpha-Factor Mining](https://arxiv.org/pdf/2610.29500)). The protocol below is a methodology only. No results are claimed.

### I1. Arms (all compiled through the same IR, broker and gate)

| Arm | Generator | What it isolates |
|---|---|---|
| **R** Random | Uniform sampling from the typed grammar, with fields restricted to the objective's categories | The null baseline. It is crucial and often missing from published comparisons |
| **T** Template | Human templates × field shortlist × canonical grid | The community's "brute force" practice |
| **L** LLM-only | The LLM writes expression strings from the objective text; only syntax repair; no typed holes, no catalog filling | The value of the typed compiler |
| **G** Typed GP | STGP mutation and crossover, with BRAIN simulations as the fitness | The value of evolutionary search under a remote budget |
| **H** Hypothesis-driven | Adopted cards → LLM sketch → catalog fill; no bandit, QD or surrogate | The value of hypotheses plus typing |
| **Y** Hybrid | H plus bandit, QD archive, surrogate and repair learning | The full system |
| Ablations | Y−surrogate, Y−bandit (uniform), Y−QD, Y−repair | The marginal value of each component |

### I2. Protocol

**Compliance precondition.** Arms R, L, G and the L3 parts of Y are "automation as a source of ideas". Run them on BRAIN **only** after written confirmation from WorldQuant. Otherwise, run them on an **offline proxy** built from public data, for example the Chen–Zimmermann open characteristics ([openassetpricing](https://www.federalreserve.gov/econres/feds/open-source-cross-sectional-asset-pricing.htm)), and run only T and H on BRAIN. State plainly that proxy results may not transfer.

**Fixed budget.** Each arm receives the same number of *successful* simulations, B. Validation errors (400), which appear not to consume quota because only successful simulations count [A], are recorded separately as a validity cost. LLM tokens, dollars and wall-clock time are reported but not equalised.

**Power.** To detect a gate-pass yield of 10% versus 15% at α = 0.05 with 80% power requires about **686 simulations per arm**. A difference of 5% versus 10% needs about 434. Both figures come from a two-proportion calculation in this report. Six arms at about 700 each is about 4,200 simulations, spread over days under a self-capped daily rate.

**Blocking against platform drift.** Use a randomised block design by day. Each day, every arm gets B/D slots, interleaved in random order, so latency or congestion cannot favour one arm. Use the same region, universe, delay, objective and IS window for all arms.

**Frozen reference pool.** Snapshot the user's ACTIVE alphas at the start and make **no submissions during the benchmark**. Otherwise self-correlation baselines shift mid-study and couple the arms. qbench notes that a shared proposal cache coupled its arms ([NeurIPS 2026](https://neurips.cc/virtual/2026/160281)), so give arms separate caches and dedup namespaces. Cross-arm duplicates are counted as such.

**Lock-box.** Set `testPeriod` (for example P1Y6M) for every simulation. Arms optimise on Train statistics only. Test statistics are revealed once, after the budget is spent, for each arm's frozen finalists.

**Pre-registration.** Before the first simulation, record the primary endpoint, the hypotheses (for example "Y yield > H yield > T yield"), the analysis code hash and the stopping rules.

### I3. Metrics

- **Validity funnel.** Count parse → type check → lint → BRAIN validation → simulation success, and report the hallucinated field/operator rate per arm.
- **Yield.** Report the share of simulations passing (a) BRAIN checks against `/check` limits and (b) the full engine gate, with Wilson CIs. Also report an **anytime curve**: cumulative full-gate passes against simulations used, with its AUC.
- **Deflated discoveries.** Count candidates with DSR ≥ 0.95, using each arm's *own* ledger N_eff and V[SR]. Report arm-level PBO on its selection.
- **Decay.** Report the ratio of test-period SR to train SR per finalist, plus the share of finalists whose test SR is above 0.
- **Diversity.** Report the pairwise daily-PnL correlation distribution of finalists, the ONC cluster count, QD-cell coverage, unique `h_skel` count, subtree entropy, and the **marginal ΔSR²** of each arm's finalist set over the frozen pool.
- **Leakage and rediscovery.** Report the share of finalists structurally matching *101 Formulaic Alphas* or the user's past ledger. Hubble names "template rediscovery" as a failure mode ([Hubble](https://arxiv.org/html/2604.09601)).
- **Cost.** Report LLM dollars and tokens per full-gate pass, and simulations per full-gate pass.
- **Compliance.** Report human adoption counts and any Guard refusals.

### I4. Analysis

- Primary comparisons use a two-proportion test or logistic regression of pass ~ arm + day block, with **Holm correction** across arm pairs.
- Continuous metrics use a stationary block bootstrap ([Politis & Romano](https://doi.org/10.1080/01621459.1994.10476870)) resampled by hypothesis family, so that within-family correlation is respected.
- Report effect sizes with CIs, never only p-values.
- Report every arm and every pre-registered metric, including null results. Full-cohort reporting is what the audit paper found missing.
- A component is switched on by default only if its ablation shows a significant yield or ΔSR² gain **without** a rise in PBO or test-period decay.

---

## J. Roadmap: ship a compliant L1 miner first, earn every extra component

| Phase | Scope | Depends on | Complexity | Resources (rough) | Key risks | Acceptance criteria | Tests |
|---|---|---|---|---|---|---|---|
| **0. Compliance and platform verification** | Read `/profile/agreements`; email support about the automation clause, API intensity and L2/L3; run `verify-platform`; confirm whether PnL is cumulative or daily, how testPeriod appears in API output, the dataset endpoint path, and `/check` fields | — | S | 1 person-week | Ambiguous answer | Written reply filed, or L1 locked as default; facts table with [A]/[B] re-labelled to "verified-live" | Recorded fixtures for each endpoint |
| **1. Platform core** | BrainPort adapter, auth, Persona hand-off, rate governor, durable broker on SQLite job table, append-only ledger, Parquet PnL | 0 | M | 2–3 pw | Ambiguous POSTs; account lockout | Kill -9 during polling → zero re-POSTs; 429 storm → AIMD converges; Persona pause and resume works end to end | Contract, chaos and FakeBrain tests |
| **2. IR compiler** | Grammar, parser, printer, type system with catalog-driven signatures, canonicalizer, hash family, complexity, lints | 1 (catalog) | M | 2–3 pw | Signature drift; level downgrade | Zero type-class simulation errors across 500 compiled candidates; `canon(canon(e)) = canon(e)` | Hypothesis property tests; round-trip; golden files |
| **3. Objective compiler and Guard** | Pydantic spec, LLM extraction with strict schema, validator, precedence resolution, clarification policy, autonomy policy | 1, 2 | M | 1–2 pw | Over-asking or under-asking | 50 hand-written objectives: 100% feasibility errors caught; explicit values never overridden by inferred ones; forbidden requests refused | Table-driven tests; red-team prompts ("auto-submit", "add noise") |
| **4. L1 research loop (MVP)** | Hypothesis cards, template fill, canonical grid, planner, simple round-robin allocation, inbox, dossier, interactive submit | 1–3 | M | 2 pw | Quota burn | End to end: NL objective → gated candidates → human submit, with full ledger | E2E on FakeBrain, then 50 live simulations |
| **5. Statistical gate** | Returns derivation, PSR/DSR, ρ̄ and ONC effective N, CSCV-PBO, Holm/BY, bootstrap, Ledoit–Wolf, plateau and subperiod checks, marginal ΔSR², holdout gatekeeper, alpha-investing | 4 | L | 2–3 pw | Formula errors | **Null calibration**: on simulated pure-noise families, the gate's false-pass rate is ≤ the nominal level; DSR reproduces the computed tables in E6 | Monte Carlo test suite; cross-check against statsmodels and arch |
| **6. Diagnosis and repair** | Taxonomy rules, whitelisted repairs, lineage caps, LLM explainer constrained to codes | 4, 5 | M | 2 pw | Repair loops burn trials | Every failure mapped to a code or `UNCLASSIFIED`; repair depth cap enforced; no noise-injection repair passes lint | Replay of recorded failures |
| **7. Allocation and memory** | Hierarchical discounted Beta bandit, top-two TS, saturation term, repair posteriors, lessons with citations and decay | 5, 6 | M | 2 pw | Meta-overfitting | On replay, allocator ≥ uniform on deflated yield; posteriors never read OS data | Replay A/B; property tests on shrinkage |
| **8. L2 LLM assist** | Card drafter (Batch API), sketch writer, prompt caching of catalog context, token budgets | 3, 4 | M | 1–2 pw | Rules ambiguity; hallucinated fields | Drafts never simulated without adoption; hallucinated-field rate measured; LLM cost per pass tracked | Guard tests; schema tests |
| **9. Surrogate and QD archive** | LightGBM surrogate with propensity logging and ε admission; pyribs archive | 7 | M | 2–3 pw | Surrogate bias | Ablation (section I) shows a gain without a PBO rise; otherwise the component stays off | Calibration (Brier, AUC) monitors |
| **10. Benchmark study** | Section I protocol | 4–9 | M (calendar-bound) | 3–6 calendar weeks | Quota; platform drift | Pre-registered report with all arms | Analysis code hashed |
| **11. Tier-2 hardening** | Postgres, DBOS, OpenTelemetry tracing, Streamlit dashboard, read-only MCP, notifications | 4 | M | 2–3 pw | Migration bugs | Recovery tests pass on DBOS; restore from backup | Chaos tests repeated |
| **12. Tier-3 multi-user (optional)** | Per-user accounts, isolation of alpha data, shared non-alpha assets | 11 | L | 4+ pw | Rule breach via sharing | Isolation audit passes; one account per person enforced | Access-control tests |

The critical path is 0 → 1 → 2 → 4 → 5. A usable, compliant L1 engine with a real statistical gate takes roughly **10–14 person-weeks**. That is a planning estimate, not a measured figure. Phases 7–9 are optional until the benchmark justifies them.

---

## K. Bibliography by category, with applicability and evidence maturity

Maturity codes: **PR** peer-reviewed, **PP** preprint, **OD** official documentation (mirrored ≤ June 2026), **VB** vendor or engineering blog, **RR** repository or README, **SS** secondary summary, **BK** cited from background knowledge and not re-fetched. Much of the arXiv and SSRN material was read only as search extracts, because those hosts were blocked.

### K1. WorldQuant BRAIN platform documentation (all OD via the [brain-mcp-docs mirror](https://github.com/Lovevaishnav0020/brain-mcp-docs))

| Source | Contribution | Applicability | Limitations |
|---|---|---|---|
| [Consultant Dos and Don'ts](https://platform.worldquantbrain.com/learn/documentation/consultant-information/consultant-dos-and-donts) | Automation clause; parameter grid (5, 20, 60, 120, 252); overfitting list; no noise, no scraping, no sharing | Defines autonomy levels and lints | Mirror as of June 2026; the Terms themselves were not read |
| [BRAIN API](https://platform.worldquantbrain.com/learn/documentation/brain-api/brain-api) | Authentication, Persona, simulations, multi-simulation, recordsets, diversity | The adapter contract | Consultant-oriented; some endpoints not listed |
| [Understanding simulation limits](https://platform.worldquantbrain.com/learn/documentation/brain-api/understanding-simulation-limits) | `X-Ratelimit-*`; duplicates count | Quota pacing | No concurrency numbers |
| [Avoid duplicate simulations](https://platform.worldquantbrain.com/learn/documentation/brain-api/how-can-you-avoid-duplicate-simulations) | Simulation hash cache; LLM-simulation context | `h_sim` cache | — |
| [Consultant Submission Tests](https://platform.worldquantbrain.com/learn/documentation/consultant-information/consultant-submission-tests) / [Clear these tests](https://platform.worldquantbrain.com/learn/documentation/interpret-results/alpha-submission) | Thresholds, IS-Ladder, sub-universe, correlation rules | Gate constraints | Region and tier variation; runtime `/check` prevails |
| [Parameters in Simulation results](https://platform.worldquantbrain.com/learn/documentation/interpret-results/parameters-simulation-results) | Sharpe, Fitness, Returns definitions; IS/OS windows | Statistics units | — |
| [Simulation Settings](https://platform.worldquantbrain.com/learn/documentation/create-alphas/simulation-settings) / [Consultant Features](https://platform.worldquantbrain.com/learn/documentation/consultant-information/consultant-features) | Settings, legal ranges, testPeriod, Max Trade | `SimSettings` model; lock-box | Some enums not enumerated |
| [Brain Genius](https://platform.worldquantbrain.com/learn/documentation/consultant-information/brain-genius) | Levels, access percentages, tie-breaks, Persona intervals | Profile Service | Quarterly thresholds not public |
| [Understanding Data](https://platform.worldquantbrain.com/learn/documentation/understanding-data/data), [Vector fields](https://platform.worldquantbrain.com/learn/documentation/understanding-data/vector-datafields), [Neutralization](https://platform.worldquantbrain.com/learn/documentation/advanced-topics/neut-cons) | Field types, profiling recipes, neutralization by category | IR types; priors | Operator semantics page not mirrored |
| [Power Pool](https://platform.worldquantbrain.com/learn/documentation/consultant-information/getting-started-power-pool-alphas), [Themes](https://platform.worldquantbrain.com/learn/documentation/themes/overview-themes), [Osmosis](https://platform.worldquantbrain.com/learn/documentation/consultant-information/osmosis-allocation-guide-consultants), [Multi-simulation](https://platform.worldquantbrain.com/learn/documentation/consultant-information/multi-alpha-simulation) | Program rules and quotas | Objectives; Profile Service | Internal inconsistencies flagged [D] |
| [FE → Python translation](https://platform.worldquantbrain.com/learn/documentation/consultant-information/how-translate-fast-expression-alpha-python-alpha) | Official LLM/MCP workflow | Shows LLM use is contemplated | Not an automation policy |
| [IQC guidelines](https://www.worldquant.com/vi/iqc) | Duplicate accounts disqualify | Tier-3 constraint | Search snippet only |

### K2. Community tooling (RR unless noted; all claims self-reported)

| Source | Contribution | Applicability | Limitations |
|---|---|---|---|
| [rocky-d/wqb](https://github.com/rocky-d/wqb) | De facto client (MIT); endpoint constants; paging limits | Adapter reference | Submit path immature |
| [tukorama MCP](https://github.com/tukorama/mcp-server-worldquantbrain) | No POST retries; Persona URL hand-off; submit off by default | Broker and safety patterns | Personal project |
| [duy0699cat MCP](https://github.com/duy0699cat/worldquant-brain-mcp) | 429 handling; AST literal-matching novelty | Back-off; `h_skel` | No tests |
| [lavender1203 MCP](https://github.com/lavender1203/world-quant-brain-mcp) | Per-endpoint limits; account-level 429; correlation endpoint one-in-flight | Rate governor | No license found |
| [wqb_cli](https://github.com/untuitivist/wqb_cli) | 240-parent replay incident; durable batch | Reconciliation rule | GPL-3.0 + Commons Clause |
| [wq-alpha-pipeline](https://github.com/angel4angelov-glitch/wq-alpha-pipeline) / [brain-alpha-miner](https://github.com/4eyesanalyst/brain-alpha-miner) / [bamidele Quant](https://github.com/bamidele-yetunde/Quant) | Grid mining; cumulative-PnL pitfall; yield decay | Baseline arm T; returns derivation | Self-reported yields |
| [wq-alpha-agent](https://github.com/aircrushin/wq-alpha-agent) / [QuantML skill](https://github.com/QuantML-Research/wq-alpha-research) | Pass rates by family; failure frequencies | Priors; taxonomy | CC BY-NC (QuantML); self-reported |
| [jslijb](https://github.com/jslijb/worldQuantAlpha) | Correlation-wall statistic | Saturation term | Publishes alphas (do not reuse) |
| [worldquant-miner](https://github.com/zhutoutoutousan/worldquant-miner), [AIAC](https://github.com/lavender1203/worldquant-alpha-aiac), [QuantGPT](https://github.com/Miasyster/QuantGPT) | Broad LLM "factories" | Anti-patterns and features | Shallow; security issue in QuantGPT |
| [AgonAlpha](https://arxiv.org/abs/2608.11250) (PP) | BRAIN as external evaluator; 60 submissions | Only paper-level BRAIN evaluation | Self-reported; multiple co-author accounts |
| [Auditing LLM alpha mining](https://arxiv.org/pdf/2610.29500) (PP) | Untrained references also look positive | Benchmark design | Search snippet only |

### K3. Agentic AI and automated discovery

| Source | Contribution | Applicability | Limitations | Maturity |
|---|---|---|---|---|
| [FunSearch](https://www.nature.com/articles/s41586-023-06924-6) | LLM proposer plus hard evaluator plus program database plus islands | Core loop pattern | Exact evaluator; a backtest is noisy | PR |
| [AlphaEvolve](https://arxiv.org/abs/2506.13131) | Flash/Pro ensemble; evaluation cascade | Model tiering; cascade | Sparse details | PP/BK |
| [ShinkaEvolve](https://arxiv.org/abs/2509.19349) | Sample efficiency; novelty rejection; LLM bandit | Budget-limited search | Non-finance | PP/BK |
| [RD-Agent(Q)](https://www.arxiv.org/abs/2505.15155) | Research/Development loop; bandit scheduler | Hypothesis stage; allocator | Author-reported; Qlib | PR (NeurIPS D&B) |
| [qbench](https://neurips.cc/virtual/2026/160281) | Hidden ground truth; abstention; TS ≈ fixed | Expect modest scheduler gains | Exploratory comparison | PR |
| [Anthropic multi-agent](https://www.anthropic.com/engineering/multi-agent-research-system) / [Building effective agents](https://www.anthropic.com/engineering/building-effective-agents) | 80% of variance from tokens; workflows over agents | Architecture choice | Vendor | VB |
| [MAST](https://arxiv.org/abs/2503.13657v3), [Tran & Kiela](https://arxiv.org/abs/2604.02460), [Equal-cost MAS](https://arxiv.org/pdf/2609.04217) | Multi-agent failure modes; no matched-compute advantage | Against swarms | General tasks | PR/PP |
| [AI Scientist](https://arxiv.org/abs/2408.06292), [Beel et al.](https://arxiv.org/abs/2502.14297), [Agent Laboratory](https://arxiv.org/abs/2501.04227), [Kosmos](https://arxiv.org/abs/2511.02824) | Hallucination, judge inflation, 57.9% interpretation accuracy | LLMs never judge; lessons decay | Non-finance | PP/PR |
| [Huang et al.](https://arxiv.org/abs/2310.01798), [Reflexion](https://arxiv.org/abs/2303.11366), [DSPy](https://arxiv.org/abs/2310.03714) | External feedback needed; prompt compilation | Diagnosis; offline prompt optimisation | — | PR/BK |
| [JSONSchemaBench](https://arxiv.org/abs/2501.10868v2), [Let Me Speak Freely](https://aclanthology.org/2024.emnlp-industry.91), [dottxt rebuttal](https://blog.dottxt.co/say-what-you-mean.html) | Constrained decoding trade-offs | Reason first, then constrain | Contested | PR/VB |
| [Levels of Autonomy](https://arxiv.org/abs/2506.12469) | Operator → observer roles | Autonomy levels | Conceptual | PP |
| [Darwin Gödel Machine](https://arxiv.org/abs/2505.22954), [METR](https://metr.org/blog/2025-06-05-recent-reward-hacking), [RewardHackingAgents](https://arxiv.org/abs/2603.11337), [BaitBench](https://aclanthology.org/2026.findings-emnlp.2477.pdf) | Objective hacking; evaluator tampering | Read-only evaluation plane | Non-finance | PP/VB/PR |
| [Voyager](https://arxiv.org/abs/2305.16291), [memory survey](https://www.arxiv.org/pdf/2602.19320) | Verified skill libraries; simple memory baselines | Memory layers | — | PP/BK |

### K4. Formulaic alpha mining

| Source | Contribution | Applicability | Limitations | Maturity |
|---|---|---|---|---|
| [STGP, Montana 1995](https://gpbib.cs.ucl.ac.uk/gp-html/montana_stgpEC.html) | Typed GP | IR type system | — | PR |
| [AutoAlpha](https://arxiv.org/abs/2002.08245v1) | Hierarchical GP plus PCA-QD | QD idea | A-share | PR (IJCAI) |
| [AlphaGen](https://arxiv.org/pdf/2306.12964) | Pool-marginal reward; RPN masks | Marginal contribution | Needs cheap IC | PR (KDD) |
| [AlphaForge](https://ojs.aaai.org/index.php/AAAI/article/view/33365) | Surrogate-guided generator | Pre-screen | Qlib | PR (AAAI) |
| [AlphaQCM](https://proceedings.mlr.press/v267/zhu25ag.html), [AlphaSAGE](https://iclr.cc/virtual/2026/poster/10006456), [AlphaCFG](https://arxiv.org/html/2601.22119v1) | RL, GFlowNet, CFG α-Syn/α-Sem | Grammar validity, novelty bonus | Evaluation-hungry | PR/PP |
| [Alpha-GPT](https://aclanthology.org/2025.emnlp-demos.14) | Human-AI mining; IQC 2024 top-10 | Copilot mode | Self-reported; ~40% correct | PR (demo) |
| [AlphaAgent](https://arxiv.org/html/2502.16789v2) | Originality, alignment and complexity regularisers; decay resistance | Hypothesis plus AST originality | Single study | PR (KDD) |
| [Alpha Jungle](https://ojs.aaai.org/index.php/AAAI/article/view/37069) | LLM+MCTS; frequent-subtree avoidance | Subtree penalty | Mostly A-share | PR (AAAI) |
| [Chain-of-Alpha](https://arxiv.org/abs/2508.06312v2), [FactorMiner](https://arxiv.org/html/2602.14670v1), [Hubble](https://arxiv.org/html/2604.09601), [ACL-F 2026 multi-layer eval](https://aclanthology.org/2026.findings-acl.138.pdf) | Negative pools; failure constraints; DSL safety; look-ahead layers | Negative memory; lints | Preprint-level | PP/PR |
| [GoAnt](https://arxiv.org/pdf/2609.08719), [QuantEvolve](https://arxiv.org/html/2510.18569v1), [QuantEvolver](https://arxiv.org/pdf/2605.15412), [CosmosAlpha](https://arxiv.org/html/2611.04555) | Fixed-budget QD; diversity-complementarity reward; Pareto | QD archive | Titles and abstracts only | PP |
| [AlphaBench](https://iclr.cc/virtual/2026/poster/10008434), [AlphaEval](https://arxiv.org/html/2508.13174v1), [EC survey](https://arxiv.org/pdf/2608.01789) | LLMs translate well but evaluate poorly; backtest-free scoring; surrogate bias | No LLM judge; surrogate design | Tables not retrieved | PR/PP |

### K5. Statistical validity

| Source | Contribution | Applicability | Limitations | Maturity |
|---|---|---|---|---|
| [PSR/MinTRL](https://papers.ssrn.com/sol3/papers.cfm?abstract_id=1821643), [DSR](https://papers.ssrn.com/sol3/papers.cfm?abstract_id=2460551), [False Strategy Theorem](https://papers.ssrn.com/sol3/papers.cfm?abstract_id=3221798) | Selection-adjusted Sharpe | Primary gate | Needs honest N, V | PR (BK formulas, numerically checked) |
| [PBO/CSCV](https://papers.ssrn.com/sol3/papers.cfm?abstract_id=2326253), [MinBTL](https://papers.ssrn.com/sol3/papers.cfm?abstract_id=2308659) | Selection-process overfitting; trial budgets | Family gate; window budget | No purging in CSCV | PR |
| [ONC (López de Prado & Lewis)](https://ideas.repec.org/a/taf/quantf/v19y2019i9p1555-1565.html) | Effective number of trials | N_eff | No permissive reference implementation | PR |
| [Harvey–Liu–Zhu](https://nber.org/papers/w20592), [Harvey & Liu haircut](https://people.duke.edu/~charvey/Research/Published_Papers/P120_Backtesting.PDF) | t > 3; haircut Sharpe | Floors; reporting | Hurdle debated | PR |
| [Holm](https://www.jstor.org/stable/4615733), [BH](https://doi.org/10.1111/j.2517-6161.1995.tb02031.x), [BY](https://doi.org/10.1214/aos/1013699998), [White](https://doi.org/10.1111/1468-0262.00152), [Hansen SPA](https://doi.org/10.1198/073500105000000063), [Romano–Wolf](https://doi.org/10.1111/j.1468-0262.2005.00615.x) | FWER, FDR, data-snooping tests | Ledger-wide control | Bootstrap cost | PR |
| [Lo 2002](https://doi.org/10.2469/faj.v58.n4.2453), [Ledoit–Wolf 2008](https://doi.org/10.1016/j.jempfin.2008.03.002), [Politis–Romano](https://doi.org/10.1080/01621459.1994.10476870) | Sharpe standard errors; difference tests; bootstrap | Parent vs child; CIs | — | PR |
| [Foster–Stine](https://doi.org/10.1111/j.1467-9868.2007.00643.x), [LORD](https://doi.org/10.1214/17-AOS1559), [Reusable holdout](https://doi.org/10.1126/science.aaa9375) | Online FDR; adaptive holdout | Promotion; lock-box | No maintained Python package confirmed | PR |
| [Wiecki et al.](https://papers.ssrn.com/sol3/papers.cfm?abstract_id=2745220), [Suhonen et al.](https://alphaarchitect.com/?p=36892), [McLean–Pontiff](https://doi.org/10.1111/jofi.12365) | IS → OOS degradation evidence | OS priors 0.3–0.5 | Secondary figures for two of three | PR/SS |
| [GRS 1989](https://doi.org/10.2307/1913625) | Spanning identity | Marginal ΔSR² | — | PR |
| [arch](https://github.com/bashtage/arch), [statsmodels multipletests](https://www.statsmodels.org/stable/generated/statsmodels.stats.multitest.multipletests.html), [pypbo](https://github.com/esvhd/pypbo) | Implementations | Stack | pypbo is AGPL | RR |

### K6. Finance foundations

| Source | Contribution | Applicability | Limitations | Maturity |
|---|---|---|---|---|
| [101 Formulaic Alphas](https://arxiv.org/abs/1601.00991), [Combine a Billion Alphas](https://arxiv.org/abs/1603.05937), [Performance v. Turnover](https://arxiv.org/pdf/1509.08110) | Real WorldQuant alphas; low correlation; cheap combination | Templates; rediscovery check | Crowded and public | PR/PP |
| [Finding Alphas, 2nd ed.](https://www.oreilly.com/library/view/finding-alphas-2nd/9781119571216/) | WorldQuant practitioner principles | Hypothesis culture | Principles from BK | Book |
| [Hou–Xue–Zhang](https://ideas.repec.org/a/oup/rfinst/v33y2020i5p2019-2133..html), [Jensen–Kelly–Pedersen](https://www.nber.org/papers/w28432), [Chen–Zimmermann](https://www.federalreserve.gov/econres/feds/open-source-cross-sectional-asset-pricing.htm) | Replication debate; open signal code | Family priors; offline proxy data | Methodology dependent | PR |
| [Novy-Marx](https://ideas.repec.org/a/eee/jfinec/v108y2013i1p1-28.html), [Blitz et al.](https://econpapers.repec.org/RePEc:eee:empfin:v:18:y:2011:i:3:p:506-521), [Ang et al.](https://econpapers.repec.org/RePEc:bla:jfinan:v:61:y:2006:i:1:p:259-299), [Lou–Polk–Skouras](https://researchonline.lse.ac.uk/id/eprint/87481), [Cohen–Frazzini](https://ideas.repec.org/a/bla/jfinan/v63y2008i4p1977-2011.html), [Moskowitz–Ooi–Pedersen](https://ideas.repec.org/a/eee/jfinec/v104y2012i2p228-250.html), [Amihud](https://ideas.repec.org:443/a/eee/finmar/v5y2002i1p31-56.html), [Gatev et al.](https://econpapers.repec.org/RePEc:oup:rfinst:v:19:y:2006:i:3:p:797-827) | Strategy-family evidence | Hypothesis cards | Abstract-level only | PR |
| [Grinold fundamental law](https://www.cfainstitute.org/-/media/documents/support/programs/cfa/technical-append-to-analysis-of-active-portfolio-mgmt.pdf), [Ledoit–Wolf 2004](https://ideas.repec.org/p/upf/upfgen/691.html), [Carver scalars](https://qoppac.blogspot.com/2016/01/pysystemtrader-estimated-forecast.html) | Breadth logic; shrinkage; scaling | Portfolio layer | — | PR/VB |

### K7. Infrastructure

| Source | Contribution | Maturity |
|---|---|---|
| PyPI pages for every pinned package (e.g. [dbos](https://pypi.org/project/dbos/), [optuna](https://pypi.org/project/optuna/), [ribs](https://pypi.org/project/ribs/), [lark](https://pypi.org/project/lark/), [egglog](https://pypi.org/project/egglog/), [kuzu archived](https://pypi.org/project/kuzu/)) | Versions and licenses as of 2026-12-08 | OD |
| [DBOS vs Temporal](https://docs.dbos.dev/explanations/comparing-temporal) | Durable-execution trade-offs | VB |
| [LiteLLM compromise](https://bleepingcomputer.com/news/security/popular-litellm-pypi-package-compromised-in-teampcp-supply-chain-attack), [Snyk analysis](https://snyk.io/articles/poisoned-security-scanner-backdooring-litellm) | Supply-chain risk | SS |
| [Claude structured outputs](https://platform.claude.com/docs/en/build-with-claude/structured-outputs), [Batches](https://platform.claude.com/docs/en/api/messages/batches.md), [Prompt caching](https://platform.claude.com/docs/en/build-with-claude/prompt-caching) | LLM cost and validity levers | OD |
| [AutoGen maintenance mode](https://github.com/microsoft/autogen) | Framework churn | RR |

---

## L. Failure analysis: fourteen ways this project dies, and the decision that prevents each

| # | Failure mode | Mechanism | Likelihood × impact | Preventive decision |
|---|---|---|---|---|
| 1 | **Account suspension or termination** | Autonomous ideation contradicts "DO NOT use automation as a source for generating Alpha ideas"; scraping; overloading; sharing; noise injection [A] | Medium × catastrophic | L1 default; L3 locked behind a written attestation; low-intensity caps; forbidden-action list enforced in code; per-user isolation; no forum or UI scraping |
| 2 | **Submitting noise** | Thousands of trials make BRAIN checks pass by chance (E6); decommissioning for OS underperformance [A] | High × high | DSR, PBO, Holm/BY and marginal-ΔSR² gates; test-period lock-box; never-reset trial counters; OS used only for calibration |
| 3 | **Correlation wall** | The pool saturates; new candidates fail self- or prod-correlation | High × high | Saturation term in the allocator; data-category diversification; QD cells; marginal contribution as the target |
| 4 | **Quota and slot exhaustion, or lockout** | Duplicates count [A]; parallel sweeps hit 429; blind POST replay creates bursts [B] | Medium × medium | `h_sim` cache; account-wide database semaphore; AIMD; POST-once with reconciliation; 3-strike password stop |
| 5 | **Persona stalls** | Re-authentication every 4–24 h needs a human [A] | Certain × low–medium | Pause-and-notify with a persisted inquiry; campaigns resume cleanly; set expectations that there is no 24/7 unattended operation |
| 6 | **Documentation and threshold drift** | Facts are from the June-2026 mirror; new regions and enums appear | High × medium | `verify-platform` on start; OPTIONS diff alarm; thresholds read from `/check`; [A]/[B]/[D] tags in code comments |
| 7 | **Level downgrade breaks families** | Operator and field access shrinks after quarterly review [A] | Medium × medium | Catalog snapshots per level; dependency invalidation; prefer base operators for core families |
| 8 | **LLM invalidity and hallucination** | Hallucinated fields and operators; about 40% correctness without constraints ([Alpha-GPT](https://aclanthology.org/2025.emnlp-demos.14)) | High × medium | Typed holes filled from the catalog; strict schemas; validity funnel monitored |
| 9 | **Reward hacking and evaluator drift** | An agent edits scoring or games near-threshold checks ([METR](https://metr.org/blog/2025-06-05-recent-reward-hacking)) | Medium × high | Read-only evaluation plane; LLMs never report numbers; near-threshold-cluster audit; plugins can only add rejections |
| 10 | **Meta-overfitting of the learner** | Bandits, prompts and surrogates fit simulation noise; surrogate bias | Medium × medium | Deflated rewards; shrinkage and decay; ε-admission with IPW; frozen replay A/B; human approval for policy changes |
| 11 | **Over-engineering** | Swarm frameworks, graph databases and RL before a working L1 loop | High × medium | Roadmap gates; components enabled only after a benchmark win; no agent framework in the core |
| 12 | **Security and licence contamination** | Credential leaks (QuantGPT DNS rebinding [B]); AGPL pypbo; CC BY-NC skills; no-licence repos; published alphas reused; LiteLLM compromise | Medium × high | Keyring secrets; localhost-only MCP with a token; clean-room statistics; MIT/Apache dependencies only; uv hash locks with a cooldown; never ingest others' alpha expressions |
| 13 | **Meta-leakage from OS or leaderboards** | Steering search by which submitted alphas did well OS | Medium × medium | The OS channel is write-only into calibration tables; the Guard blocks OS features from the allocator and surrogate |
| 14 | **Profile-goal Goodhart** | Optimising pyramids and tie-breaks fills levels with weak alphas, which hurts Combined Alpha Performance [A] | Medium × medium | Profile targets act only as *tie-breakers among gate-passing candidates*; the gate is never relaxed |

---

## Conclusion

The question "how autonomous can the engine be?" has a precise answer. On BRAIN, autonomy sits in the *plumbing*, not in the *ideas*. The platform's own rules, its biometric checks and its submission permanence fix that boundary. The surprising implication is that this boundary barely costs performance. The scarce resources are simulations, diversity and statistical credibility, not idea volume. The evidence says the same machinery that keeps a user compliant also produces discoveries that survive: human-adopted hypotheses that shrink the effective search, a typed compiler that wastes no quota, a ledger that makes deflation honest, and a gate that treats BRAIN's checks as a floor. An "AI quant" that generates more ideas faster mostly generates more trials. Under the False Strategy Theorem, more trials raise the bar every real alpha must clear.

Three things decide success, in order: the **trial ledger** with full daily PnL, the **typed IR**, and the **statistical gate**. Bandits, QD archives, surrogates and LLM drafting are refinements whose value on BRAIN is still unmeasured. The benchmark in section I exists to measure it honestly before they become defaults. The first concrete step is not code. It is a written question to WorldQuant about where "automation as a source of ideas" begins, followed by `OPTIONS /simulations` on your own account to replace the June-2026 mirror with live facts.
