# Automatic Generation of Formulaic Alpha Expressions (Symbolic Factor Mining), 2019–2026: GP, RL, LLM and Hybrid Methods, and Their Fit to a Typed-IR, Budget-Limited (WorldQuant BRAIN-style) Engine

> **Method and access caveats (read first).** In this session arxiv.org, export.arxiv.org and the GitHub API were blocked by the network proxy. Full-text fetches failed, so the evidence below comes from **web-search result summaries of the primary pages** (arXiv abstract/HTML pages, AAAI/ICML/NeurIPS/ICLR/ACL proceedings listings). Because of this:
> - Headline numbers are quoted **only where the search summary reproduced them from the abstract** (for example AlphaAgent's 11.0%/IR 1.5). Most per-table IC/RankIC values could **not** be retrieved and are listed as gaps. They are not filled from memory.
> - Repository **licenses could not be verified** in-session (GitHub API returned 403). See the Gaps under the IR / tooling question.
> - Several 2026 arXiv IDs (26xx.xxxxx) were surfaced by search only as titles or fragments. They are listed as 2026 leads with the one-line description the search returned. They are not verified summaries.
>
> **Evidence grades used below.** **A** = peer-reviewed venue (KDD/AAAI/ICML/NeurIPS/ICLR/ACL/IJCAI/RFS) plus public code. **B** = peer-reviewed, or a preprint with code, with only abstract-level claims verified here. **C** = preprint only, claims seen only as abstract or fragment. **D** = design doc or repo README, no paper.
> **Market flag.** "[A-share/Qlib]" marks results that are only on Chinese A-share CSI300/CSI500 universes using Qlib-style data.

---

## 1. Genetic programming / symbolic regression / quality-diversity for alpha mining

### Takeaway
GP is the universal baseline in this literature, and every later paper reports beating it. Its known failures are search inefficiency in a sparse space, premature convergence or homogenization, bloat, and overfitting/decay. The QD ideas that matter for a BRAIN engine (behavior-descriptor archives, PCA-QD, island/budget orchestration) date back to AutoAlpha (IJCAI 2020) and returned in 2025–2026 LLM papers (QuantEvolve, GoAnt, QuantEvolver). No peer-reviewed head-to-head of MAP-Elites variants on trading performance was found.

### Cited Findings
- **AutoAlpha (Zhang, Li, Jin, Li; arXiv 2002.08245; IJCAI-20).** Argues that vanilla GA is "generally inefficient in mining effective formulaic alphas" because effective alphas are sparse in the huge search space. It adds a **hierarchical** structure to narrow the search to promising regions, a **PCA-based Quality-Diversity search (PCA-QD)** that steers away from well-explored space, **warm-start and replacement** methods against premature convergence, and an ensemble learning-to-rank model on top of the mined alphas. Backtests are on the Chinese stock market only [A-share]. Grade B. — [arXiv 2002.08245](https://arxiv.org/abs/2002.08245v1); [ar5iv HTML](https://ar5iv.arxiv.org/html/2002.08245)
- Name collision: a later "AutoAlpha" (Kou et al., 2024) uses LLMs to evaluate and select alpha candidates. Cite Zhang et al. 2020 for the GP/QD method. — [ACL 2026 long.538 PDF](https://aclanthology.org/2026.acl-long.538.pdf)
- **Warm-start GP (arXiv 2412.00896).** Notes that "traditional GP often struggles in stock alpha factor discovery due to its vast search space, overwhelming computational burden, and sporadic effective alphas", and proposes warm-starting GP from known alphas. — [ar5iv 2412.00896](https://ar5iv.labs.arxiv.org/html/2412.00896)
- **Strongly-Typed GP (Montana 1995).** *Evolutionary Computation* 3(2):199–230, DOI 10.1162/evco.1995.3.2.199. It enforces data-type constraints so that "functions operate on appropriate data types", using generic functions and generic data types. The journal version added generic/void types, local variables and run-time error trapping over the 1994 BBN report. This is the canonical basis for a typed alpha IR (matrix/vector/group field types). — [GP Bibliography entry](https://gpbib.cs.ucl.ac.uk/gp-html/montana_stgpEC.html); [STGP entry](https://gpbib.cs.ucl.ac.uk/gp-html/montana_stgp2.html)
- **QD for trading strategies, 2025–2026:**
  - **QuantEvolve (arXiv 2510.18569)** combines QD optimization with hypothesis-driven strategy generation. Its feature map uses investor-facing dimensions (strategy type, risk profile, turnover, return characteristics). It targets full strategies, not single factors. Grade C. — [arXiv 2510.18569](https://arxiv.org/html/2510.18569v1)
  - **GoAnt (arXiv 2609.08719, 2026)** frames factor mining as **fixed-budget QD search**. Its archive ("Mental Map") partitions factors by leakage-free execution profile. A "Queen Ant" orchestrator allocates the evaluation budget across three parallel "Worker-Ant" generator islands. It reports behavioral coverage rather than cross-sectional correlation, and it uses market-microstructure data. Grade C. — [arXiv 2609.08719](https://arxiv.org/pdf/2609.08719)
  - **QuantEvolver (arXiv 2605.15412, 2026)** pairs an LLM miner with a **Diversity-Complementarity reward** that calibrates predictive performance with novelty, redundancy, behavioral diversity and complementarity. Grade C. — [arXiv 2605.15412](https://arxiv.org/pdf/2605.15412)
- Background on QD as a field: "Quality-Diversity Optimization: a novel branch of stochastic optimization" (arXiv 2012.04322) and "Dynamic Quality-Diversity Search" (arXiv 2404.05769). MAP-Elites keeps only the best solution in each cell of a behavior-descriptor grid. — [arXiv 2012.04322](https://arxiv.org/pdf/2012.04322); [arXiv 2404.05769](https://arxiv.org/pdf/2404.05769)
- **2026 EC survey.** "Towards Autonomous Formulaic Alpha Discovery: An Evolutionary Computation Perspective" (arXiv 2608.01789) defines automated formulaic alpha discovery and characterizes its symbolic search space. It proposes a six-component autonomous evolutionary framework and a component-level taxonomy, from human-guided construction to foundation-model-guided and agentic discovery, plus an "autonomy-oriented evaluation protocol". It covers learned evaluators, proxy fitness, Bayesian optimization and multi-fidelity scheduling for evaluation cost, and flags **surrogate bias** as the main risk. Only the structure was retrieved, not its conclusions. Grade C. — [arXiv 2608.01789](https://arxiv.org/pdf/2608.01789)
- In AlphaAgent's decay study, **GP-mined factors decayed**: "Traditional factors (Alpha158, GP, RSI) exhibited substantial decay, with their predictive power declining from initial values of 0.022–0.036 to near zero" (IC, 2020–2024). — [AlphaAgent arXiv 2502.16789v2](https://arxiv.org/html/2502.16789v2)

### Inferences
- For a remote, rate-limited backtester, vanilla GP is the worst fit among the families covered here. It needs thousands of fitness evaluations per generation, and the papers above describe it as inefficient even with cheap local evaluation. GP stays useful as (a) a **local-proxy search** run on a cheap offline evaluator, or (b) a **mutation/crossover operator library** over a typed IR (STGP-style typed crossover keeps offspring valid by construction).
- QD archives (MAP-Elites style) map naturally onto BRAIN constraints. Descriptor axes could be data-field family, operator family, turnover bucket, neutralization/universe, and self-correlation cluster. GoAnt's "fixed budget + islands + orchestrator" design is the published pattern closest to budget-limited remote evaluation.

### Gaps
- The full numbers for AutoAlpha and for GP baselines on any market were not retrievable (arXiv blocked).
- No paper was found applying **MAP-Elites proper** (Mouret & Clune) to formulaic alphas with a peer-reviewed head-to-head evaluation. A search summary explicitly stated "I did not find a head-to-head benchmark comparing MAP-Elites variants on trading performance."
- gplearn-based factor-mining practice (popular in Chinese practitioner blogs), PySR and DEAP were not covered by primary sources this session. Bloat-control and novelty-search literature specific to alphas was not found.

---

## 2. RL-based formulaic alpha mining (AlphaGen, AlphaForge, AlphaQCM, MCTS, risk-seeking)

### Takeaway
The RL line (AlphaGen at KDD 2023, then RiskMiner, AlphaForge at AAAI 2025, AlphaQCM at ICML 2025, AlphaSAGE at ICLR 2026, AlphaCFG in 2026) made three ideas standard. (1) Reward a **new alpha by its marginal contribution to a combined pool**, not by its standalone IC. (2) Generate expressions token by token in **Reverse Polish Notation** under a grammar or validity mask. (3) Fix reward sparsity and diversity collapse with dense or structural rewards, distributional RL, GFlowNets, or MCTS. These methods need **very many evaluations** (local tensor IC computation), and almost all results are [A-share/Qlib] CSI300/CSI500, with some US additions in 2025–2026.

### Cited Findings
- **AlphaGen (Yu, Xue, Ao et al.; arXiv 2306.12964; KDD 2023 ADS track; code RL-MLDM/alphagen).** It compares against PPO, GP, MLP, LightGBM and XGBoost on CSI300 and CSI500. It reports "the highest IC and rank IC across all the methods" while "only explicitly optimized against the IC metric". It also notes that baseline formulaic generators, "especially the RL-based ones", perform poorly on test because an agent optimized on single-alpha IC "is prone to falling into local optima and thus overfitting on the training set". This is the motivation for the synergistic pool reward. [A-share/Qlib]. Grade A. — [arXiv 2306.12964](https://arxiv.org/pdf/2306.12964); [GitHub RL-MLDM/alphagen](https://github.com/RL-MLDM/alphagen)
- Follow-up: "Synergistic Formulaic Alpha Generation for Quantitative Trading based on Reinforcement Learning" (arXiv 2401.02710). — [arXiv 2401.02710](https://arxiv.org/html/2401.02710v2)
- **RiskMiner (Ren et al.; arXiv 2402.07080, Feb 2024).** It recasts alpha mining as a **reward-dense MDP** solved by **risk-seeking MCTS**. A risk-seeking policy network serves as both tree policy and rollout policy, so it optimizes **best-case** rather than average performance. It reports outperforming SOTA on "two real-world stock sets" and "the most profitable results under a realistic trading setting". Exact numbers were not retrieved. Grade C. — [arXiv 2402.07080](https://arxiv.org/abs/2402.07080v2)
- **AlphaForge (arXiv 2406.18394; AAAI 2025, 39(12):12524–12532).** Two stages. (1) A **generative-predictive network**: a **surrogate model** learns the distribution of alpha scores, and the generator is trained to maximize the surrogate's output (inspired by Linder et al. 2020). (2) A **dynamic combination model** that reassesses factors every day and re-weights the ones with recent performance. It claims to beat contemporary benchmarks and improve portfolio returns, including in "real money investment". Grade A/B. — [AAAI proceedings](https://ojs.aaai.org/index.php/AAAI/article/view/33365); [arXiv 2406.18394](https://arxiv.org/html/2406.18394v5)
- **AlphaQCM (Zhu & Zhu; ICML 2025, PMLR 267:80463–80479).** It treats alpha discovery as a **non-stationary, reward-sparse MDP**. It learns a Q network and a quantile network, and uses the Quantiled Conditional Moment method to obtain unbiased variance from possibly biased quantiles, which drives exploration. It "significantly outperforms its competitors, particularly when dealing with large datasets comprising numerous stocks". Grade A/B. — [PMLR](https://proceedings.mlr.press/v267/zhu25ag.html); [ICML poster](https://icml.cc/virtual/2025/poster/46517)
- **AlphaSAGE (arXiv 2509.25055; ICLR 2026).** It addresses RL reward sparsity, weak structural encoding, and mode collapse. It combines an **R-GCN encoder over the alpha AST**, **GFlowNet** exploration, and a dense reward with **structural-integrity and novelty bonuses**. It claims a "more diverse, novel, and highly predictive portfolio of alphas" on Chinese and US data. v3 is dated 19 May 2026. Grade B. — [ICLR 2026 poster](https://iclr.cc/virtual/2026/poster/10006456); [arXiv 2509.25055](https://arxiv.org/html/2509.25055v1)
- **AlphaCFG (Yang et al.; arXiv 2601.22119, Jan 2026; code public).** A **context-free grammar** defines the search space with two languages: **α-Syn**, which guarantees syntactic correctness, and **α-Sem**, which also enforces financial semantic validity. Search is a tree-structured MDP with IC reward, solved by **MCTS with neural policy/value networks**. It claims better search efficiency and profitability on Chinese and US data, and finds that "improved grammar design yields faster convergence and higher-quality factors". Grade C. — [arXiv 2601.22119](https://arxiv.org/html/2601.22119v1)
- 2026 multi-objective RL lead: **AlphaPareto** (arXiv 2609.34188), "Formulaic Alpha Discovery with LLM-Guided Multi-Objective Reinforcement Learning". Title only. — [arXiv 2609.34188](https://arxiv.org/pdf/2609.34188)

### Inferences
- The RL methods assume **cheap, local, vectorized IC evaluation**: an episode generates one expression and is rewarded on a pool. On BRAIN, where one simulation takes on the order of minutes and is rate-limited, on-policy RL is impractical as the outer loop. What transfers is: (a) **grammar/validity masking** (AlphaGen RPN masks, AlphaCFG α-Syn/α-Sem), which maps directly onto a typed IR; (b) **pool-marginal reward**, which on BRAIN is roughly "passes self-correlation and adds to the submitted set"; (c) **structural novelty bonuses** (AlphaSAGE); (d) **surrogate-guided generation** (AlphaForge). Training RL policies against a **local proxy backtester** and spending BRAIN simulations only on the finalists is a plausible adaptation, but no paper was found that validates it on BRAIN.
- AlphaGen's own observation, that single-IC optimization overfits, is direct evidence for scoring candidates against the existing portfolio rather than in isolation.

### Gaps
- No numerical IC/RankIC tables were retrievable for AlphaGen, RiskMiner, AlphaForge, AlphaQCM, AlphaSAGE or AlphaCFG. Exact train/valid/test periods were also not retrieved.
- Per-method compute cost (GPU-hours, number of evaluated expressions) was not retrievable.
- AlphaForge code location was not confirmed. AlphaQCM code was not confirmed.

---

## 3. LLM-based alpha mining (Alpha-GPT through the 2026 wave): validity, hallucination, diversity, decay

### Takeaway
The LLM methods differ along five axes:
1. **Human-in-the-loop vs autonomous** (Alpha-GPT vs QuantAgent, RD-Agent(Q), Chain-of-Alpha).
2. **Search structure**: linear refinement, MCTS (Alpha Jungle), trajectory evolution (QuantaAlpha, CogAlpha), or graph/memory search (CosmosAlpha, FactorMiner, AlphaMemo).
3. **Regularization** against crowding/decay: AST-originality, complexity and hypothesis-alignment in AlphaAgent; frequent-subtree avoidance in Alpha Jungle.
4. **Representation**: formula DSL vs Python code.
5. **2026 shift** toward post-training the LLM itself (AlphaPilot with GRPO, AlphaDiverse, AlphaLedger).

The only LLM system with a reported **WorldQuant** outcome is Alpha-GPT (top-10 of over 41,000 teams in IQC 2024, self-reported). The best-documented decay result is AlphaAgent's (CSI500 and S&P500, 2021–2024). Measured invalid-expression rates are rarely reported. Alpha-GPT reported about 4 in 10 correct per round, and AlphaBench (ICLR 2026) finds LLMs are reliable "translators" (high validity) but poor at *evaluating* factors.

### Cited Findings
**Human-AI and early agents**
- **Alpha-GPT (Wang, Yuan et al.; arXiv 2308.00016; EMNLP 2025 demos).** The LLM acts as a mediator between quant researchers and alpha search, using "domain knowledge compilation and decompilation" (AlphaBot). It reports results "comparable to those of top-performing human participants, ranking among top-10 over 41000 teams worldwide" in the **WorldQuant International Quant Championship 2024**. Self-reported. Grade B. — [ACL Anthology 2025.emnlp-demos.14](https://aclanthology.org/2025.emnlp-demos.14); [arXiv 2308.00016](https://arxiv.org/html/2308.00016v2)
- **Alpha-GPT validity:** "only about 4 of 10 generated alphas per round were correct". It added a correction loop that re-prompts for failed alphas. Validation is an **AST parse for syntax, then evaluation on mock data** to catch runtime exceptions. — [Alpha-GPT PDF (via search summary)](https://arxiv.org/pdf/2308.00016)
- **Alpha-GPT 2.0 (arXiv 2402.09746).** A multi-agent, human-in-the-loop, "full-pipeline" extension. No experimental numbers were retrieved. — [arXiv 2402.09746](https://arxiv.org/pdf/2402.09746.pdf)
- **QuantAgent (Wang, Yuan, Ni, Guo; arXiv 2402.03755, Feb 2024).** Two-loop self-improvement. In the inner loop the agent refines answers against a knowledge base. In the outer loop the answers are tested "in real scenarios" and the results are written back. Each signal is stored with its implementation, trading idea, performance metrics and expert reviews. Claimed "provably efficient under certain assumptions". Grade C. — [arXiv 2402.03755](https://www.arxiv.org/abs/2402.03755)
- **FAMA (ACL 2024 Findings).** **Cross-Sample Selection (CSS)** fights LLM homogeneity by putting diverse factors in context. **Chain-of-Experience (CoE)** learns from past mining successes. It depends on pre-existing alphas for in-context learning. Grade B. — [ACL 2024 findings.233](https://aclanthology.org/2024.findings-acl.233.pdf)
- **Chain-of-Alpha (Cao et al.; arXiv 2508.06312, Aug 2025).** Dual-chain design. A **Factor Generation Chain** gives diversity "the highest priority", and failed factors go into a **deprecated pool used as negative examples**. A **Factor Optimization Chain** refines using backtest feedback. Ablations: removing either chain degrades most metrics. It positions itself against FAMA as from-scratch. Results are on A-share benchmarks [A-share]. Grade C. — [arXiv 2508.06312](https://arxiv.org/abs/2508.06312v2)

**Regularized / agentic (2025)**
- **AlphaAgent (Tang et al.; arXiv 2502.16789; KDD 2025; code RndmVariableQ/AlphaAgent).** Three regularizers:
  - (i) **Originality**: AST-similarity against the existing alpha zoo.
  - (ii) **Hypothesis–factor alignment**: LLM-judged semantic consistency.
  - (iii) **Complexity control**.

  Results on **CSI 500 and S&P 500, Jan 2021 to Dec 2024, after transaction costs**: **11.0% annualized excess return (IR = 1.5) on CSI 500** and **8.74% (IR = 1.05) on S&P 500**. It reports an "81% higher effective factor ratio (hit ratio)" with "30% fewer tokens". AlphaAgent IC stayed about flat near 0.02 over 2020–2024, while Alpha158/GP/RSI decayed from 0.022–0.036 to near zero. It frames a tension between executable code and semantic consistency with the hypothesis. Grade A/B. — [arXiv 2502.16789v2](https://arxiv.org/html/2502.16789v2); [alphaxiv](https://alphaxiv.org/abs/2502.16789v2); [GitHub](https://github.com/RndmVariableQ/AlphaAgent)
- **R&D-Agent(Q) (Li, Yang, Yang, Xu, Wang, Liu, Bian; arXiv 2505.15155; NeurIPS 2025 Datasets & Benchmarks; code microsoft/RD-Agent).** A Research stage writes hypotheses and goal-aligned prompts. A Development stage generates and runs code. Factors and models are optimized jointly. It reports "up to 2× higher annualized returns than classical factor libraries while using 70% fewer factors" and beats deep time-series models "on real markets". Grade A. — [NeurIPS 2025 poster](https://neurips.cc/virtual/2025/poster/121804); [arXiv 2505.15155](https://www.arxiv.org/abs/2505.15155); [Microsoft Research](https://www.microsoft.com/en-us/research/?p=1153361)
- **"Navigating the Alpha Jungle" (Shi, Duan, Li, Tsinghua; arXiv 2505.11122; AAAI 2026, 40(2):997–1005).** **LLM + MCTS**: select by UCT, expand by having the LLM refine an alpha, then backtest the new node. Guidance comes from "rich, quantitative, and domain-specific" backtest feedback. **Frequent subtree avoidance** fights formula homogenization. Alphas with IC > 0.02 go into an effective-alpha repository. Five stock datasets, primary focus CSI300 [mostly A-share]. Grade A/B. — [AAAI](https://ojs.aaai.org/index.php/AAAI/article/view/37069); [arXiv 2505.11122](https://arxiv.org/html/2505.11122v3)
- **CogAlpha, "Cognitive Alpha Mining via LLM-Driven Code-Based Evolution" (arXiv 2511.18850; ACL 2026 long).** FunSearch/AlphaEvolve-style: **code-level alpha representation**, iterative refine, mutate and recombine via multi-stage prompts and financial feedback, a "seven-level agent hierarchy" and a multi-agent quality checker. It claims stronger predictive performance, stability and interpretability. Grade B. — [ACL 2026.acl-long.538](https://aclanthology.org/2026.acl-long.538/); [arXiv 2511.18850](https://arxiv.org/abs/2511.18850)
- AlphaEvolve/FunSearch background: an evolutionary procedure where LLMs generate programs maximizing a scalar fitness function. FunSearch is the predecessor. A TreEvo alpha-mining paper contrasts code-only evolution (FunSearch) with thought-plus-code approaches. — [arXiv 2602.10324](https://arxiv.org/pdf/2602.10324); [arXiv 2508.16334](https://arxiv.org/html/2508.16334v1)
- **Hybrid with LLM assistance (Frontiers of Computer Science, 2025).** "A hybrid approach to formulaic alpha discovery with large language model assistance." Title and venue only. — [FCS](https://journal.hep.com.cn/fcs/EN/1159676948312023295)
- **Hubble (arXiv 2604.09601, 2026)** lists failure modes of naive LLM formula mining: **semantically invalid expressions, unsafe execution, and template rediscovery**. Its fix is a **restricted operator language with an AST sandbox**. — [arXiv 2604.09601](https://arxiv.org/html/2604.09601)
- **ACL 2026 Findings (2026.findings-acl.138)** argues that execution success is not enough. It proposes multi-layer evaluation (**syntax, causality safety / look-ahead, functional correctness**), because some expressions run but contain look-ahead bias or wrong stateful logic. — [ACL 2026 findings.138](https://aclanthology.org/2026.findings-acl.138.pdf)

**2026 wave (leads; mostly titles or one-line descriptions from search)**
- **QuantaAlpha (arXiv 2602.07085, Feb 2026).** Each end-to-end mining run is a **trajectory**, with trajectory-level mutation and crossover. It enforces hypothesis–expression–code consistency and constrains complexity and redundancy to limit crowding. Grade C. — [arXiv 2602.07085](https://arxiv.org/html/2602.07085v1)
- **FactorMiner (arXiv 2602.14670).** A modular **skill architecture** (financial evaluation packaged as tools) plus an **Experience Memory** that distills successes and **failure constraints**. Loop: retrieve, generate, evaluate, distill. It claims low redundancy as the library grows. Grade C. — [arXiv 2602.14670](https://arxiv.org/html/2602.14670v1)
- **CosmosAlpha (arXiv 2611.04555).** Iterative expansion over a pool-level **multi-relational graph** (generation lineage, expression structure, factor correlation) with Pareto-guided exploration. — [arXiv 2611.04555](https://arxiv.org/html/2611.04555)
- **AlphaPilot (arXiv 2610.15488).** RL-trained **multi-turn tool-using LLM agents**. Its policy is conditioned on daily natural-language **regime descriptions** and trained with **GRPO**. — [arXiv 2610.15488](https://arxiv.org/html/2610.15488)
- **AlphaSchema** (2607.26642, trading-semantics space); **AlphaMemo** (2606.20625, structured search-process memory); **AlphaDiverse** (2609.29014, post-training local agents for diverse exploration); **AlphaLedger** (2610.23744, portfolio-grounded on-policy distillation, regime-aware); **XALPHA** (2607.08332, memory-driven hypothesis-to-code); **AQuA** (2608.12841, recursively self-improving quant research agents); **Alpha-R1** (2512.23515, alpha screening with LLM reasoning via RL). — [AlphaSchema](https://arxiv.org/pdf/2607.26642); [AlphaDiverse](https://arxiv.org/pdf/2609.29014); [AlphaLedger](https://arxiv.org/pdf/2610.23744); [XALPHA](https://www.alphaxiv.org/abs/2607.08332); [AQuA](https://arxiv.org/pdf/2608.12841); [Alpha-R1](https://arxiv.org/html/2512.23515v1); AlphaMemo and others named in [search listing via CosmosAlpha/AlphaPilot refs](https://arxiv.org/pdf/2611.04555)

**BRAIN-specific practice (non-peer-reviewed)**
- **zl3311/alpha-mining (2026)** is an LLM-agent pipeline that discovered, backtested and submitted formulaic alphas on WorldQuant BRAIN, with a published research log. It needs a BRAIN account, and BRAIN's "~85,000 data fields are not redistributable". Grade D. — [GitHub zl3311/alpha-mining](https://github.com/zl3311/alpha-mining)
- **AlphaSpire** is an agent tool that uses the WorldQuant backtesting API. Its backtest parameters are edited in code. Grade D. — [GitHub AlphaSpire](https://github.com/angelfreedomv/AlphaSpire)
- The algoplexity design doc proposes R&D-Agent(Q)-style agents that learn BRAIN Fast Expressions through the Python API (`ace_lib` wrapper). Design only. Grade D. — [algoplexity solution](https://algoplexity.github.io/cybernetic-intelligence/Brain/solution.html)
- Other: "Automate Strategy Finding with LLM in Quant Investment" (arXiv 2409.06289). — [arXiv 2409.06289](https://arxiv.org/html/2409.06289v1)

### Inferences
- **Validity:** grammar/IR validation (parse, type-check, mock-data execution) is mandatory before any remote simulation. Alpha-GPT's roughly 40% per-round correctness without a constrained IR implies that **unconstrained LLM output would waste more than half of a BRAIN budget** unless it is checked locally first. With ~85k fields on BRAIN (per the alpha-mining README), hallucinated field names are the most likely failure. A field/operator registry injected into the prompt, plus constrained decoding or a post-hoc type checker, is the standard mitigation (Hubble, AlphaCFG α-Sem).
- **Diversity:** every successful LLM system adds an explicit anti-homogenization mechanism: AST-originality (AlphaAgent), frequent-subtree avoidance (Alpha Jungle), CSS (FAMA), a deprecated-pool of negatives (Chain-of-Alpha), correlation-graph expansion (CosmosAlpha), or failure-constraint memory (FactorMiner). Plain LLM sampling collapses to similar templates.
- **Decay:** the only quantified evidence that regularized LLM mining resists decay better than GP comes from AlphaAgent, comparing within its own setup. It is one paper, an author-run comparison, and a 2021–2024 window.
- **Representation:** formula-DSL methods (Alpha Jungle, AlphaAgent) map onto BRAIN Fast Expressions. Code-based methods (CogAlpha, RD-Agent) do not, unless the code is restricted to an operator subset that compiles to the BRAIN DSL.

### Gaps
- No retrieved paper reports a systematic **hallucinated-field / hallucinated-operator rate** by model. AlphaBench is the most likely source (see Q8) but its tables were not retrieved.
- Numerical results for Alpha Jungle, Chain-of-Alpha, CogAlpha, QuantaAlpha, FactorMiner and all 2026 leads were not retrieved.
- LLM model versions, token cost and number of backtests per run were not retrieved for any paper except AlphaAgent's relative "30% fewer tokens".
- Alpha-GPT's IQC result is self-reported, and the competition setup (which round, which metric) was not verified.

---

## 4. Budget allocation and parameter search: BO, bandits, surrogates, multi-objective

### Takeaway
No retrieved paper combines BO, bandits and surrogates in a formulaic-alpha pipeline under a remote-simulation budget. The closest published pieces are AlphaForge's surrogate-guided generator, GoAnt's fixed-budget island orchestrator, AlphaEval's backtest-free multi-dimensional scorer (KDD 2026, "highly consistent with precision backtesting"), and Pareto-guided exploration (CosmosAlpha, AlphaPareto). The 2026 EC survey names learned evaluators, proxy fitness, BO and multi-fidelity scheduling as the remedies for expensive evaluation, and names surrogate bias as the main risk.

### Cited Findings
- **AlphaForge's surrogate:** it "utilizes a surrogate model to learn the distribution of alpha factor scores. The generative model is trained to maximize the output of the surrogate model." — [arXiv 2406.18394](https://arxiv.org/html/2406.18394v5)
- **AlphaEval (arXiv 2508.13174; KDD 2026, Jeju, 9–13 Aug 2026).** A **backtest-free** evaluator over five dimensions: **predictive power, stability, robustness to market perturbations, financial logic, diversity**. It reports scores "highly consistent with precision backtesting outcomes" with "significantly faster evaluation", and better alpha selection than IC-only filtering. Grade B. — [arXiv 2508.13174](https://arxiv.org/html/2508.13174v1)
- **2026 EC survey:** learned evaluators, proxy fitness, Bayesian optimization and **multi-fidelity scheduling** address evaluation cost. The main risk is **surrogate bias**. — [arXiv 2608.01789](https://arxiv.org/pdf/2608.01789)
- **GoAnt:** budget-constrained QD with an orchestrator allocating evaluation budget across generator islands. This is effectively a portfolio/bandit allocation over generators. — [arXiv 2609.08719](https://arxiv.org/pdf/2609.08719)
- Pareto/multi-objective in alpha mining: **CosmosAlpha** ("Pareto-guided exploration") and **AlphaPareto** ("LLM-guided multi-objective RL"). — [CosmosAlpha](https://arxiv.org/html/2611.04555); [AlphaPareto](https://arxiv.org/pdf/2609.34188)
- General surrogate-modelling practice: build an initial surrogate from a limited budget of expensive evaluations, then spend the rest only on designs predicted to be good. — [Wikipedia: Surrogate model](https://en.wikipedia.org/wiki/Surrogate_model)

### Inferences
- In a BRAIN engine, structure and parameters split naturally. The LLM or grammar chooses **structure** (operator tree, fields). BO (e.g., Optuna TPE) tunes **integer lookbacks, decay, truncation and neutralization** on a cheap local proxy first, then a handful of BRAIN calls confirm. Parameter sweeps are where overfitting concentrates, so each BO trial must count toward the multiple-testing budget (see Q6).
- **Thompson sampling / UCB over "arms"** = (template family × dataset category × universe/neutralization). The reward is "simulation passed BRAIN checks and is below the self-correlation threshold". This is the cheapest high-leverage addition for a rate-limited API. GoAnt's orchestrator is the closest published analogue.
- A **surrogate pre-screen** is supported in spirit by AlphaForge and AlphaEval. Two cautions: the survey's surrogate-bias warning, and AlphaBench's finding that **LLMs are poor at evaluating factors**. So the pre-screen should be a learned model on (IR features → BRAIN metrics) or a local-data proxy, **not** an LLM judge.
- Multi-objective selection (NSGA-II-style non-dominated sorting over Sharpe, turnover, fitness, self-correlation, complexity) fits BRAIN's multi-criteria submission checks better than any scalar reward.

### Gaps
- No primary source was retrieved for Optuna, BoTorch, pymoo/NSGA-II/III, or Thompson sampling applied **specifically** to alpha lookback/decay tuning. The general-library references below are from background knowledge and were not fetched:
  - Optuna (Akiba et al., KDD 2019, arXiv 1907.10902)
  - BoTorch (Balandat et al., NeurIPS 2020, arXiv 1910.06403)
  - pymoo (Blank & Deb, IEEE Access 2020, arXiv 2002.04504)
  - NSGA-II (Deb et al., IEEE TEC 2002)
- No paper was found that reports the **accuracy of a learned surrogate in predicting WorldQuant BRAIN metrics**.

---

## 5. Typed expression IR: signatures, type checking, canonicalization, hashing, near-duplicate detection

### Takeaway
The alpha-mining papers converge on **AST-level representations**:
- grammar-constrained generation (AlphaGen RPN masks, AlphaCFG CFG with α-Syn/α-Sem)
- AST similarity for originality (AlphaAgent)
- frequent-subtree statistics for diversity (Alpha Jungle)
- graph neural encoders over ASTs (AlphaSAGE R-GCN)
- restricted operator languages with AST sandboxes (Hubble)

Strongly-typed GP (Montana 1995) is the formal basis for typed operator signatures. Equality saturation (e-graphs) for canonicalization was **not found in any alpha paper**. It is a design opportunity, not a documented practice.

### Cited Findings
- STGP enforces that functions get arguments of the right data types, supports generic functions and types, and adds run-time error trapping. — [GP Bibliography](https://gpbib.cs.ucl.ac.uk/gp-html/montana_stgpEC.html)
- AlphaCFG: CFG **α-Syn** (syntactic validity) vs **α-Sem** (financial-semantic validity). Better grammar design gives faster convergence and better factors. — [arXiv 2601.22119](https://arxiv.org/html/2601.22119v1)
- AlphaAgent's originality regularizer is an **AST-based similarity measure against existing alphas**, combined with complexity control. — [arXiv 2502.16789](https://arxiv.org/html/2502.16789v2)
- Alpha Jungle: a **frequent subtree avoidance** mechanism to "prevent formulaic homogenization". — [arXiv 2505.11122](https://arxiv.org/html/2505.11122v3)
- AlphaSAGE: an **R-GCN over the alpha AST**, with structural-integrity and novelty rewards. — [ICLR 2026](https://iclr.cc/virtual/2026/poster/10006456)
- CosmosAlpha: a graph linking **lineage, expression structure and factor correlation**. This combines structural and behavioral similarity. — [arXiv 2611.04555](https://arxiv.org/html/2611.04555)
- Alpha-GPT validation: AST parse, then mock-data execution. — [arXiv 2308.00016](https://arxiv.org/pdf/2308.00016)
- Hubble: restricted operator language plus AST sandbox. ACL 2026 Findings: add **causality-safety (look-ahead) checks** beyond syntax. — [Hubble](https://arxiv.org/html/2604.09601); [ACL 2026 findings.138](https://aclanthology.org/2026.findings-acl.138.pdf)
- General: grammar-constrained decoding is a standard mitigation for syntax violations in LLM code generation. — [arXiv 2504.20799](https://arxiv.org/pdf/2504.20799)

### Inferences
Recommended IR design for BRAIN, a synthesis rather than a published system:
- **Types:** `Matrix` (date×instrument), `Vector` (event-type fields), `Group` (industry, sector, etc.), `Scalar`, plus integer `Window` and `Decay` literals with declared ranges. Operator signatures look like `ts_mean(Matrix, Window) -> Matrix` and `group_neutralize(Matrix, Group) -> Matrix`. Vector fields must pass through a `vec_*` reducer before use as `Matrix`. This is exactly STGP's type constraint, and it removes the most common BRAIN simulation error class.
- **Canonicalization:** sort commutative arguments; fold constants; normalize `a - b` vs `a + (-1*b)`; collapse idempotent wrappers (`rank(rank(x))` → `rank(x)`, sign/scale invariances). Then compute a **structural hash** (Merkle hash over the canonical AST) for exact duplicates, and a **parameter-stripped hash** (windows replaced by placeholders) for "same skeleton, different lookback" families. The second hash is the unit that BO tunes and that a bandit treats as an arm.
- **Near-duplicates:** do two tiers. (1) Structural: subtree-set Jaccard, as in Alpha Jungle and AlphaAgent AST similarity, or tree edit distance. (2) **Behavioral:** correlation of local proxy alpha values, or BRAIN's own self-correlation once simulated. Behavioral similarity is what BRAIN's submission checks enforce, so structural similarity should only be a cheap pre-filter.
- **Complexity:** node count, depth, number of distinct fields, number of free parameters. These are AlphaAgent's complexity dimensions as summarized; the exact definitions were not verified.
- **Semantic tags** (e.g., momentum/reversal/value/quality/sentiment, field-category, horizon) support QD descriptor axes and hypothesis alignment.
- e-graphs/equality saturation (the `egg` library) would let the engine detect algebraically equivalent alphas beyond simple rewrite rules. No alpha paper reports doing this.

### Gaps
- No alpha-mining paper was found using **e-graphs, tree-sitter, Lark or parsimonious**. Those tool recommendations come from general software-engineering knowledge and were not verified this session. Background reference, not fetched: egg (Willsey et al., POPL 2021, arXiv 2004.03082).
- **Repo licenses could not be verified** (GitHub API blocked). Background recollection, which must be checked before relying on it:
  - MIT: Qlib, RD-Agent, Optuna, BoTorch, egg, Lark
  - BSD-3: gplearn
  - Apache-2.0: PySR, pymoo
  - LGPL-3.0: DEAP
  - Unknown: RL-MLDM/alphagen, RndmVariableQ/AlphaAgent, AlphaCFG
- Exact definitions of AlphaAgent's AST similarity and complexity metrics were not retrieved.

---

## 6. Hypothesis-driven vs blind search: does economic rationale improve out-of-sample robustness?

### Takeaway
The evidence that hypothesis-first generation improves OOS robustness is **thin but directionally positive**. It rests mainly on AlphaAgent: a hypothesis-alignment regularizer plus originality and complexity constraints, with flat IC over 2021–2024 where GP and Alpha158 factors decayed to about zero. That is one study, comparing within its own setup. The finance-econometrics prior (Harvey, Liu & Zhu 2016) strongly supports **multiple-testing-adjusted hurdles (t > 3.0)** for any data-mined factor, whether or not a hypothesis was stated.

### Cited Findings
- **Harvey, Liu & Zhu (2016), "…and the Cross-Section of Expected Returns", RFS 29(1):5–68 (NBER w20592).** Given extensive data mining, "a newly discovered factor needs to clear a much higher hurdle, with a t-ratio greater than 3.0". Their framework allows for correlated tests and missing data, and they conclude most claimed findings in financial economics are likely false. A later Harvey and Sancetta NBER paper reaffirms a cutoff of at least 3.0. — [NBER w20592](https://nber.org/papers/w20592); [SSRN 2513152](https://papers.ssrn.com/abstract=2513152); [NBER w34898](https://www.nber.org/system/files/working_papers/w34898/w34898.pdf)
- AlphaAgent: **hypothesis–factor alignment** via LLM-judged semantic consistency, plus originality and complexity regularization. Reported result: AlphaAgent IC about flat near 0.02 from 2020 to 2024, while GP, Alpha158 and RSI decayed to near zero. Also a +81% hit ratio. — [arXiv 2502.16789v2](https://arxiv.org/html/2502.16789v2)
- R&D-Agent(Q) uses an explicit hypothesis-generating Research stage. It reports 2× annualized return with 70% fewer factors versus classical libraries. — [NeurIPS 2025](https://neurips.cc/virtual/2025/poster/121804)
- QuantEvolve combines hypothesis-driven generation with QD. QuantaAlpha enforces **hypothesis–expression–code consistency** to limit crowding. — [QuantEvolve](https://arxiv.org/html/2510.18569v1); [QuantaAlpha](https://arxiv.org/html/2602.07085v1)
- Chain-of-Alpha (blind, data-only, diversity-first) also reports beating baselines on A-share. So **no paper isolates "hypothesis vs no hypothesis" as a single controlled ablation** in the results retrieved. — [arXiv 2508.06312](https://arxiv.org/abs/2508.06312v2)
- AlphaEval scores **"financial logic"** as one of five quality dimensions, which treats rationale as a measurable property. — [arXiv 2508.13174](https://arxiv.org/html/2508.13174v1)

### Inferences
- A hypothesis does two separate things. (a) It acts as a **prior** that cuts the effective number of tests, which is good for Harvey-style multiple-testing accounting. (b) It gives a **semantic tag** for diversity and decay monitoring. Neither benefit is cleanly isolated in the literature. AlphaAgent's result bundles hypothesis alignment with originality and complexity regularization.
- For BRAIN: keep a ledger of **every** simulation (including BO trials) per hypothesis family. Apply a deflated or multiple-testing-adjusted Sharpe/t hurdle per family, not per final expression. This follows Harvey-Liu-Zhu's logic; it is not a published BRAIN protocol.

### Gaps
- No controlled ablation of "hypothesis-first vs blind" with matched budgets was found.
- AlphaAgent's ablation table (each regularizer removed) was not retrieved.

---

## 7. How to combine: published hybrid architectures and a proposed composition

### Takeaway
Published systems combine **two or three** of the components, never all of the listed ones:
- LLM + MCTS (Alpha Jungle)
- grammar + MCTS + neural nets (AlphaCFG)
- LLM + regularized agent loop (AlphaAgent)
- LLM + evolution (CogAlpha, QuantaAlpha)
- LLM + QD (QuantEvolve, GoAnt, QuantEvolver)
- surrogate + generator (AlphaForge)
- LLM + memory (FactorMiner, AlphaMemo, XALPHA)
- LLM + multi-objective RL (AlphaPareto)

**No published architecture** was found that integrates LLM hypotheses, a grammar-constrained typed generator, BO parameter tuning, bandit budget allocation, a QD archive and a surrogate pre-screen, or that is evaluated on WorldQuant BRAIN.

### Cited Findings
- LLM + MCTS + backtest feedback + frequent-subtree avoidance + IC > 0.02 repository. — [Alpha Jungle](https://arxiv.org/html/2505.11122v3)
- CFG grammar + MCTS + policy/value networks. — [AlphaCFG](https://arxiv.org/html/2601.22119v1)
- Fixed-budget QD + orchestrator over generator islands. — [GoAnt](https://arxiv.org/pdf/2609.08719)
- Surrogate-guided generator + dynamic combination. — [AlphaForge](https://arxiv.org/html/2406.18394v5)
- Skill tools + experience memory with failure constraints. — [FactorMiner](https://arxiv.org/html/2602.14670v1)
- Research (hypothesis) / Development (code) two-stage multi-agent loop. — [RD-Agent(Q)](https://www.arxiv.org/abs/2505.15155)
- Diversity-Complementarity reward. — [QuantEvolver](https://arxiv.org/pdf/2605.15412)
- Multi-relational graph + Pareto exploration. — [CosmosAlpha](https://arxiv.org/html/2611.04555)

### Inferences
**Comparative suitability for an expensive, rate-limited remote backtest (BRAIN).** Grades are evidence grades as defined above. "BRAIN fit" is this researcher's judgment.

| Technique (exemplar) | Evals needed | Invalid-expr risk | Diversity mechanism | Main failure mode | Evidence | BRAIN fit |
|---|---|---|---|---|---|---|
| Vanilla GP (gplearn-style) | Very high | Low if typed (STGP) | None by default; PCA-QD in AutoAlpha | Inefficiency, homogenization, decay | B (AutoAlpha) | Poor as outer loop; good as local operator library |
| RL token-generation (AlphaGen, AlphaQCM, AlphaSAGE) | Very high (local IC) | Low (masks) | Pool reward, novelty bonus, GFlowNet | Overfit to train IC, reward sparsity | A | Poor directly; train on local proxy |
| Grammar + MCTS (AlphaCFG, RiskMiner) | High | Very low (α-Sem) | Tree exploration | Search cost | B/C | Medium with proxy evaluation |
| LLM + MCTS (Alpha Jungle) | Moderate (each node is one backtest) | Medium | Frequent-subtree avoidance | LLM cost, homogenization | A/B | Good: one node maps to one BRAIN sim |
| Regularized LLM agent (AlphaAgent) | Low to moderate | Medium | AST originality | Judge bias, unverified elsewhere | A/B | Good |
| LLM evolution / trajectories (CogAlpha, QuantaAlpha) | Moderate | Medium (code) | Mutation/crossover | Code may not compile to DSL | B/C | Medium; restrict to DSL |
| QD archives (GoAnt, QuantEvolve) | Budget-fixed | Depends on generator | Archive cells | Descriptor design | C | Good; explicitly budgeted |
| Surrogate pre-screen (AlphaForge, AlphaEval) | Cuts remote evals | n/a | n/a | Surrogate bias | A/B | High leverage |
| BO on params (Optuna/BoTorch) | Low per skeleton | None | None | Parameter overfitting | No alpha-specific source | Good on local proxy, then confirm |
| Bandits over templates/datasets | n/a (allocator) | n/a | Implicit | Non-stationarity | Only GoAnt-like | High leverage |

**Proposed composition**, a synthesis that is not published as a whole:
1. **LLM Researcher** proposes a hypothesis, tags and field-category hints, and a sketch with typed holes (AlphaAgent / RD-Agent Research stage).
2. **Grammar-constrained typed generator** fills the holes from a field/operator registry. It works under STGP or AlphaCFG α-Sem rules, with constrained decoding or a post-hoc type checker.
3. **Canonicalize, hash and dedupe** against the archive, structurally and then behaviorally (AlphaAgent AST originality, Alpha Jungle subtree avoidance).
4. **Local proxy and surrogate pre-screen** (AlphaForge/AlphaEval-style) ranks candidates.
5. **BO** tunes windows and decay per skeleton on the proxy.
6. A **bandit** allocates the BRAIN simulation quota across arms (template × dataset × settings), as in the GoAnt orchestrator.
7. **BRAIN simulation** produces results that go to a **QD archive** (descriptor cells; MAP-Elites/GoAnt) and to **experience memory**: successes, plus failure constraints as negatives (FactorMiner, Chain-of-Alpha deprecated pool).
8. **Multi-objective selection** (Pareto over Sharpe/fitness/turnover/self-correlation/complexity) picks submissions, with a multiple-testing hurdle per hypothesis family (Harvey-Liu-Zhu).

### Gaps
- No published evidence on how these components interact under a fixed remote budget, for example whether bandit allocation plus a surrogate beats LLM-MCTS alone. This would need an internal ablation.

---

## 8. Benchmarking methodology: what papers use, and a fair fixed-budget protocol

### Takeaway
Papers almost uniformly report **IC, RankIC, ICIR/RankICIR** plus portfolio metrics (**annualized return / excess return, IR or Sharpe, MDD**), usually via a Qlib top-k/drop strategy on **CSI300/CSI500** [A-share/Qlib]. Since 2025, some add S&P 500. Baselines are GP, AlphaGen/PPO, sometimes AlphaForge/AlphaQCM, LLM prompting baselines (CoT, ToT, FAMA) and ML baselines (MLP, LightGBM, XGBoost). **Few papers equalize the evaluation budget across methods.** AlphaBench (ICLR 2026) and AlphaEval (KDD 2026) are the first dedicated benchmark and evaluation frameworks. AutoAlphaBench and AlphaForgeBench (2026) add OOS-survival and end-to-end-strategy angles.

### Cited Findings
- AlphaGen compares PPO, GP, MLP, LightGBM and XGBoost on CSI300/CSI500 using IC and RankIC. — [arXiv 2306.12964](https://arxiv.org/pdf/2306.12964)
- Alpha Jungle uses IC as the core measure, plus RankIC, annual return and Sharpe, on five datasets with primary focus on CSI300. — [arXiv 2505.11122](https://arxiv.org/html/2505.11122v3)
- AlphaAgent reports annualized excess return and IR after transaction costs on CSI500 and S&P500 for 2021–2024, plus hit ratio and token usage. — [arXiv 2502.16789v2](https://arxiv.org/html/2502.16789v2)
- **AlphaBench (Luo et al.; ICLR 2026; site alphabench.cc).** Called "the first systematic benchmark for evaluating LLMs in FAFM". Tasks:
  - **factor generation**, split into Text2Alpha (concept to formula) and Directional Mining (diverse factors within a theme)
  - **factor evaluation**
  - **factor searching**

  Findings: LLMs are "reliable translators" for generation with **high validity**, but "nearly all LLMs perform poorly on the evaluation task", with persistent challenges in robustness, search efficiency and practical usability. Models tested: Gemini, GPT, DeepSeek, LLaMA 3.1, Qwen. Grade A/B. — [ICLR 2026 poster](https://iclr.cc/virtual/2026/poster/10008434); [CityU record](https://scholars.cityu.edu.hk/en/publications/alphabench-benchmarking-large-language-models-in-formulaic-alpha-/); [besthub review](https://besthub.dev/articles/paper-review-alphabench-benchmarking-llms-for-formalized-alpha-factor-mining-3e36285da3d0)
- **AlphaEval (KDD 2026):** five dimensions (predictive power, stability, robustness to perturbations, financial logic, diversity). It critiques correlation-only metrics, and its scores track backtests closely. — [arXiv 2508.13174](https://arxiv.org/html/2508.13174v1)
- **AutoAlphaBench (arXiv 2611.37610)**, "Can an Agent Find Alpha that Survives the Future?", and **AlphaForgeBench (arXiv 2602.18481)**, end-to-end LLM trading-strategy design. Both are separate 2026 benchmarks, seen as titles only. — [AutoAlphaBench](https://arxiv.org/pdf/2611.37610); [AlphaForgeBench](https://arxiv.org/pdf/2602.18481)
- The ACL 2026 Findings paper argues for multi-layer correctness evaluation (syntax, causality/look-ahead, functional correctness) beyond execution success. — [ACL 2026 findings.138](https://aclanthology.org/2026.findings-acl.138.pdf)
- The 2026 EC survey proposes an "autonomy-oriented evaluation protocol" and discusses benchmarks, reporting and factor governance. — [arXiv 2608.01789](https://arxiv.org/pdf/2608.01789)

### Inferences
**Fair fixed-budget protocol for comparing generators on BRAIN-like evaluation.** This is a synthesis drawing on the gaps noted above.
1. **Fix the budget in remote simulations**, not in wall-clock time or LLM calls. Report LLM tokens and local-proxy compute separately. Count every simulation, including BO trials and failed or invalid ones.
2. **Report anytime curves:** cumulative number of *submittable* alphas (all BRAIN checks pass and self-correlation is below threshold) against simulations used. Report the area under that curve, not just the final count.
3. **Validity funnel:** parse rate, then type-check rate, then local-execution rate, then BRAIN simulation-error rate. This captures hallucinated fields and operators. AlphaBench shows validity is high for translation tasks, but this must be measured with BRAIN's field set.
4. **Quality:** IS Sharpe/fitness/turnover alongside IC/RankIC/ICIR where available. Most importantly, **OOS/semi-OOS decay**: the metric drop from IS to the later holdout, following AlphaAgent's IC-over-time framing and the AutoAlphaBench "survives the future" framing.
5. **Diversity:** pairwise PnL/self-correlation distribution of accepted alphas, QD archive coverage, structural novelty (unique canonical skeletons, subtree-set entropy), and marginal contribution to the combined pool (AlphaGen's synergy framing).
6. **Multiple-testing accounting:** a deflated or t > 3.0-style hurdle using the total number of trials per method (Harvey-Liu-Zhu).
7. **Baselines at equal budget:** random typed-grammar sampling (a crucial and often-missing baseline), typed GP, a plain LLM prompting loop, LLM + regularization (AlphaAgent-style), and LLM + MCTS (Alpha Jungle-style). Use at least 3–5 seeds and report variance.
8. **Leakage hygiene:** the LLM may have seen published alphas (e.g., Alpha101). Report rediscovery rate against known alpha libraries ("template rediscovery" is a named failure mode in Hubble).

### Gaps
- None of the retrieved papers explicitly equalizes simulation budgets across baselines. This could not be verified without full texts.
- AlphaBench's quantitative validity numbers per model, and the AutoAlphaBench protocol details, were not retrieved.
- No public benchmark on WorldQuant BRAIN exists, and BRAIN data fields are not redistributable per the alpha-mining README ([GitHub](https://github.com/zl3311/alpha-mining)). Results are therefore inherently hard to reproduce outside an account holder's environment.
