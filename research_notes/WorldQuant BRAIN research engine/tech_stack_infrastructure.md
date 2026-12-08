# Technology Stack & Infrastructure for a Python-centric Autonomous Quant Research Engine (WorldQuant BRAIN), late 2026

Method note: All version numbers below were pulled on 2026-12-08 directly from the PyPI JSON API (`https://pypi.org/pypi/<pkg>/json`: latest version, upload date of that release, `requires_python`, and the Python trove classifiers). Each is cited to the package's PyPI page. GitHub API access was not available in this session, and `docs.dbos.dev` / `newreleases.io` could not be fetched because the session's network did not allow them. So some maintenance and feature claims come from web-search summaries, and they are flagged as such. Items marked **(background knowledge, not re-verified this session)** come from prior knowledge of the libraries' documentation. Treat them as plausible but unverified.

## 1. Language and numerics: Python vs Rust/C++/Julia; where Rust/Numba/JAX matter; NumPy, Polars vs Pandas, SciPy, statsmodels, arch, scikit-learn

### Takeaway
The workload is dominated by I/O and waiting: remote BRAIN simulations take minutes, and LLM calls take seconds. Python with asyncio is the right core language. Compiled code (Numba first, Rust/PyO3 only if profiling demands it) is justified only for local hot loops such as correlation matrices over thousands of PnL series, or bulk canonicalization and deduplication of millions of expressions. The modern scientific stack now sets a **Python 3.12 floor** (NumPy, SciPy, JAX, XGBoost, egglog and Panel all require >=3.12). **Python 3.13 is the safest target**. 3.14 works for most of the core stack, but not for CrewAI, and LangGraph only declares classifiers up to 3.13.

### Cited Findings
- NumPy 2.5.5 (released 2026-11-15) requires Python >=3.12 and declares classifiers for 3.12–3.15 — [PyPI numpy](https://pypi.org/project/numpy/)
- SciPy 1.18.1 (2026-08-21) requires >=3.12 — [PyPI scipy](https://pypi.org/project/scipy/)
- Pandas 3.1.2 (2026-11-30) requires >=3.11; BSD-3-Clause — [PyPI pandas](https://pypi.org/project/pandas/)
- Polars 2.2.0 (2026-11-24) requires >=3.11, classifiers 3.11–3.14 — [PyPI polars](https://pypi.org/project/polars/)
- PyArrow 26.0.1 (2026-11-03) requires >=3.11 — [PyPI pyarrow](https://pypi.org/project/pyarrow/)
- statsmodels 0.15.0 (2026-08-27), BSD-3 — [PyPI statsmodels](https://pypi.org/project/statsmodels/)
- arch 9.0.0 (2026-11-11), NCSA license (GARCH/volatility, bootstrap, unit-root tests) — [PyPI arch](https://pypi.org/project/arch/)
- scikit-learn 1.9.1 (2026-09-10) requires >=3.11 — [PyPI scikit-learn](https://pypi.org/project/scikit-learn/)
- Numba 0.68.1 (2026-10-27) requires >=3.10 — [PyPI numba](https://pypi.org/project/numba/)
- JAX 0.12.1 (2026-11-18) requires >=3.12, Apache-2.0 — [PyPI jax](https://pypi.org/project/jax/)
- maturin 1.16.0 (2026-10-29), the build tool for PyO3 Rust extensions, MIT OR Apache-2.0 — [PyPI maturin](https://pypi.org/project/maturin/)
- DuckDB 2.0.1 (2026-11-20) has classifiers 3.11–3.15 — [PyPI duckdb](https://pypi.org/project/duckdb/)

### Inferences
- With a 5–20 minute remote simulation and a concurrency cap of a handful of in-flight simulations per account, the engine's throughput is bounded by the platform, not by local CPU. Rewriting the core in Rust, C++ or Julia buys nothing and adds friction around LLM SDKs and optimizer libraries, all of which are Python-first.
- **Polars vs Pandas:** use Polars, or DuckDB SQL, for new analytics code: bulk PnL frames, group-bys across thousands of alphas, Parquet scans. Keep Pandas only at the interfaces to statsmodels, arch and some sklearn utilities, which expect pandas or NumPy. Pandas 3.x is a major version. Copy-on-write by default and Arrow-backed strings are background knowledge, not re-verified this session, so pin it and test.
- **Where compiled code matters:**
  - Pairwise correlation of N alpha PnL series over T days is a BLAS matrix multiply in NumPy (`np.corrcoef` or a standardized `X.T @ X`). It is already C-speed, so neither Numba nor Rust is needed until N is in the tens of thousands.
  - Rolling or online statistics with custom logic (drawdown, turnover, streaming Sharpe updates) are a good fit for `@numba.njit`.
  - JAX is overkill unless you need autodiff or GPU. It does not fit this workload.
  - Rust via PyO3/maturin is worth it only for a very hot pure-symbolic path, such as canonicalizing or hashing millions of expression ASTs per hour. Start in Python with memoization and reconsider only if profiling shows it.
- Julia: PySR already embeds a Julia backend (see section 2), so Julia comes in indirectly if PySR is adopted. That adds a heavy runtime and JIT warm-up. Avoid it in the MVP.

### Gaps
- No independent 2026 Polars 2.x vs Pandas 3.x benchmark was fetched. Performance claims should be measured on the project's own data.
- The Polars 2.0 breaking changes were not reviewed in this session.

## 2. Optimization / ML libraries (Optuna, BoTorch/Ax, pymoo, Nevergrad, DEAP, PySR, gplearn, LightGBM/XGBoost, pyribs), with licenses

### Takeaway
**Optuna 5.x** (5.1.0, Nov 2026) is the default choice for parameter search over BRAIN settings (decay, truncation, neutralization, window lengths). Its ask/tell interface fits an external, asynchronous evaluator exactly. For the expression *structure* search, a custom typed genetic-programming or LLM-mutation loop plus **pyribs** (MAP-Elites / quality-diversity, MIT, actively released) beats gplearn and DEAP. LightGBM and XGBoost are fine surrogate or pre-screen models. BoTorch/Ax is a capable but heavier alternative for expensive multi-objective Bayesian optimization. Nevergrad and Aim-era tools look under-maintained.

### Cited Findings
- Optuna 5.1.0 released 2026-11-16, requires >=3.10, classifiers 3.10–3.15 — [PyPI optuna](https://pypi.org/project/optuna/)
- Optuna v5.0 was reported as published 2026-09-07 (4.9.0 on 2026-06-01). It is described as "the first major update to its default sampler configuration since v1.5" — [issoh.co.jp summary](https://www.issoh.co.jp/tech/details/18671/); [newreleases.io mirror of v5.0.0 note](https://newreleases.io/project/pypi/optuna/release/5.0.0) (excerpt only; full notes not fetched)
- A secondary blog says Optuna 5.0:
  - enables previously opt-in TPE settings by default
  - moves GPSampler to a stable API, with Monte Carlo q-batch acquisition for parallel optimization
  - uses PED-ANOVA as the default importance evaluator
  - removes deprecated interfaces
  - The same blog mentions a separate Rust engine, "Rustuna 0.1". These details are unconfirmed — [aicybr blog](https://aicybr.com/blog/optuna-5-rustuna-0-1-release-guide)
- BoTorch 0.18.1 (2026-06-08) and Ax (`ax-platform`) 1.3.1 (2026-06-09), both MIT, require >=3.11 — [PyPI botorch](https://pypi.org/project/botorch/); [PyPI ax-platform](https://pypi.org/project/ax-platform/)
- pymoo 0.6.2 (2026-06-28), Apache-2.0 — [PyPI pymoo](https://pypi.org/project/pymoo/)
- Nevergrad 1.0.12, last release 2025-04-23 (about 19 months before this check), MIT — [PyPI nevergrad](https://pypi.org/project/nevergrad/)
- DEAP 1.4.4 (2026-04-17), **LGPL** — [PyPI deap](https://pypi.org/project/deap/)
- PySR 2.7.3 (2026-11-23), Apache-2.0 — [PyPI pysr](https://pypi.org/project/pysr/)
- gplearn 0.4.3 (2026-01-07), BSD-3, requires >=3.11. It saw a release in 2026 after a long gap, but its cadence is very low — [PyPI gplearn](https://pypi.org/project/gplearn/)
- LightGBM 4.7.0 (2026-07-18); XGBoost 3.4.1 (2026-08-15, Apache-2.0, **requires >=3.12**) — [PyPI lightgbm](https://pypi.org/project/lightgbm/); [PyPI xgboost](https://pypi.org/project/xgboost/)
- pyribs (`ribs`) 0.12.2 (2026-11-23), MIT, classifiers 3.10–3.14 — [PyPI ribs](https://pypi.org/project/ribs/)

### Inferences
- **Ask/tell with external evaluation (background knowledge, not re-verified this session):**
  - The loop is `study.ask()` → submit to BRAIN → later `study.tell(trial, values)`. Trials stay RUNNING across process restarts when the study uses RDB storage (SQLite or Postgres via SQLAlchemy). Optuna's `JournalStorage` with a file backend is another option.
  - Multi-objective search works with `directions=[...]`, for example maximizing Sharpe and fitness while minimizing turnover and self-correlation. Supported samplers include `NSGAIISampler`, `NSGAIIISampler` and multivariate `TPESampler`, which supports multi-objective.
  - Constraints, such as BRAIN submission checks, can be passed through `constraints_func`.
  - This maps cleanly onto a job queue: one Optuna trial maps to one BRAIN simulation row.
- **Typed expression search:** gplearn's untyped trees and sklearn-estimator framing do not fit BRAIN's typed operator grammar (vector vs matrix fields, group operators). DEAP supports strongly typed GP (`PrimitiveSetTyped`), which is background knowledge, but its LGPL license and dated API are drawbacks. A small in-house typed generator gives the most control. It would be built on the project's own AST, using grammar-guided mutation and crossover plus LLM proposals.
- **pyribs** fits "find many decorrelated alphas". Its archive descriptors could be turnover, dataset family or correlation cluster, and it supports an ask/tell emitter API, which is background knowledge. Pyribs' release on 2026-11-23 shows active maintenance.
- **PySR** pulls in a Julia runtime. It can be useful for offline symbolic regression on locally available data, but BRAIN data is not downloadable in bulk, so PySR has limited direct use. Treat it as optional.
- **Surrogates:** LightGBM or XGBoost over AST features (operator counts, depth, fields used, windows) can predict pass/fail or Sharpe before spending a scarce simulation slot. Both are mature. XGBoost's >=3.12 floor is consistent with the recommended Python 3.13.
- **Licensing:**
  - LGPL (DEAP, and psycopg in section 5) is fine for internal research tools. It matters only if the engine is redistributed in combined or static form.
  - Arize Phoenix is Elastic-2.0 (section 7), which is not OSI-approved.

### Gaps
- The full Optuna 5.0 and 5.1 changelogs, including the exact removed APIs and default changes, could not be fetched. Verify them at github.com/optuna/optuna/releases before pinning.
- Maintenance status was not confirmed on GitHub (issue and commit activity) for gplearn, Nevergrad or DEAP, because GitHub API access was unavailable.

## 3. LLM / agent orchestration (Claude API, OpenAI API, LiteLLM, Ollama/vLLM, LangGraph, PydanticAI, AutoGen/AG2/MS Agent Framework, CrewAI, DSPy, Claude Agent SDK, OpenAI Agents SDK, MCP)

### Takeaway
For a research engine where the LLM is one component (proposing hypotheses and expressions, critiquing results), the best fit is a **thin custom orchestrator**. It calls the provider SDK directly (anthropic and/or openai) with strict structured outputs and validates them with Pydantic models. **PydanticAI** is optional if a typed agent abstraction and built-in durable-execution integrations (Temporal/DBOS) are wanted. Heavy multi-agent frameworks add lock-in and debugging cost without clear value here. AutoGen is in maintenance mode.

Use LiteLLM with caution: it had two PyPI supply-chain compromises in 2026. If you use it, pin exact versions with hashes. Expose the engine's tools via **MCP** so that Claude Code or Claude Desktop can drive or inspect it.

### Cited Findings
- **Claude API:**
  - Anthropic documents two related features: JSON outputs that constrain the response format, and strict tool use (`strict: true`) that guarantees schema-valid tool names and inputs. They can be combined — [Claude docs: structured outputs](https://platform.claude.com/docs/en/build-with-claude/structured-outputs); [strict tool use](https://platform.claude.com/docs/id/agents-and-tools/tool-use/strict-tool-use.md); [Anthropic blog](https://claude.com/blog/structured-outputs-on-the-claude-developer-platform)
  - Status conflict: older docs described this as a public beta with a beta header; newer docs list it as GA. Check the current model support — [Claude docs](https://docs.claude.com/en/docs/build-with-claude/structured-outputs) vs [platform docs](https://platform.claude.com/docs/en/build-with-claude/structured-outputs)
  - Message Batches API: 50% cheaper than standard calls, and batches can take up to 24 hours. Prompt-cache TTL is 5 minutes by default, with a 1-hour option per breakpoint — [Claude batches docs](https://platform.claude.com/docs/en/api/messages/batches.md)
- SDK versions: `anthropic` 2.18.0 (2026-12-07), `openai` 3.66.0 (2026-12-07), `claude-agent-sdk` 0.2.190 (2026-12-04, still 0.x), `openai-agents` 0.26.2 (2026-12-01, still 0.x) — [PyPI anthropic](https://pypi.org/project/anthropic/); [PyPI openai](https://pypi.org/project/openai/); [PyPI claude-agent-sdk](https://pypi.org/project/claude-agent-sdk/); [PyPI openai-agents](https://pypi.org/project/openai-agents/)
- Framework versions:
  - LangGraph 1.2.25 (2026-12-01; classifiers only up to 3.13) — [PyPI langgraph](https://pypi.org/project/langgraph/)
  - PydanticAI 2.79.0 (2026-12-04; classifiers 3.11–3.15) — [PyPI pydantic-ai](https://pypi.org/project/pydantic-ai/)
  - DSPy 3.5.0 (2026-11-10) — [PyPI dspy](https://pypi.org/project/dspy/)
  - CrewAI 1.15.50 (2026-12-04; requires <3.14) — [PyPI crewai](https://pypi.org/project/crewai/)
  - AG2 1.4.1 (2026-12-06) — [PyPI ag2](https://pypi.org/project/ag2/)
  - Microsoft `agent-framework` 1.27.0 (2026-12-08) — [PyPI agent-framework](https://pypi.org/project/agent-framework/)
  - `autogen-agentchat` 0.7.5, last released 2025-09-30 — [PyPI autogen-agentchat](https://pypi.org/project/autogen-agentchat/)
- **AutoGen** is in maintenance mode, with only bug fixes and security patches. New users are directed to Microsoft Agent Framework. Agent Framework 1.0 GA was reported in early April 2026; sources disagree on the exact day — [microsoft/autogen repo](https://github.com/microsoft/autogen); [VentureBeat](https://venturebeat.com/orchestration/microsoft-retires-autogen-and-debuts-agent-framework-to-unify-and-govern); [Atlan](https://atlan.com/know/ai-agent/what-is-autogen/)
- **PydanticAI** natively supports durable execution:
  - With Temporal: `TemporalAgent` plus a Pydantic serialization plugin — [pydantic.dev Temporal integration](https://pydantic.dev/docs/ai/integrations/durable_execution/temporal/); [Temporal blog](https://temporal.io/blog/build-durable-ai-agents-pydantic-ai-and-temporal)
  - With DBOS: the `DBOSDurability` capability. The older `DBOSAgent` wrapper is slated for removal in v3 — [pydantic.dev DBOS](https://pydantic.dev/docs/ai/capabilities/durable_execution/dbos/index.md)
- The Temporal integration for the OpenAI Agents SDK runs the agent loop in a Workflow and model calls as Activities. It became GA on 2026-03-23 and needs `temporalio` >=1.33.0 — [Temporal docs](https://docs.temporal.io/develop/python/integrations/openai-agents); [Temporal blog](https://temporal.io/blog/announcing-openai-agents-sdk-integration)
- **LiteLLM:**
  - Latest version is 1.113.0 (2026-12-08) — [PyPI litellm](https://pypi.org/project/litellm/)
  - Compromise 1: on 2026-03-24, versions **1.82.7 and 1.82.8** were published with a credential stealer via a compromised maintainer account and CI pipeline. The access traced back to a poisoned Trivy GitHub Action — [BleepingComputer](https://bleepingcomputer.com/news/security/popular-litellm-pypi-package-compromised-in-teampcp-supply-chain-attack); [Snyk](https://snyk.io/articles/poisoned-security-scanner-backdooring-litellm); [Help Net Security](https://www.helpnetsecurity.com/2026/03/25/teampcp-supply-chain-attacks/)
  - Compromise 2: a later malicious **1.107.0** release, including Docker images, was reported around October 2026. Only one or two sources were found for that date — [BleepingComputer](https://bleepingcomputer.com/news/security/litellm-release-pipeline-hacked-to-distribute-info-stealer-malware); [Mend](https://www.mend.io/?p=26750)
- Local models: `ollama` Python client 0.6.5 (2026-12-03); vLLM 0.35.0 (2026-12-08; requires <3.15) — [PyPI ollama](https://pypi.org/project/ollama/); [PyPI vllm](https://pypi.org/project/vllm/)
- MCP: the official `mcp` Python SDK is 2.3.0 (2026-10-02) and `fastmcp` is 4.2.7 (2026-12-04) — [PyPI mcp](https://pypi.org/project/mcp/); [PyPI fastmcp](https://pypi.org/project/fastmcp/)

### Inferences
- **Thin custom orchestrator, preferred:**
  - The engine's control flow is a deterministic research loop: propose, validate the grammar, dedupe, simulate, score, reflect. It is not open-ended agent chat.
  - Coding that loop explicitly in Python, with LLM calls as typed functions (`Pydantic model in` → `strict JSON-schema out`), gives the best debuggability, testability and replay. Every prompt, response and token cost is logged to the experiment store.
  - Frameworks that hide the loop, such as CrewAI or AG2 group chats, make replaying a failed generation harder.
- **PydanticAI** is the lightest framework that adds real value: typed outputs, model-agnostic providers (which reduces the need for LiteLLM) and first-class Temporal/DBOS durability. LangGraph is mature (1.x) and fine if graph-state checkpointing is wanted, but it overlaps with whatever durable-execution layer is chosen.
- **DSPy** can be used offline to optimize the expression-proposal prompts against a labelled set of past simulations. It does not belong in the runtime loop.
- **Claude Agent SDK and OpenAI Agents SDK** are still 0.x and churn fast. They suit "Claude Code-style" autonomous coding or research sessions, not a long-running scheduler.
- **Cost levers:** Batches (50% off, latency up to 24h) fit non-urgent bulk generation, such as nightly brainstorming of 1,000 candidates. Prompt caching fits the large static system prompt that holds the operator and datafield catalog plus grammar rules, and it matters a lot because that catalog is long and reused on every call.
- **LiteLLM risk:** Given two compromises in 2026, prefer PydanticAI's built-in providers or direct SDKs. If LiteLLM is used, pin exact versions with `uv.lock` hashes and isolate credentials.
- **Local models (Ollama/vLLM):** useful for cheap mutation or paraphrase steps or for privacy. Expression quality from small local models is unproven for this domain. vLLM requires a GPU server, which is unnecessary infrastructure for tiers 1–2.
- **MCP:** expose read and query tools (search alphas, get PnL stats, submit a candidate to the queue) via FastMCP or the official SDK. Claude Desktop or Claude Code then becomes an interactive front-end at almost no cost. Keep write actions, such as submitting to BRAIN, behind explicit confirmation.

### Gaps
- Claude structured-output GA status per model and current model IDs and prices were not verified in this session. Check platform.claude.com at implementation time.
- PydanticAI's version 2.79 suggests a v2 major line exists. Its v1→v2 breaking changes were not reviewed.
- No independent benchmark of framework overhead or debuggability was found. The comparison above is reasoned, not measured.

## 4. Durable execution / workflow (asyncio + SQLite job table, Temporal, Prefect 3, Dagster, Celery+Redis, Ray, DBOS, Hatchet, Inngest)

### Takeaway
The core need is a durable queue of long-running remote jobs with these properties:
- an account-wide concurrency cap
- Retry-After-aware polling
- crash recovery that resumes polling already-submitted simulations instead of resubmitting them
- idempotency

**Tier 1:** a plain asyncio worker over a SQLite (WAL) job table with explicit state (`queued → submitted(sim_id, progress_url) → done/failed`) is enough and has the least operational burden.

**Tier 2:** **DBOS** is the best fit. It is a library rather than a server, gives durable workflows and steps on Postgres (or SQLite for dev), and has queues with concurrency and rate limits. **Temporal** is the most robust and battle-tested option, but it requires running a server cluster or paying for Temporal Cloud.

Prefect, Dagster, Celery and Ray solve different problems (scheduled pipelines, data assets, generic task fan-out, compute clusters) and are unnecessary here.

### Cited Findings
- DBOS (`dbos` 3.7.0, 2026-11-24, MIT, classifiers 3.10–3.14) — [PyPI dbos](https://pypi.org/project/dbos/)
- DBOS is a Postgres-backed library, whereas Temporal is an external orchestration service. DBOS's own docs say Temporal is better if you do not want Postgres in your stack or need a language DBOS doesn't support — [DBOS docs: comparing Temporal](https://docs.dbos.dev/explanations/comparing-temporal); [DBOS compare page](https://dbos.dev/compare/dbos-vs-temporal)
- DBOS vendor claims: step latency of about 1–2 ms (one Postgres write) vs tens to hundreds of ms for Temporal, and 2–10x lower running cost. These are vendor figures with no independent benchmark found — [DBOS compare page](https://dbos.dev/compare/dbos-vs-temporal)
- Temporal Python SDK `temporalio` 1.37.0 (2026-11-24), classifiers 3.11–3.15 — [PyPI temporalio](https://pypi.org/project/temporalio/)
- Prefect 3.9.6 (2026-11-30); Dagster 1.13.32 (2026-12-04, requires <3.15); Celery 5.7.0 (2026-11-05); Ray 2.61.0 (2026-12-05); Hatchet SDK 2.0.3 (2026-12-08); Inngest Python SDK 0.5.20 (2026-11-02, still 0.x) — [PyPI prefect](https://pypi.org/project/prefect/); [PyPI dagster](https://pypi.org/project/dagster/); [PyPI celery](https://pypi.org/project/celery/); [PyPI ray](https://pypi.org/project/ray/); [PyPI hatchet-sdk](https://pypi.org/project/hatchet-sdk/); [PyPI inngest](https://pypi.org/project/inngest/)
- The PydanticAI DBOS integration example uses SQLite as the DBOS system database — [pydantic.dev DBOS](https://pydantic.dev/docs/ai/capabilities/durable_execution/dbos/index.md)
- `aiosqlite` 0.22.1 (2025-12-23) — [PyPI aiosqlite](https://pypi.org/project/aiosqlite/)

### Inferences
- **Key BRAIN-specific pattern, regardless of framework:**
  - Split "submit" and "poll" into separate idempotent steps, and persist the returned simulation/progress URL *before* polling.
  - On crash recovery, resume polling existing progress URLs and never resubmit. Durable frameworks give this automatically: DBOS and Temporal record step outputs, so a completed submit step is not re-executed.
  - The concurrency cap must be global per account. Examples: a DBOS queue with `concurrency=N`, a Temporal worker with `max_concurrent_activities` plus a semaphore, or a SQL `COUNT(*) WHERE state='submitted' < N` check in the homemade version.
- **DBOS queue features (background knowledge, not re-verified this session because docs.dbos.dev was not reachable):**
  - global `concurrency` and per-process `worker_concurrency`
  - a `limiter={"limit": n, "period": seconds}` rate limiter
  - deduplication IDs, priority, and workflow timeouts
  - workflows recovered automatically on restart
  - These map well onto the per-account simulation slot limit.
- **Temporal strengths:** a durable timer for long polls (`workflow.sleep` of hours is free), a full event history UI, and versioning for long-lived workflows. The cost is running the Temporal server. A `temporal server start-dev` single binary works for dev, but production needs Postgres or Cassandra plus the server, or Temporal Cloud.
- **Prefect 3 and Dagster** are scheduled-pipeline and data-asset tools. They are useful if nightly ETL of results, dashboards and reports become central, but they are not designed as a rate-limited queue of thousands of fine-grained remote jobs.
- **Celery + Redis** adds a broker and has weak durability for minutes-to-hours tasks: visibility timeouts and ack semantics are background knowledge. Flag it as unnecessary infrastructure.
- **Ray** is for distributing local compute, which this workload does not need.
- **Hatchet and Inngest** are viable durable-queue products: Hatchet runs on Postgres, and Inngest is event-driven. They need a separate server or SaaS, and Inngest's Python SDK is still 0.x.

### Gaps
- The DBOS queue API details could not be fetched (docs.dbos.dev was blocked in this session). Verify the parameter names before implementing.
- No independent latency or operations-cost benchmark for DBOS vs Temporal vs Hatchet was found. All performance claims are vendor claims.

## 5. Storage (SQLite WAL, DuckDB, PostgreSQL + pgvector, Parquet/Arrow, Redis, vector search, graph storage)

### Takeaway
- **Tier 1:** SQLite in WAL mode holds the experiment and job store (expressions, simulations, metrics, LLM calls). Parquet files written with PyArrow or Polars hold daily PnL series, and DuckDB queries both ad hoc.
- **Tier 2+:** PostgreSQL, which also serves as the DBOS/Temporal backend and optionally pgvector. Use SQLAlchemy 2.x + Alembic for both.
- Redis is not needed.
- Vector search is optional. Exact-expression dedup is better done with canonical hashes. If semantic similarity over hypotheses is wanted, use sqlite-vec (tier 1, pre-1.0) or pgvector.
- Graph storage for lineage (parent→child mutations) fits Postgres or SQLite recursive CTEs. **Kùzu is archived** and should not be adopted.

### Cited Findings
- SQLAlchemy 2.1.10 (2026-12-04, requires >=3.11); Alembic 1.20.1; SQLModel 0.0.50 (still 0.x) — [PyPI sqlalchemy](https://pypi.org/project/sqlalchemy/); [PyPI alembic](https://pypi.org/project/alembic/); [PyPI sqlmodel](https://pypi.org/project/sqlmodel/)
- psycopg 3.3.10 (2026-12-08), **LGPL-3.0** — [PyPI psycopg](https://pypi.org/project/psycopg/)
- DuckDB 2.0.1 (2026-11-20) — [PyPI duckdb](https://pypi.org/project/duckdb/)
- pgvector Python 0.5.1 (2026-10-09); sqlite-vec 0.1.9 (2026-03-31, still pre-1.0); LanceDB 0.42.1 (2026-11-30) — [PyPI pgvector](https://pypi.org/project/pgvector/); [PyPI sqlite-vec](https://pypi.org/project/sqlite-vec/); [PyPI lancedb](https://pypi.org/project/lancedb/)
- **Kùzu:** the repository was archived on 2025-10-10 with final release 0.11.3. The PyPI page says it is no longer receiving updates. RyuGraph (Predictable Labs) and Bighorn (Kineviz) are community forks — [PyPI kuzu](https://pypi.org/project/kuzu/); [kuzudb/kuzu README](https://raw.githubusercontent.com/kuzudb/kuzu/master/README.md); [RyuGraph fork](https://github.com/predictable-labs/ryugraph)
- Neo4j Python driver 6.4.1 (2026-10-15) — [PyPI neo4j](https://pypi.org/project/neo4j/)

### Inferences
- **Data volume:** about 10^5–10^6 simulations, each a row of about 20 metrics plus a PnL vector of about 2,500 days × 8 bytes (about 20 KB), totals tens of GB at most. That fits SQLite + Parquet on a laptop. Postgres is chosen for concurrency, durability and backend sharing, not size.
- **SQLite WAL:** a single writer is fine when one worker process owns writes. Set `busy_timeout` and keep transactions short. Multiple concurrent writer processes point toward Postgres.
- **DuckDB** is an analytics engine. It reads Parquet and can attach SQLite or Postgres, but it is not ideal as the OLTP job store under concurrent writers. Use it for analysis, notebooks and dashboards.
- **Self-correlation checks** against already-submitted alphas need PnL vectors in memory, as NumPy arrays loaded from Parquet. They do not need a vector database. A cosine or correlation matrix multiply over about 10^4 series is milliseconds to seconds.
- **Lineage graph:** store edges in an `alpha_parent(child_id, parent_id, op)` table and query with `WITH RECURSIVE`. Neo4j is unnecessary infrastructure at this scale.
- **Redis:** only needed if Celery is chosen or if multiple hosts need a shared token bucket. The Postgres-backed DBOS limiter or Postgres advisory locks cover tier 3 without Redis.

### Gaps
- Kùzu's archive status comes from the PyPI notice and README plus third-party pages. The GitHub banner was not directly observed.
- DuckDB 2.0 release notes and breaking changes were not reviewed.

## 6. HTTP, rate limiting, retries, circuit breakers, session/credential management

### Takeaway
Use the following stack:
- **httpx** AsyncClient with a persistent cookie jar for the BRAIN session
- **tenacity** or **stamina** for retries with jitter, honoring `Retry-After`
- **aiolimiter**, or an `asyncio.Semaphore` plus a DB-enforced slot count, for request-rate and concurrency limits
- re-authentication on 401
- a simple homemade circuit breaker or **purgatory** (async-native) rather than pybreaker
- credentials from **keyring** (OS secret store), or the 1Password CLI, loaded via **pydantic-settings**, never committed `.env` files in production

### Cited Findings
- httpx 0.29.0 (2026-11-26, still pre-1.0), BSD-3 — [PyPI httpx](https://pypi.org/project/httpx/)
- tenacity 9.2.1 (2026-10-07); stamina 26.2.0 (2026-11-15; an opinionated wrapper around tenacity, per its author's docs — background knowledge) — [PyPI tenacity](https://pypi.org/project/tenacity/); [PyPI stamina](https://pypi.org/project/stamina/)
- aiolimiter 1.3.0 (2026-09-07) — [PyPI aiolimiter](https://pypi.org/project/aiolimiter/)
- purgatory 3.0.2 (2026-11-11, async circuit breaker); pybreaker 1.4.1 (2025-09-21) — [PyPI purgatory](https://pypi.org/project/purgatory/); [PyPI pybreaker](https://pypi.org/project/pybreaker/)
- keyring 25.7.0 (2025-11-16); pydantic-settings 2.16.4 (2026-12-03); Pydantic 2.14.4 (2026-11-19) — [PyPI keyring](https://pypi.org/project/keyring/); [PyPI pydantic-settings](https://pypi.org/project/pydantic-settings/); [PyPI pydantic](https://pypi.org/project/pydantic/)
- A community BRAIN client, autobrain-sim, states that its polling honors the `Retry-After` header returned by the BRAIN API on simulation progress URLs — [PyPI autobrain-sim](https://pypi.org/project/autobrain-sim). The general convention is that 429 responses may carry `Retry-After`, per RFC 6585 as summarized in [Databento rate-limit docs](https://databento.com/docs/api-historical/basics/rate-limits?lang=python)
- Other community BRAIN clients: [brain-login-and-sim](https://pypi.org/project/brain-login-and-sim/), [RussellDash332/WQ-Brain](https://github.com/RussellDash332/WQ-Brain)

### Inferences
- **Polling loop:**
  - `GET progress_url`. If `Retry-After` is present, sleep that many seconds (parse it as a float; it may be fractional), clamped to a sane min and max. If absent, the simulation is complete, so fetch the alpha ID and results.
  - On 429, back off using Retry-After. On 401 or 403, re-authenticate once and retry.
  - Treat the platform's concurrent-simulation limit as a hard semaphore. Do not rely on 429s.
- **Rate limiting:** keep `aiolimiter.AsyncLimiter` for request rate (requests/second) separate from a concurrency semaphore for in-flight simulations (slots). They are different limits.
- **Retries:** tenacity's `wait_exponential_jitter` plus a custom `wait` callable that reads `Retry-After` from the exception covers both cases. Stamina adds sane defaults and test hooks.
- **Circuit breaker:** after K consecutive platform 5xx errors or authentication failures, pause the whole submitter for a cool-down and alert. This is simple enough to implement in about 30 lines. purgatory is an async-native option.
- **Credentials:** store the BRAIN email and password in the OS keyring (`keyring.get_password("brain", user)`) or fetch them via `op read`. `pydantic-settings` `SecretStr` fields keep them out of logs. Persist session cookies to disk only if they are encrypted or placed under user-only permissions. Re-login on expiry rather than storing long-lived tokens.

### Gaps
- No official WorldQuant BRAIN API documentation was retrievable in this session. The following are **not verified from primary sources**: exact concurrency limits, the session lifetime, whether `Retry-After` appears on 429 vs progress responses, and authentication flow details such as basic auth followed by a cookie, or biometric/persona checks. These should be confirmed empirically or from BRAIN's in-platform docs.
- WorldQuant's own `ace_lib` helper was not found in search.

## 7. Expression parsing and canonicalization (Lark vs parsimonious vs Pratt parser; egglog)

### Takeaway
Use **Lark** (LALR mode, MIT, mature) for a BRAIN expression grammar, or a hand-written Pratt parser if you want zero dependencies and precise error messages. Either way, parse into your own typed, frozen dataclass AST. For canonicalization, start with rule-based normalization in Python plus a structural hash: commutative argument sorting, constant folding, alias rewriting. **egglog** (e-graphs, requires Python >=3.12) is promising for discovering equivalent forms but is an advanced, optional tier-2+ addition.

### Cited Findings
- Lark 1.3.1 (2025-10-27), MIT — [PyPI lark](https://pypi.org/project/lark/)
- parsimonious 0.11.0 (2025-11-12), MIT — [PyPI parsimonious](https://pypi.org/project/parsimonious/)
- egglog (Python bindings) 14.0.0 (2026-09-20), MIT, requires >=3.12, classifiers 3.12–3.14 — [PyPI egglog](https://pypi.org/project/egglog/)
- Hypothesis 6.170.34 (2026-12-08), MPL-2.0 — [PyPI hypothesis](https://pypi.org/project/hypothesis/)

### Inferences
- **Lark vs parsimonious:** Lark offers LALR (fast) and Earley (ambiguity-tolerant) parsers and tree transformers, and it is widely used. Parsimonious is PEG-only and slower, with less active development. BRAIN expressions are simple: function calls, infix arithmetic and comparisons, ternaries, and assignments with `;`. A Pratt parser is about 200 lines and gives full control over error recovery and the typing hooks needed by the generator.
- **Property-based tests (Hypothesis)** are high-value here:
  - round-trip `parse(print(ast)) == ast`
  - `canonical(canonical(e)) == canonical(e)`
  - generated expressions always type-check
- **egglog:** equality saturation can prove `rank(rank(x)) ≈ rank(x)` or `ts_mean(x+y,d) == ts_mean(x,d)+ts_mean(y,d)` style rewrites and pick a canonical extraction. The risks are a learning curve and rapid major-version churn (it is at version 14). Use it offline for dedup research. A simple rewrite system is sufficient for an MVP.
- Semantic duplicates, where expressions differ but produce the same PnL, are best caught by PnL correlation after simulation, or ideally beforehand with cheap local proxies.

### Gaps
- No benchmarks of Lark vs a Pratt parser on this grammar were found. The egglog Python API stability and changelog for v14 were not reviewed.

## 8. Observability and UI (structlog, OpenTelemetry, Logfire, MLflow 3.x vs W&B vs Aim, Langfuse/Phoenix, Prometheus/Grafana; Typer, FastAPI, Streamlit/Panel/NiceGUI/Textual)

### Takeaway
- **Logging:** use structlog JSON logs everywhere, with the OpenTelemetry API for traces.
- **Hosted tracing:** Logfire is the lowest-friction option, being OTel-native and integrated with PydanticAI. Langfuse is the self-hostable, MIT-licensed choice for LLM tracing.
- **Experiment tracking:** the engine's own DB is the source of truth. MLflow 3.x is optional, mainly as a UI and for GenAI tracing and evaluation. Aim looks stale and should be avoided.
- **UI:** a Typer CLI first, then Streamlit (or Panel/NiceGUI) for a read-only dashboard over DuckDB/SQLite. Add FastAPI only when a service API is needed. Textual is a nice option for a terminal monitor.

### Cited Findings
- structlog 26.1.0 (2026-06-06); opentelemetry-sdk 1.46.1 (2026-12-04); Logfire 6.2.0 (2026-12-05, MIT SDK) — [PyPI structlog](https://pypi.org/project/structlog/); [PyPI opentelemetry-sdk](https://pypi.org/project/opentelemetry-sdk/); [PyPI logfire](https://pypi.org/project/logfire/)
- MLflow 3.18.0 (2026-11-03). Its releases include GenAI evaluation and tracing features, and 3.18.0 fixed a FileStore trace path-traversal vulnerability (reported as CVE-2026-53995 via an aggregator) — [PyPI mlflow](https://pypi.org/project/mlflow/); [mlflow.org releases](https://mlflow.org/releases/); [Releasebot MLflow](https://releasebot.io/updates/mlflow)
- MLflow 3.9.0 (Jan 2026) added agent dashboards, judge tooling, continuous monitoring and distributed tracing — [MLflow 3.9.0 announcement](https://groups.google.com/g/mlflow-users/c/u3L8XkfNqJ8); [MLflow 3 launch blog](https://mlflow.org/blog/mlflow-3-launch)
- W&B `wandb` 0.31.3 (2026-12-03) — [PyPI wandb](https://pypi.org/project/wandb/)
- **Aim** 3.29.1, last release 2025-05-08 (about 19 months before this check) — [PyPI aim](https://pypi.org/project/aim/)
- Langfuse SDK 5.3.0 (2026-12-02, MIT) — [PyPI langfuse](https://pypi.org/project/langfuse/)
- Arize Phoenix 22.2.0 (2026-12-08), **Elastic-2.0** license — [PyPI arize-phoenix](https://pypi.org/project/arize-phoenix/)
- prometheus-client 0.26.0 (2026-07-24) — [PyPI prometheus-client](https://pypi.org/project/prometheus-client/)
- Typer 0.29.3; FastAPI 0.165.2; Streamlit 1.68.0; Panel 1.11.2 (requires >=3.12); NiceGUI 4.1.0; Textual 8.2.8 (2026-06-30) — [PyPI typer](https://pypi.org/project/typer/); [PyPI fastapi](https://pypi.org/project/fastapi/); [PyPI streamlit](https://pypi.org/project/streamlit/); [PyPI panel](https://pypi.org/project/panel/); [PyPI nicegui](https://pypi.org/project/nicegui/); [PyPI textual](https://pypi.org/project/textual/)
- MLflow auto-tracing covers PydanticAI among other frameworks — [MLflow 3 page](https://mlflow.org/releases/3)

### Inferences
- **Experiment tracking:** BRAIN alphas are not ML training runs. The natural record is the engine's relational schema (expression, settings, sim ID, metrics, checks, lineage, LLM prompt ID). Pushing every simulation into MLflow or W&B duplicates state.
  - MLflow, self-hosted with OSS Apache-2.0 and a SQLite backend, is useful if you want its UI for comparing runs and GenAI traces.
  - W&B is SaaS with per-seat cost.
  - Aim's long release gap suggests low maintenance.
- **LLM tracing:**
  - Logfire is fastest to set up and pairs with PydanticAI. The SDK is MIT, but the backend is a commercial SaaS with a free tier; pricing was not verified.
  - Langfuse can be self-hosted (Postgres plus ClickHouse in recent versions, which is background knowledge), which is heavier.
  - Phoenix runs locally with a single command but carries the Elastic-2.0 license.
  - For tier 1, logging prompts and responses into SQLite is sufficient.
- **Metrics:** Prometheus/Grafana only become worthwhile at tier 3, or when running as a long-lived service. Tier 1–2 can expose a few counters (slots in use, sims/hour, 429 count, LLM spend) on the dashboard.
- **Dashboards:**
  - Streamlit is the quickest for a read-only research dashboard.
  - Panel suits heavy interactive plotting with HoloViews/Bokeh.
  - NiceGUI suits app-like UIs with controls.
  - Textual gives an SSH-friendly live monitor.
  - Pick one. Streamlit is the default recommendation.

### Gaps
- Logfire and Langfuse Cloud pricing and the Langfuse self-host requirements in v3+/v5 were not verified this session.
- CVE-2026-53995 was seen only via an aggregator. Verify it on the MLflow GitHub advisories.

## 9. Packaging, dev tooling, configuration, plugin systems

### Takeaway
- **Tooling:** uv (project, lockfile, Python management), ruff (lint and format), and one type checker. Pyright and mypy are mature; Astral's `ty` has reached 1.x and is worth evaluating. Add pytest with Hypothesis, pre-commit, and Docker only for tier 2+ deployment.
- **Configuration:** Pydantic v2 models loaded from TOML or YAML, with a canonical JSON content hash (sha256) stored on every run. This beats Hydra/OmegaConf for a service-style engine; Hydra fits CLI sweep experiments.
- **Plugins:** start with a simple decorator registry. Use `importlib.metadata` entry points only when third-party packages must contribute operators, generators or scorers. pluggy is warranted only for hook-heavy extension points.

### Cited Findings
- uv 0.13.13 (2026-12-04, still 0.x); ruff 0.17.6; mypy 2.4.1 (2026-10-28); pyright 1.1.414; `ty` 1.3.0 (2026-12-07) — [PyPI uv](https://pypi.org/project/uv/); [PyPI ruff](https://pypi.org/project/ruff/); [PyPI mypy](https://pypi.org/project/mypy/); [PyPI pyright](https://pypi.org/project/pyright/); [PyPI ty](https://pypi.org/project/ty/)
- pytest 9.2.0; Hypothesis 6.170.34; pre-commit 4.7.0 (requires >=3.11) — [PyPI pytest](https://pypi.org/project/pytest/); [PyPI hypothesis](https://pypi.org/project/hypothesis/); [PyPI pre-commit](https://pypi.org/project/pre-commit/)
- hydra-core 1.3.8 (2026-10-25) and omegaconf 2.4.0 (2026-10-09). Both had releases in late 2026 after years at 1.3.x/2.3.x — [PyPI hydra-core](https://pypi.org/project/hydra-core/); [PyPI omegaconf](https://pypi.org/project/omegaconf/)
- pluggy 1.7.0 (2026-10-15) — [PyPI pluggy](https://pypi.org/project/pluggy/)
- The LiteLLM compromises spread via CI (a poisoned GitHub Action) and stolen PyPI publishing credentials. Exact version pinning and verification were recommended — [Snyk](https://snyk.io/articles/poisoned-security-scanner-backdooring-litellm); [heise](https://heise.de/-11224139)

### Inferences
- **uv** with `uv.lock` hashes, plus `uv sync --locked` in CI and Docker, is the reproducibility baseline. It is also the main defense against compromised PyPI releases like LiteLLM's. Consider a dependency cooldown (do not adopt releases younger than N days) via uv's `exclude-newer`, which is background knowledge, not re-verified.
- Python version pin: `requires-python = ">=3.12,<3.15"`, developed on 3.13. Avoid CrewAI (<3.14) and vLLM (<3.15) in the core environment if targeting 3.14.
- Pydantic v2 (2.14) with SQLAlchemy 2.x: keep ORM models and Pydantic DTOs separate. SQLModel is still 0.x, so it is optional.
- **Content-hashed configs:** `hashlib.sha256(model.model_dump_json(sort_keys...))`. Pydantic's `model_dump_json` lacks `sort_keys`, so use `json.dumps(model.model_dump(mode="json"), sort_keys=True)`; this is background knowledge. Store the hash on each simulation row so any result is traceable to the exact generator, LLM prompt template and optimizer config.

### Gaps
- `ty` 1.x feature completeness relative to mypy/pyright was not reviewed. uv's `exclude-newer` relative-date support was not re-verified.

## 10. Recommended tiers (synthesis) and multi-account / platform-terms caveat

### Takeaway
**Tier 1 (laptop MVP)** — Python 3.13, uv, ruff and pyright (or ty), pytest with Hypothesis.
- HTTP: httpx, tenacity or stamina, aiolimiter.
- Data: Pydantic v2 + pydantic-settings + keyring; SQLite WAL via SQLAlchemy 2.1 + Alembic; Parquet + Polars/DuckDB; NumPy, SciPy, statsmodels.
- Search and generation: Optuna 5 ask/tell (RDB storage on the same SQLite); Lark or a Pratt parser; direct `anthropic` SDK with strict structured outputs and prompt caching.
- Runtime and UI: an asyncio worker with a DB job table; structlog; Typer CLI; Streamlit dashboard.
- No servers.

**Tier 2 (durable, observable, power user / small team)** — Tier 1 plus the following.
- Storage and durability: PostgreSQL 16+ (with optional pgvector); DBOS for durable workflows, queues, concurrency limits and recovery, with Temporal as the heavier alternative.
- Agents and search: PydanticAI (optional) with DBOS durability; pyribs QD archive; LightGBM surrogate.
- Observability: OpenTelemetry → Logfire (or self-hosted Langfuse/Phoenix); optional MLflow 3 UI.
- Interfaces: an MCP server (FastMCP) exposing read and query tools; Docker Compose (app + Postgres).

**Tier 3 (distributed)** — Postgres-backed DBOS with several worker processes, or Temporal Cloud/self-hosted. Add FastAPI service, Prometheus/Grafana and multi-user auth. A shared limiter keyed per BRAIN account is enforced centrally.
- **However, WorldQuant guidance treats duplicate accounts per individual as grounds for disqualification.** "Scaling out" must therefore mean many *users*, each with their own single account and credentials, not one person sharding across accounts.

### Cited Findings
- WorldQuant's International Quant Championship guidelines state that duplicate accounts belonging to one individual are grounds for disqualification not only from the IQC but also from BRAIN and the WorldQuant Challenge, and ask users to deactivate any duplicates — [WorldQuant IQC guidelines](https://www.worldquant.com/vi/iqc)
- Context on the BRAIN consultant program — [platform.worldquantbrain.com consultant program](https://platform.worldquantbrain.com/consultant-program); [worldquant.com/brain](https://www.worldquant.com/brain)
- Durability integrations exist for the tier-2 choices: PydanticAI with DBOS and with Temporal — [pydantic.dev DBOS](https://pydantic.dev/docs/ai/capabilities/durable_execution/dbos/index.md); [pydantic.dev Temporal](https://pydantic.dev/docs/ai/integrations/durable_execution/temporal/)

### Inferences
- **Why DBOS over Temporal for tier 2:**
  - It keeps the "single Python process + Postgres" operational model, with no extra server. The engine already needs Postgres for the experiment store.
  - The workload is a single account with a small concurrency cap, so Temporal's horizontal scalability is wasted.
  - Pick Temporal if the team already operates it, if multi-language workers are needed, or if Temporal Cloud is acceptable.
- **Why not Prefect, Dagster, Celery or Ray:** each adds a server or broker and targets a different shape of problem. They are flagged as unnecessary infrastructure for tiers 1–2.
- **Tier 3:** the real scaling bottleneck is platform simulation slots per account, not compute. Distributed infrastructure mainly helps multiple *researchers* share a generator, LLM budget and knowledge base. Automated scraping or high-frequency use may also be limited by BRAIN's terms of use. Check them before building tier 3.
- **Estimated cost by tier:**
  - Tier 1 costs about $0 in infrastructure plus LLM API spend. Batch API and prompt caching can cut LLM cost substantially; the batch discount is 50%.
  - Tier 2 adds a small VM or managed Postgres, and optionally a Logfire or Langfuse plan.
  - Tier 3 adds Temporal Cloud or Kubernetes costs, which are hard to justify given the platform limits.

### Gaps
- The full BRAIN Terms of Use text, including automation/API usage clauses, rate-limit policy and consultant-program multi-account rules, was not retrieved. Only the IQC guideline statement was found.
- No primary-source documentation of BRAIN's API limits (concurrent simulations per user tier, session TTL) was found. Community clients are the only evidence.
