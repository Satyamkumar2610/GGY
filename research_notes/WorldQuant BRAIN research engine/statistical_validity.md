# Statistical Validity, Multiple-Testing Control and Backtest-Overfitting Prevention for an Autonomous WorldQuant BRAIN Alpha Search Engine

> Research-method note: in this session the network sandbox blocked SSRN, Wikipedia, davidhbailey.com and most publisher hosts. Only web search and github.com were reachable. Formulas below are transcribed from the primary papers (linked by SSRN ID or DOI) from the researcher's knowledge of those papers. They were checked for internal consistency: a Monte Carlo check of the expected-maximum formula reproduced it (closed form 3.255 vs simulated 3.24 for N=1000), and the MinBTL formula reproduces the paper's well-known "45 trials / 5 years" example. They were **not** re-read from the PDFs in this session. Anything marked "(verify)" should be checked against the PDF before it is hard-coded. Numeric tables marked "computed" were produced locally with Python's `statistics.NormalDist`.

Notation used throughout:
- r_t is the daily alpha return, taken from the BRAIN daily PnL divided by a constant book size. Sharpe is scale-invariant, so the constant does not matter.
- T is the number of daily observations.
- SR̂ is the **non-annualised** (per-period) Sharpe estimate.
- γ3 is skewness and γ4 is **raw** kurtosis (a normal distribution has γ4 = 3).
- Φ and Z⁻¹ are the standard normal CDF and its inverse.
- γ ≈ 0.5772 is the Euler–Mascheroni constant.
- N (or K) is the number of trials.

---

## Q1. Deflated Sharpe Ratio (DSR), effective number of trials, PSR, MinTRL, False Strategy Theorem, MinBTL

### Takeaway
Use the DSR as the primary single-alpha submission gate. The DSR is the PSR evaluated against a benchmark Sharpe SR0 equal to the expected maximum Sharpe of N unskilled trials. All of its inputs can be computed from BRAIN's daily PnL recordset plus the engine's own trial ledger, so it is fully feasible. The weak point is estimating the effective N and the cross-trial Sharpe variance. Estimate them by ONC clustering of the daily PnL series of **all** simulated trials, which means the engine must download and keep the PnL of every simulation, not only the winners.

### Cited Findings
- **Probabilistic Sharpe Ratio (PSR).** Bailey & López de Prado, "The Sharpe Ratio Efficient Frontier", *Journal of Risk* 15(2), 2012 ([SSRN 1821643](https://papers.ssrn.com/sol3/papers.cfm?abstract_id=1821643)):
  `PSR(SR*) = Φ( (SR̂ − SR*)·√(T−1) / √(1 − γ3·SR̂ + ((γ4 − 1)/4)·SR̂²) )`
  - SR̂ and SR* are in per-observation (here daily) units.
  - The denominator is the non-normal standard error of SR̂, building on Mertens (2002) and Lo (2002).
- **Minimum Track Record Length (MinTRL).** Same paper ([SSRN 1821643](https://papers.ssrn.com/sol3/papers.cfm?abstract_id=1821643)). This is the number of observations needed for PSR(SR*) ≥ 1−α:
  `MinTRL = 1 + (1 − γ3·SR̂ + ((γ4−1)/4)·SR̂²) · ( Z⁻¹(1−α) / (SR̂ − SR*) )²`
- **Deflated Sharpe Ratio.** Bailey & López de Prado, "The Deflated Sharpe Ratio: Correcting for Selection Bias, Backtest Overfitting and Non-Normality", *Journal of Portfolio Management* 40(5), 2014, pp. 94–107 ([SSRN 2460551](https://papers.ssrn.com/sol3/papers.cfm?abstract_id=2460551)). DSR = PSR(SR0), where
  `SR0 = √V[{SR̂_n}] · ( (1−γ)·Z⁻¹(1 − 1/N) + γ·Z⁻¹(1 − 1/(N·e)) )`
  Inputs:
  - V[{SR̂_n}]: the cross-sectional variance of the trials' Sharpe estimates, in the same units as SR̂.
  - N: the number of independent trials.
  - T, γ3 and γ4 of the **selected** strategy's returns.
  - The paper also gives an approximation for the effective number of trials when M trials have average pairwise correlation ρ̄: N̂ ≈ ρ̄ + (1 − ρ̄)·M (verify the exact form in the paper).
- **False Strategy Theorem.** López de Prado & Bailey, "The False Strategy Theorem: A Financial Application of Experimental Mathematics", *American Mathematical Monthly* 128(9), 2021 ([SSRN 3221798](https://papers.ssrn.com/sol3/papers.cfm?abstract_id=3221798)). If all K strategies have true SR = 0 and the estimates have variance V, then the expected maximum estimated Sharpe is approximately
  `E[max_k SR̂_k] ≈ √V · ( (1−γ)·Z⁻¹(1−1/K) + γ·Z⁻¹(1−1/(K·e)) )`
  This is the SR0 used in the DSR.
- **Minimum Backtest Length (MinBTL).** Bailey, Borwein, López de Prado & Zhu, "Pseudo-Mathematics and Financial Charlatanism: The Effects of Backtest Overfitting on Out-of-Sample Performance", *Notices of the AMS* 61(5), 2014 ([SSRN 2308659](https://papers.ssrn.com/sol3/papers.cfm?abstract_id=2308659)). The required backtest length in years, so that N unskilled IID configurations do not produce an expected maximum annualised Sharpe of E[max_N], is
  `MinBTL ≈ ( ((1−γ)·Z⁻¹(1−1/N) + γ·Z⁻¹(1−1/(N·e))) / E[max_N] )²`
  The paper also gives the upper bound `MinBTL < 2·ln(N) / E[max_N]²`.
  Computed check: N = 45 and E[max] = 1 give MinBTL = 5.0 years, which matches the paper's widely cited example that with 5 years of data no more than about 45 independent configurations should be tried.
- **Effective number of trials (ONC).** López de Prado, "A Data Science Solution to the Multiple-Testing Crisis in Financial Research", *Journal of Financial Data Science* 1(1), 2019 ([SSRN 3177057](https://papers.ssrn.com/sol3/papers.cfm?abstract_id=3177057)), and López de Prado & Lewis, "Detection of False Investment Strategies Using Unsupervised Learning Methods", *Quantitative Finance* 19(9), 2019, pp. 1555–1565 ([RePEc](https://ideas.repec.org/a/taf/quantf/v19y2019i9p1555-1565.html); [DOI 10.1080/14697688.2019.1622311](https://doi.org/10.1080/14697688.2019.1622311); [SSRN 3167017 PDF copy](https://smallake.kr/wp-content/uploads/2020/04/SSRN-id3167017.pdf)).
  - ONC ("optimal number of clusters") partitions the N trial return series into K clusters with high intra-cluster and low inter-cluster correlation.
  - K estimates the number of effectively uncorrelated trials, which is used to estimate the expected maximum Sharpe and the familywise error rate ([RePEc abstract](https://ideas.repec.org/a/taf/quantf/v19y2019i9p1555-1565.html)).
  - The authors note that published backtests almost never declare the number of trials ([caia.org summary](https://caia.org/node/5858)).
- **ONC procedure** (as described in López de Prado 2019/2020; the details are from the researcher's knowledge, verify against *Machine Learning for Asset Managers*, Cambridge Elements 2020, [DOI 10.1017/9781108883658](https://doi.org/10.1017/9781108883658)):
  1. Convert the trial correlation matrix to a distance `d_ij = √(½(1 − ρ_ij))`.
  2. Run k-means for k = 2…kmax with multiple random restarts.
  3. Score each clustering with the silhouette t-stat (mean / std of silhouette scores) and keep the best.
  4. Recursively re-cluster clusters whose quality is below average.
  5. Build one aggregate return series per cluster (the book uses a minimum-variance or inverse-variance-weighted combination of members) and compute its SR.
  6. Use K = number of clusters as N, and the variance of the K cluster SRs as V[SR], in the DSR.
- **Implementation.** pypbo (esvhd) implements PSR, MinTRL, MinBTL and DSR in Python under **AGPL-3.0** ([GitHub](https://github.com/esvhd/pypbo)). ONC is not listed in its features.

### Inferences
- **Computed table: expected maximum Sharpe of pure-noise trials.** The table gives E[max SR] / √V for N independent zero-skill trials, and then the corresponding *annualised* maximum Sharpe expected from noise alone when the in-sample window is Y years (taking √V ≈ 1/√Y for annualised SR under the null):

  | N independent trials | E[max]/√V | Y = 5 yrs | Y = 10 yrs |
  |---|---|---|---|
  | 10 | 1.575 | 0.70 | 0.50 |
  | 45 | 2.236 | 1.00 | 0.71 |
  | 100 | 2.531 | 1.13 | 0.80 |
  | 1,000 | 3.255 | 1.46 | 1.03 |
  | 10,000 | 3.861 | 1.73 | 1.22 |
  | 100,000 | 4.391 | 1.96 | 1.39 |

  - Implication: if BRAIN's IS window is roughly 5 years and the engine tries on the order of 1,000 effectively independent expressions, pure noise is expected to produce a best IS Sharpe of about 1.46. That is above the community-reported BRAIN delay-1 Sharpe threshold of 1.25 (see Q8).
  - An autonomous engine that tries thousands of expressions therefore cannot treat "passes BRAIN IS checks" as evidence of skill.
- **Computed PSR / DSR example.**
  - Setup: annualised IS SR = 1.5 over T = 1,260 days (5 years).
  - PSR vs 0 ≈ 1.00. The DSR against SR0 equal to the noise maximum is about:
    - 0.96 for N = 10 (SR0 = 0.70 annualised)
    - 0.80 for N = 100 (SR0 = 1.13)
    - 0.54 for N = 1,000 (SR0 = 1.45)
  - Fat tails (skew −0.5, kurtosis 6) barely change this at daily frequency, because the SR̂² terms are tiny for daily SR.
  - The DSR at daily frequency is therefore driven mainly by N and V, not by higher moments. Skew and kurtosis matter more for weekly or monthly aggregation.
- **Unit discipline.** Compute everything in daily units (SR̂_daily = mean(r)/std(r), T in days) and annualise only for display. V[SR] must be in the same daily units.
- **MinTRL check.** A 1.5-annualised-SR alpha needs about 305 days (1.2 years) for PSR(0) ≥ 95% (computed). This is a useful sanity check for the length of any hold-out window the engine reserves.
- **Practical effective-N estimators, cheapest first:**
  1. N̂ = ρ̄ + (1−ρ̄)·M from the average pairwise PnL correlation.
  2. An eigenvalue "participation ratio" (Σλ)²/Σλ² of the trial correlation matrix. This is a heuristic not taken from the cited papers.
  3. Full ONC.
- **Hierarchical families.** Run ONC per "family" (same template expression), then across families. Count *every* simulation, including failed and discarded ones, in M.
- **Store data for every simulation:** daily PnL, settings, expression hash and timestamp. Without the full trial matrix, neither V[SR] nor effective N can be computed. This is the single most important infrastructure requirement.

### Gaps
- The PDFs were not accessible in this session, so exact equation numbering and the precise form of the ρ̄-based N̂ approximation in the DSR paper should be verified.
- Whether `V[SR]` should be estimated from the raw trials or from cluster-aggregated series is described differently across López de Prado's texts. The 2019 JFDS paper uses cluster-level SRs; confirm before implementing.
- No authoritative open-source ONC implementation with a permissive licence was confirmed. mlfinlab includes ONC but is now proprietary (see Q10).

---

## Q2. Probability of Backtest Overfitting (PBO) via Combinatorially Symmetric Cross-Validation (CSCV)

### Takeaway
CSCV is the most BRAIN-compatible overfitting test. It needs no refitting, only a T×N matrix of daily PnL for the N variants that a selection step chose among. It then measures how often the in-sample winner ranks below the median out of sample. Apply it per search family (all variants of a template) before accepting the family's best member.

### Cited Findings
- **Source.** Bailey, Borwein, López de Prado & Zhu, "The Probability of Backtest Overfitting", *Journal of Computational Finance* 20(4), 2017 ([SSRN 2326253](https://papers.ssrn.com/sol3/papers.cfm?abstract_id=2326253)).
- **Algorithm** (from the paper; consistent with the R `pbo` package vignette, which "uses a combinatorially-symmetric cross validation (CSCV) approach", [CRAN vignette](https://cran.r-project.org/web/packages/pbo/vignettes/pbo.html)):
  1. Form the matrix M (T×N) of per-period returns of N strategy configurations.
  2. Partition the rows into S disjoint, equal, contiguous submatrices, with S even.
  3. For each of the C(S, S/2) combinations:
     - the training set J is the union of S/2 blocks, in time order; the test set J̄ is the complement;
     - compute the performance statistic (e.g. SR) for each of the N configurations on J and on J̄;
     - let n* = argmax over n of the statistic on J;
     - compute the relative OOS rank of n* in J̄, ω̄_c = rank/(N+1);
     - compute the logit λ_c = ln(ω̄_c / (1 − ω̄_c)).
  4. Compute `PBO = #{c : λ_c ≤ 0} / C(S, S/2)`, the probability that the IS-optimal configuration underperforms the OOS median.
  5. By-products:
     - **performance degradation**: the slope of OOS vs IS performance of n* across combinations;
     - **probability of loss**: the share of combinations with OOS SR of n* below 0;
     - a **stochastic-dominance** check.
- **pypbo** implements `pbo.pbo(rtns_df, S, metric_func, threshold, n_jobs, ...)` plus "Probability of OOS Below Threshold", "Performance Degradation" and "Stochastic Dominance", under AGPL-3.0 ([GitHub](https://github.com/esvhd/pypbo)). Its README example uses S = 16 with an annualised SR metric, `np.sqrt(255) * perf.sharpe_iid(x)` ([GitHub](https://github.com/esvhd/pypbo)).

### Inferences
- **Feasibility on BRAIN.** CSCV is fully computable from BRAIN outputs. Fetch the daily PnL recordset for every variant in a family, align the dates, difference cumulative PnL into daily PnL if the recordset is cumulative (verify), and divide by book size.
  - Here "fitting" means the engine's own selection: choosing the best lookback, decay, neutralisation, operator or field. This is exactly what CSCV models, so no on-platform refit is needed.
- **Choosing S.** S = 16 gives C(16, 8) = 12,870 splits.
  - With about 1,260 IS days, each block is about 79 days and each half is about 630 days, enough for a noisy but usable SR.
  - S = 10 (252 splits) is a cheaper default.
- **N must include every variant tried in the family**, not just those that passed BRAIN checks.
  - Families with N < 5 give coarse ranks.
  - For a larger family, pool similar siblings (for example all `ts_rank` window variants).
- **Suggested gates** (heuristics, not from the paper):
  - reject the family winner if PBO > 0.3–0.5;
  - reject if the regression of OOS on IS SR across splits has a slope ≤ 0;
  - reject if P(OOS SR < 0) > 0.2.
- **Serial dependence across block boundaries.** Signals with long lookbacks and decay create autocorrelated PnL across boundaries, which correlates IS and OOS performance. A small embargo (dropping a few days at each J/J̄ junction) is a reasonable adaptation of López de Prado's purging and embargo idea. CSCV as published does not purge.
- **CSCV complements the DSR.** The DSR deflates one strategy's SR for the number of trials. PBO measures whether the selection *process* generalises. Use both.

### Gaps
- The exact convention for ω̄ (rank/(N+1) vs (rank−0.5)/N) should be verified in the paper.
- Maintenance status, test coverage and the statsmodels 0.8 pin of pypbo were not verified. The README lists "Add test cases" as a TODO ([GitHub](https://github.com/esvhd/pypbo)).
- The CRAN `pbo` package licence was not confirmed in this session.

---

## Q3. Multiple-testing control: Harvey-Liu-Zhu t > 3, Bonferroni, Holm, BH, BY, Harvey & Liu haircut Sharpe, White's Reality Check, Hansen SPA, Romano–Wolf StepM

### Takeaway
Convert each candidate's Sharpe into a t-stat or p-value and control error rates across the whole trial ledger:
- **FWER** (Holm) for "submit" decisions;
- **FDR** (BY, which is valid under arbitrary dependence) for "promote to further testing" decisions.

Use a bootstrap data-snooping test (SPA or StepM) on the full matrix of trial PnLs when you need dependence-aware inference. The t > 3 rule of thumb is a crude floor, not a substitute.

### Cited Findings
- **Harvey, Liu & Zhu**, "…and the Cross-Section of Expected Returns", *Review of Financial Studies* 29(1), 2016, pp. 5–68 ([NBER w20592](https://nber.org/papers/w20592); [SSRN](https://papers.ssrn.com/abstract=2513152)). They catalogue at least 316 factors and argue that a new factor should clear a t-statistic of about 3.0 rather than 2.0. They compare Bonferroni, Holm and BHY adjustments ([NBER](https://nber.org/papers/w20592)).
  - A later critique argues that raising the hurdle is hard to justify empirically ([arXiv 2204.10275](https://arxiv.org/pdf/2204.10275v1)).
- **Sharpe to t-stat.** For an annualised SR over Y years, t ≈ SR·√Y; equivalently t = SR̂_daily·√T (IID). Harvey & Liu, "Backtesting", *Journal of Portfolio Management* 42(1), 2015 ([Duke PDF](https://people.duke.edu/~charvey/Research/Published_Papers/P120_Backtesting.PDF); SSRN 2345489). The "haircut Sharpe" procedure is:
  1. Compute t and the p-value from SR.
  2. Adjust the p-value for M tests (Bonferroni, Holm or BHY).
  3. Invert the adjusted p-value back to a t, then to SR_haircut.
  4. Haircut = 1 − SR_haircut/SR.
  - The paper shows the haircut is strongly non-linear: marginal Sharpes are cut by much more than 50% and very high Sharpes by much less, so a flat 50% rule is wrong ([Duke PDF](https://people.duke.edu/~charvey/Research/Published_Papers/P120_Backtesting.PDF)).
- **Procedure definitions** (standard, from the original papers):
  - **Bonferroni:** reject H_i if p_i ≤ α/M.
  - **Holm (1979):** sort p-values ascending, p_(1) ≤ … ≤ p_(M); find the smallest k with p_(k) > α/(M−k+1); reject H_(1)…H_(k−1). Controls FWER under arbitrary dependence ([JSTOR, Scand. J. Stat. 6(2)](https://www.jstor.org/stable/4615733)).
  - **Benjamini–Hochberg (1995):** find the largest k with p_(k) ≤ k·α/M; reject H_(1)…H_(k). Controls FDR under independence or positive regression dependence ([DOI 10.1111/j.2517-6161.1995.tb02031.x](https://doi.org/10.1111/j.2517-6161.1995.tb02031.x)).
  - **Benjamini–Yekutieli (2001):** the BH procedure with α replaced by α / Σ_{j=1}^{M} (1/j). Controls FDR under arbitrary dependence ([DOI 10.1214/aos/1013699998](https://doi.org/10.1214/aos/1013699998)).
- **statsmodels** `statsmodels.stats.multitest.multipletests(pvals, alpha, method)` supports `'bonferroni'`, `'holm'`, `'fdr_bh'`, `'fdr_by'` and others ([statsmodels docs](https://www.statsmodels.org/stable/generated/statsmodels.stats.multitest.multipletests.html)). statsmodels is BSD-3-licensed (licence from the researcher's knowledge; verify on the repository).
- **White's Reality Check.** White (2000), "A Reality Check for Data Snooping", *Econometrica* 68(5) ([DOI 10.1111/1468-0262.00152](https://doi.org/10.1111/1468-0262.00152)).
  - H0: max_k E[f_k] ≤ 0, where f_k,t is strategy k's excess return over a benchmark.
  - Statistic: V̄ = max_k √n·f̄_k.
  - p-value from a stationary bootstrap of the recentred statistic max_k √n·(f̄*_k − f̄_k).
- **Hansen's SPA.** Hansen (2005), "A Test for Superior Predictive Ability", *JBES* 23(4) ([DOI 10.1198/073500105000000063](https://doi.org/10.1198/073500105000000063)). It studentises each f̄_k and recentres only models that are not "clearly bad" (the "consistent" version recentres where √n·f̄_k/ω̂_k > −√(2·ln ln n)). This reduces the Reality Check's loss of power when many poor strategies are included.
- **Romano–Wolf StepM.** Romano & Wolf (2005), "Stepwise Multiple Testing as Formalized Data Snooping", *Econometrica* 73(4) ([DOI 10.1111/j.1468-0262.2005.00615.x](https://doi.org/10.1111/j.1468-0262.2005.00615.x)). A bootstrap stepdown that identifies *which* strategies beat the benchmark with FWER control, exploiting the dependence between strategies.
- **arch implementation.** The `arch` package (bashtage) provides, under "Multiple Comparison Procedures", the Test of Superior Predictive Ability (SPA), Stepwise (StepM) and Model Confidence Set (MCS), plus stationary and circular block bootstraps in `arch.bootstrap` ([GitHub](https://github.com/bashtage/arch)).

### Inferences
- **What is computable from BRAIN output.**
  - Bonferroni, Holm, BH and BY need only one p-value per trial, so the per-alpha IS Sharpe and the IS length suffice. Even the BRAIN summary Sharpe is enough, but p-values computed from daily PnL with a HAC or PSR standard error are better.
  - Haircut Sharpe needs the same inputs plus M (from the ledger).
  - Reality Check, SPA and StepM need the full T×M matrix of daily PnL of all trials (the benchmark is 0 for dollar-neutral alphas). This is feasible only if the engine stores every trial's PnL recordset.
- **Choosing M.**
  - Use the ledger count of all simulations ever run on that IS window, by any agent or session.
  - For BH/BY, a conservative choice is raw M with BY, which is valid under the heavy positive dependence typical of expression variants.
  - A less conservative choice is BH with M replaced by the ONC effective N. That substitution is a heuristic, not a theorem.
- **Example (computed with the formulas above).**
  - Annualised SR 1.5 over 5 years gives t ≈ 3.35, two-sided p ≈ 8e-4.
  - With M = 1,000 tests, Bonferroni needs p ≤ 5e-5 (t ≈ 4.06), so this alpha fails FWER control.
  - Under BY it would need to be among the top few ranked p-values.
  - This shows why high-throughput engines must either shrink effective M (through better priors and fewer, more principled trials) or reserve genuinely untouched data.
- **A t > 3 hurdle** corresponds to annualised SR > 3/√Y: about 1.34 for Y = 5 and 0.95 for Y = 10. Use it as a floor, alongside DSR and Holm on the ledger.

### Gaps
- The exact HLZ BHY significance level and their correlation-adjusted simulation procedure (from Harvey & Liu, "Evaluating Trading Strategies", JPM 2014) were not retrieved.
- The `arch` licence text was not displayed on the fetched page. It is believed to be the University of Illinois/NCSA open-source licence; verify `LICENSE.md` ([GitHub](https://github.com/bashtage/arch)).

---

## Q4. Purged k-fold CV, Combinatorial Purged CV (CPCV), walk-forward: what applies without on-platform refit

### Takeaway
Purged k-fold and CPCV (López de Prado, *Advances in Financial Machine Learning*, 2018) are designed for models fitted on labelled observations. On BRAIN the "model" is a fixed expression, so they do not apply directly. The applicable analogues are:
1. CSCV over daily PnL, which treats selection as fitting (Q2);
2. pure time splits, with the latest IS years held out as a lock-box that the agent never optimises against;
3. BRAIN's own hidden OS period as the final, single-use test.

Purged CV and CPCV *do* apply to any local learning layer, for example an ML alpha-combiner trained on downloaded PnLs.

### Cited Findings
- **Purged k-fold CV** (*Advances in Financial Machine Learning*, Wiley 2018, ch. 7) ([Wiley](https://www.wiley.com/en-us/Advances+in+Financial+Machine+Learning-p-9781119482086)). The book's purging and embargo procedure:
  - Remove from the training set any observation whose label interval overlaps the test set's label intervals (**purging**).
  - Drop a buffer of about h ≈ 0.01·T observations immediately after each test fold (**embargo**), to handle serial correlation.
  - Details from the researcher's knowledge of the book; verify.
- **CPCV** (same book, ch. 12):
  - Split T observations into N groups and choose k test groups per split, giving C(N, k) train/test splits.
  - These combine into φ[N, k] = (k/N)·C(N, k) complete backtest paths. Example: N = 6, k = 2 gives 15 splits and 5 paths.
  - This yields a distribution of OOS Sharpe rather than a single walk-forward path ([Wiley](https://www.wiley.com/en-us/Advances+in+Financial+Machine+Learning-p-9781119482086); formula from the researcher's knowledge, verify).
- **Walk-forward** tests a single historical path and is easy to overfit, because the researcher sees the result and iterates. López de Prado argues this in AFML ch. 11–12, and Bailey et al. make the same point about backtests in general ([SSRN 2308659](https://papers.ssrn.com/sol3/papers.cfm?abstract_id=2308659)).

### Inferences
- **Feasible with BRAIN only:**
  - CSCV, time-split PBO and lock-box time splits of the daily PnL.
  - BRAIN may allow shorter simulation windows or a test-period setting. Community client code shows a `testPeriod`-style simulation setting (unverified). If so, the engine can simulate on years 1..k only while it searches, and reveal years k+1..Y once per family.
- **Recommended lock-box protocol:**
  1. Split the IS window into a **search segment** (for example the first 60–70%) and a **validation segment** (the last 30–40%).
  2. The agent's optimisation loop sees only search-segment statistics.
  3. Compute validation-segment metrics automatically, but expose only a pass/fail bit, and only for candidates already frozen.
  4. Count each validation look as a trial against the validation segment. Budget looks per segment, in the style of the reusable holdout in Q9.
- **Purging and embargo in the PnL-split setting.** The early test-block PnL depends on data from the training block (through lookback windows), but that is not label leakage: it uses only information from before each date. The real issue is autocorrelated PnL. A gap of about max(decay, holding period) days between segments is a sensible adaptation.
- **BRAIN's hidden OS period** is the only truly untouched data. Treat any information leaking from it as consuming it, for example OS performance shown after submission, or agent memory of which submitted alphas "did well".

### Gaps
- Whether BRAIN's API exposes a held-out test-period setting or custom start/end dates for simulation was not verified in this session.

---

## Q5. Sharpe-ratio inference: Lo (2002), bootstrap CIs, Ledoit–Wolf (2008) difference test

### Takeaway
Use Lo's or Mertens' analytic standard errors with an autocorrelation correction for fast screening. Use a stationary or circular block bootstrap of daily PnL for confidence intervals. Use the Ledoit–Wolf HAC or block-bootstrap test whenever the engine claims that variant B "improves on" its parent A: highly correlated variants make naive "SR_B > SR_A" comparisons meaningless. All of these are computable from BRAIN daily PnL.

### Cited Findings
- **Lo**, "The Statistics of Sharpe Ratios", *Financial Analysts Journal* 58(4), 2002 ([DOI 10.2469/faj.v58.n4.2453](https://doi.org/10.2469/faj.v58.n4.2453)).
  - Under IID returns, `SE(SR̂) ≈ √((1 + SR²/2)/T)`.
  - Under serial correlation, annualising by √q is wrong. The correct aggregation is `SR(q) = η(q)·SR`, with `η(q) = q / √(q + 2·Σ_{k=1}^{q−1} (q−k)·ρ_k)`, where ρ_k are return autocorrelations.
  - Lo also gives a GMM/HAC asymptotic variance for non-IID returns (formulas from the researcher's knowledge of the paper; verify).
- **Mertens (2002) non-normal variance**, `Var(SR̂) ≈ (1 + SR²/2 − γ3·SR + ((γ4−3)/4)·SR²)/T`, is the basis of the PSR denominator in Bailey & López de Prado ([SSRN 1821643](https://papers.ssrn.com/sol3/papers.cfm?abstract_id=1821643)). Note that 1 + ((γ4−3)/4 + ½)SR² = 1 + ((γ4−1)/4)SR².
- **Ledoit & Wolf**, "Robust Performance Hypothesis Testing with the Sharpe Ratio", *Journal of Empirical Finance* 15(5), 2008 ([DOI 10.1016/j.jempfin.2008.03.002](https://doi.org/10.1016/j.jempfin.2008.03.002)).
  - Tests H0: SR_i = SR_n via the delta method on (μ_i, μ_n, E[r_i²], E[r_n²]) with a HAC covariance.
  - Recommends a studentised circular block bootstrap for better finite-sample size.
  - Accounts for the correlation between the two return series.
- **Politis & Romano**, "The Stationary Bootstrap", *JASA* 89(428), 1994 ([DOI 10.1080/01621459.1994.10476870](https://doi.org/10.1080/01621459.1994.10476870)). Resamples blocks of geometric random length with mean 1/p, so the resampled series stays stationary.
- **Automatic block length:** Politis & White (2004), *Econometric Reviews* 23(1) ([DOI 10.1081/ETC-120028836](https://doi.org/10.1081/ETC-120028836)), with the later Patton–Politis–White correction (2009).
- **`arch.bootstrap`** provides StationaryBootstrap and CircularBlockBootstrap ([GitHub](https://github.com/bashtage/arch)). It is believed also to provide `optimal_block_length`, but this was not shown on the fetched page; verify.

### Inferences
- **Practical recipe per candidate.**
  - Stationary-bootstrap 95% CI for the annualised SR (B = 2,000; block length from Politis–White).
  - Report the lower bound. Gate on the lower bound exceeding the DSR benchmark SR0, or on a Holm-adjusted p-value, rather than on the point SR.
- **Parent–child improvements.** A variant should replace its parent only if the Ledoit–Wolf test of SR_child − SR_parent is significant, at a level adjusted for the number of children tried. Otherwise keep the simpler parent: an Occam prior.
- **Yearly stats only** (no daily PnL): the engine can still compute a crude t-test on the K yearly Sharpes and a sign test (the share of positive years), but not the PSR, Lo correction or bootstrap. Fetching daily PnL is strongly preferred.

### Gaps
- R/Matlab code for Ledoit–Wolf exists on Michael Wolf's website, but this was not verified in this session. No well-maintained Python implementation was confirmed.

---

## Q6. Robustness: parameter plateaus, subperiods, sub-universes, transaction costs, stress tests

### Takeaway
A real signal shows a **plateau**: neighbouring parameter settings, subperiods and sub-universes perform similarly. An overfit signal shows a **spike**. Each of these checks can be run on BRAIN by issuing neighbour simulations (which cost simulations and also count as correlated trials) and by analysing yearly stats and daily PnL. Breakeven-cost analysis needs only turnover and returns, which BRAIN reports.

### Cited Findings
- **Complexity predicts degradation.** In Suhonen et al. (Q7), the most complex alternative-beta strategies had Sharpe haircuts more than 30 percentage points larger than the simplest ones ([Alpha Architect summary](https://alphaarchitect.com/?p=36892)).
- **Volatility and drawdown carry information.** Wiecki et al. found that higher-order features such as volatility and maximum drawdown predicted OOS performance better than the backtest Sharpe ([Quantpedia summary](https://quantpedia.com/quantopians-academic-paper-about-in-vs-out-of-sample-performance-of-trading-alg/); [Scribd copy](https://www.scribd.com/document/706945312/All-that-Glitter-is-not-Gold)).
- **BRAIN sub-universe test** (community-reported, not official). Sub-universe Sharpe must be ≥ 0.75 × √(sub-universe size / alpha universe size) × alpha Sharpe. For example, TOP3000 → TOP1000 requires about 87% of the original Sharpe. Criteria reportedly vary by region and delay ([Quantt BRAIN review](https://www.quantt.co.uk/resources/worldquant-brain); search summary of community guides incl. [Scribd guide](https://www.scribd.com/document/932554580/Comprehensive-Alpha-Creation-Guide)).
- **BRAIN fitness** (community-reported): Fitness = Sharpe × √(|Returns| / max(Turnover, 0.125)). Accepted turnover is reportedly 1%–70%, and single-name weight is reportedly capped at about 10% ([Quantt](https://www.quantt.co.uk/resources/worldquant-brain); [WQ-Brain client](https://github.com/RussellDash332/WQ-Brain)).
- **Return definition.** A community note reports that WorldQuant defines return as annualised PnL / half of capital traded (book size) ([search summary of community notes](https://dhruvkjain.github.io/pkms/Quant/World-Quant)).
- **Performance vs turnover.** Kakushadze & Tulchinsky, "Performance v. Turnover: A Story by 4,000 Alphas", analyse how return, volatility and Sharpe scale with turnover on a large set of real WorldQuant alphas ([arXiv 1509.08110](https://arxiv.org/pdf/1509.08110)). The specific scaling exponents were not retrieved in this session.

### Inferences
- **Parameter-plateau check** (heuristic; no single canonical source found):
  - For each numeric parameter (lookback d, decay, truncation) and discrete choice (neutralisation level), simulate a ±1-step neighbourhood: for example d ∈ {0.5d, 0.75d, d, 1.5d, 2d}.
  - Require (a) the median neighbour SR ≥ 0.7 × the candidate SR, and (b) at least 60–70% of neighbours positive with SR above a floor.
  - Spikes, where only the exact parameter works, should be rejected.
  - Neighbour sims are trials. Add them to the ledger, though their high correlation means they add little to the effective N.
- **Subperiod and regime stability from yearly stats.** Require:
  - a positive Sharpe in at least about 75% of IS years;
  - no single year contributing more than about 40% of total PnL;
  - the latest IS year not the worst. Alpha decay toward the end of IS is a warning sign, consistent with the McLean–Pontiff decay in Q7.
  - With daily PnL, add a rolling 252-day SR and a CUSUM or Chow-type break test.
  - Market-regime splits (high vs low VIX, up vs down markets) need external index data, or a proxy market-return series built on BRAIN.
- **Sub-universe consistency.** Run the same expression on smaller or larger universes (TOP3000/1000/500/200) and on other regions where available. Require the same sign and a monotone, sensible SR scaling.
  - Consistent sub-universe behaviour is partly "free OOS evidence" (cross-sectional rather than temporal), but it uses the same time window and is correlated with the main test.
- **Transaction-cost sensitivity.**
  - Net daily return = r_t − c·τ_t, where τ_t is the daily turnover (fraction of book traded) and c is the cost per unit traded.
  - Breakeven cost c* = mean(r)/mean(τ).
  - BRAIN's "margin" statistic, reportedly PnL per dollar traded in basis points (community knowledge; verify), is directly this breakeven.
  - Gate: margin well above a plausible cost for the universe (for example several bps for liquid US large-cap; more for small caps or emerging markets). Also re-simulate with higher decay or `trade_when` gating to check that SR survives lower turnover.
- **Stress tests feasible on BRAIN:**
  - drawdown-duration analysis on daily PnL;
  - performance in known stress windows (2008, Aug-2007 quant crunch, Mar-2020) when they fall inside the IS window;
  - sensitivity to neutralisation (market / sector / industry / subindustry);
  - sensitivity to truncation.
  - Factor-exposure stress, such as regressing PnL on Fama–French or momentum factors, needs external factor return data.

### Gaps
- The official BRAIN documentation (login-gated) was not accessible. All threshold values above come from community sources and should be checked against the current platform documentation.
- No published study was found that calibrates "plateau" thresholds. The suggested numbers are engineering heuristics.

---

## Q7. Look-ahead, survivorship, leakage, point-in-time; selection bias and the information ledger; empirical IS→OOS degradation

### Takeaway
BRAIN's delay setting and its point-in-time simulator remove the most mechanical look-ahead errors. The researcher can still leak information through:
- **delay-0 misuse**;
- **backfilled or revised datasets**;
- **selection on the same IS window** ("garden of forking paths").

Empirically, backtested Sharpes shrink a lot out of sample: a median of roughly 73% for bank alternative-beta products, 26% OOS and 58% post-publication for academic anomalies, and very low backtest-to-OOS predictability on Quantopian. The engine should apply a prior haircut of at least 50% when forecasting OOS performance.

### Cited Findings
- **Suhonen, Lennkh & Perez (2017)**, "Quantifying Backtest Overfitting in Alternative Beta Strategies", *Journal of Portfolio Management* (Winter 2017) ([Alpha Architect](https://alphaarchitect.com/?p=36892); [Risk.net](https://www.risk.net/asset-management/5297666/academic-shines-light-on-data-mining-in-alternative-beta)):
  - 215 bank alternative-beta strategies (sources differ: 15 or 17 banks);
  - median Sharpe fell about 73% from backtest to live, from a median of about 1.20 to about 0.31 ([Alpha Architect 2016 post](https://alphaarchitect.com/beware-of-backtest-overfitting/));
  - only 18 of 215 matched or beat their backtest Sharpe live, and 65 had negative live Sharpe;
  - complex strategies had a haircut more than 30 points larger than simple ones ([Alpha Architect](https://alphaarchitect.com/?p=36892)).
  - These figures come from secondary summaries; the paper itself was not accessed.
- **Wiecki, Campbell, Lent & Stauth (2016)**, "All that Glitters Is Not Gold" (Quantopian; [SSRN 2745220](https://papers.ssrn.com/sol3/papers.cfm?abstract_id=2745220); [PDF copy](https://c.mql5.com/forextsd/forum/208/All%20that%20Glitters%20Is%20Not%20Gold%20-%20Comparing%20Backtest%20and%20Out-of-Sample%20Performance%20on%20a%20Large%20Cohort%20o.pdf)):
  - 888 US-equity algorithms with at least 6 months of OOS data, from 7,152 algorithms initially ([Hedge Fund Alpha](https://hedgefundalpha.com/strategies/comparing-backtest-sample-performance-large-cohort-trading-algorithms/));
  - backtest Sharpe "offer[s] little value" in predicting OOS performance; linear single-metric R² is below 0.025;
  - ML models on the full feature set reached hold-out R² = 0.17;
  - **the more backtesting a quant did on a strategy, the larger the IS–OOS discrepancy** ([Quantpedia](https://quantpedia.com/quantopians-academic-paper-about-in-vs-out-of-sample-performance-of-trading-alg/); [Scribd copy](https://www.scribd.com/document/706945312/All-that-Glitter-is-not-Gold)).
  - The R² < 0.025 figure comes from a secondary copy; verify against SSRN.
- **McLean & Pontiff (2016)**, "Does Academic Research Destroy Stock Return Predictability?", *Journal of Finance* 71(1) ([DOI 10.1111/jofi.12365](https://doi.org/10.1111/jofi.12365); [PDF](https://ivey.uwo.ca/media/3775549/pontiff.pdf)):
  - 97 predictors; portfolio returns 26% lower out-of-sample (post-sample, pre-publication) and 58% lower post-publication;
  - 26% is an upper bound on data-mining effects, and the remainder is attributed to publication-informed trading ([CFA digest](https://rpc.cfainstitute.org/research/cfa-digest/2016/06/does-academic-research-destroy-stock-return-predictability-digest-summary)).
- **Number of trials.** Bailey et al. show that the number of trials must be reported and that, without it, a backtest's Sharpe cannot be assessed ([SSRN 2308659](https://papers.ssrn.com/sol3/papers.cfm?abstract_id=2308659)). López de Prado & Lewis note that published backtests almost never declare the number of trials ([caia.org](https://caia.org/node/5858)).
- **"Garden of forking paths"** is Gelman & Loken's term for data-dependent analysis choices that inflate false positives even without explicit fishing ("The Statistical Crisis in Science", *American Scientist* 102(6), 2014, [DOI 10.1511/2014.111.460](https://doi.org/10.1511/2014.111.460)).

### Inferences
- **What BRAIN handles:**
  - simulation-time point-in-time alignment and the delay setting (delay-1 uses only data available before the trading day);
  - point-in-time universe membership (believed, but not verified in this session);
  - consistent PnL accounting.
- **What the researcher or agent can still get wrong:**
  1. Using delay-0 without understanding the much stricter bar, and the fact that intraday-timed data may not be tradable at the assumed price.
  2. Datasets whose history was backfilled or vendor-constructed after the fact (common in alternative data and some analyst or sentiment fields). Check dataset coverage start, "date added" and coverage over time; a sudden coverage jump is a warning.
  3. Fields revised after first release (fundamentals, estimates) if the dataset is not point-in-time. Verify per dataset in the BRAIN data explorer.
  4. Survivorship, if the engine builds custom universes or filters based on today's information.
  5. **Meta-leakage:** using knowledge of which alphas did well in OS or live (for example from the platform leaderboard, or after submission) to steer new IS searches. This silently converts OS data into IS data.
- **Information ledger (minimum schema).** Store per simulation:
  - expression and canonical AST hash;
  - template or family ID;
  - all settings (region, universe, delay, decay, neutralisation, truncation, test period);
  - date range used;
  - timestamp and agent or session ID;
  - full daily PnL;
  - yearly stats and check results;
  - which data segments the agent was shown (search / validation / OS).

  Derived counters:
  - M_total, the raw number of trials per (region, delay, IS window);
  - N_eff, from ONC (or the ρ̄ formula), recomputed periodically;
  - V[SR] across trials;
  - the number of looks per validation segment.

  Never reset counters across sessions or when an agent restarts. Variants of the same expression on the same window are **not** independent evidence: they share data, so their errors are positively correlated. That raises the chance that the best one is a fluke and does not lower it.
- **Forecasting OOS.** Use a prior OOS Sharpe ≈ (0.3 to 0.5) × IS Sharpe, consistent with the 58–73% degradation figures, unless the DSR, PBO and robustness checks are strong. Track the engine's own realised IS→OOS ratio on submitted alphas and recalibrate.

### Gaps
- The BRAIN-specific IS and OS window lengths and the handling of point-in-time universe membership were not verified (official documentation is login-gated).
- No published study was found that quantifies BRAIN IS→OS degradation. If WorldQuant publishes consultant OS statistics, that would be the best calibration source.

---

## Q8. Correlation and redundancy control in the alpha pool; marginal contribution; Kakushadze-style combination; crowding

### Takeaway
BRAIN's self-correlation check (a reported 0.7 PnL correlation limit against your own submitted alphas) is a minimal redundancy filter. A better engine-side criterion is **marginal contribution**: the increase in the pool's maximum Sharpe, equal to the squared appraisal ratio of the candidate's residual after regressing on the existing pool. Clustering the pool's PnL correlation matrix (ONC or hierarchical) shows crowding in a few "themes".

### Cited Findings
- **BRAIN self-correlation** (community-reported): PnL correlation must be below about 0.7 against your own submitted alphas, or alternatively the candidate's Sharpe must be at least about 10% higher than the correlated alpha's. This is not confirmed in official material ([Quantt](https://www.quantt.co.uk/resources/worldquant-brain); search summary of community guides).
- **Kakushadze**, "101 Formulaic Alphas", *Wilmott* 2016 ([arXiv 1601.00991](https://arxiv.org/abs/1601.00991)), publishes 101 real-life WorldQuant alpha formulas and reports their low average pairwise correlations and short holding periods (specific figures not re-verified this session).
- **Kakushadze & Yu**, "How to Combine a Billion Alphas", *Journal of Asset Management* 2017 ([arXiv 1603.05937](https://arxiv.org/abs/1603.05937)). The procedure (from the researcher's knowledge, verify): demean alpha returns, normalise by volatility, regress cross-sectionally on a reduced factor (risk) loadings matrix, and set weights proportional to the regression residuals (expected return residuals) divided by volatility. This avoids inverting a huge, singular sample covariance matrix when the number of alphas far exceeds the number of observations.
- **Spanning / GRS identity.** Gibbons, Ross & Shanken (1989), *Econometrica* 57(5) ([DOI 10.2307/1913625](https://doi.org/10.2307/1913625)). The maximum squared Sharpe of a pool augmented by candidate c equals the pool's maximum squared Sharpe plus (α_c/σ_ε,c)², where α_c and σ_ε,c are the intercept and residual volatility from regressing c's returns on the pool's returns.

### Inferences
- **Engine-side marginal-contribution gate.** Regress the candidate's daily PnL on the PnLs of already-submitted alphas (or on the first k principal components). Require the residual appraisal ratio (annualised α_c/σ_ε) to clear a DSR-style hurdle itself.
  - This is stricter and more meaningful than pairwise correlation below 0.7: a candidate can have correlation 0.5 with each of three existing alphas and still be almost fully spanned by them.
  - It is computable entirely from BRAIN daily PnLs of the user's own alphas. Correlation with *other* consultants' alphas (the platform "prod correlation", if exposed) is visible only through BRAIN's check output.
- **Crowding detection.** Periodically cluster the submitted pool. If more than X% of alphas sit in one cluster (for example "short-term reversal on price/volume"), down-weight further search in that family. Same-family alphas also co-move in drawdowns, which shows up as tail-correlation spikes during stress periods.
- **External crowding** (other managers' positioning) cannot be measured from BRAIN outputs. It needs external data, such as short-interest or 13F holdings.

### Gaps
- The exact BRAIN correlation-check definitions (window length, PnL vs returns, how "prod correlation" is computed) were not verified from official documentation.
- The exact summary statistics of "101 Formulaic Alphas" were not re-verified.

---

## Q9. Stopping rules for search and anti-Goodhart safeguards

### Takeaway
Give each search family, and the engine as a whole, an explicit **trial budget** derived from MinBTL and the expected-maximum-Sharpe table (Q1). Use **online FDR control** (alpha-investing or LORD) as the sequential decision rule for "promote / submit". Stop a family when the DSR of its best member stops rising or its PBO exceeds a threshold. Protect hold-out data with a **reusable-holdout** mechanism so the agent cannot Goodhart on any metric it can query freely.

### Cited Findings
- **MinBTL** gives the maximum number of independent trials a window of Y years can support before the expected best noise Sharpe reaches a target ([SSRN 2308659](https://papers.ssrn.com/sol3/papers.cfm?abstract_id=2308659)). Computed: the largest number of independent zero-skill trials for which the expected best annualised IS Sharpe stays below the gate is:

  | Gate SR | 5-year window | 10-year window |
  |---|---|---|
  | 1.0 | about 45 | about 724 |
  | 1.25 | about 219 | about 14,600 |
  | 1.5 | about 1,420 | about 537,000 |

  These counts are effective (independent) trials, not raw simulations.
- **Alpha-investing.** Foster & Stine, "α-investing: a procedure for sequential control of expected false discoveries", *JRSS-B* 70(2), 2008 ([DOI 10.1111/j.1467-9868.2007.00643.x](https://doi.org/10.1111/j.1467-9868.2007.00643.x)).
  - Start with "alpha-wealth" W(0).
  - For test j, spend α_j ≤ W(j−1)/(1+W(j−1)).
  - If p_j ≤ α_j, earn a payout ω (≤ α); otherwise wealth falls by α_j/(1−α_j).
  - Controls marginal FDR for an open-ended stream of tests (the rule is from the researcher's knowledge of the paper; verify).
- **LORD.** Javanmard & Montanari, "Online rules for control of false discovery rate and false discovery exceedance", *Annals of Statistics* 46(2), 2018 ([DOI 10.1214/17-AOS1559](https://doi.org/10.1214/17-AOS1559)), generalise this to the LORD family of online FDR rules.
- **Reusable holdout ("Thresholdout").** Dwork, Feldman, Hardt, Pitassi, Reingold & Roth, "The reusable holdout: Preserving validity in adaptive data analysis", *Science* 349(6248), 2015 ([DOI 10.1126/science.aaa9375](https://doi.org/10.1126/science.aaa9375)).
  - Answer holdout queries only when the holdout result differs from the training result by more than a noisy threshold.
  - Add Laplace noise to the answers.
  - This lets an adaptive analyst reuse a holdout many times while bounding overfitting to it (mechanism from the researcher's knowledge; verify).
- **Over-iteration.** Wiecki et al. found that the IS–OOS gap grows with the amount of backtesting on a strategy ([Quantpedia](https://quantpedia.com/quantopians-academic-paper-about-in-vs-out-of-sample-performance-of-trading-alg/)). This is direct empirical motivation for per-strategy iteration caps.

### Inferences
- **Concrete stopping rules for an autonomous engine:**
  1. **Global budget per (region, delay, IS window).** Set M_max so that the expected best noise Sharpe (using the ONC-estimated N_eff/M ratio) stays below the submission gate SR. When the budget is reached, stop generating new families on that window. Switch region or delay (fresh cross-section, though correlated in time), or wait until the IS window rolls forward.
  2. **Family stopping.** After each batch of b variants in a family, recompute the family's best DSR and its CSCV PBO. Stop if:
     - the best DSR has not improved by at least δ over the last k batches;
     - PBO > 0.5;
     - more than about 30–50 variants have been tried without a DSR above 0.5.

     Expected-max theory says the best noise SR grows only as roughly √(2·ln N). Late improvements in a family are increasingly likely to be noise.
  3. **Iteration-depth cap.** Limit the number of successive "edit the best so far" mutations along one lineage (for example 5–10). Require each accepted mutation to pass a Ledoit–Wolf improvement test against its parent (Q5).
  4. **Online FDR for promotions.** Each candidate that is promoted to the validation segment or to submission consumes alpha-wealth. The engine cannot keep submitting marginal p-values indefinitely.
  5. **Expected value of information.** Estimate the per-family hit rate from the ledger (passes of the DSR/PBO/OS gates per simulation). Stop or deprioritise families whose posterior hit rate times the value of a hit falls below the simulation cost, which on BRAIN is rate-limited and daily-quota-bound.
- **Anti-Goodhart safeguards:**
  - Never optimise directly on BRAIN fitness or Sharpe. Optimise on a *deflated, cross-validated* score (DSR × (1 − PBO) × a robustness score) computed engine-side, and treat BRAIN checks as constraints rather than objectives.
  - Hide validation-segment and OS outcomes from the generating agent. Expose only coarse pass/fail through a Thresholdout-style interface, with a per-segment query budget.
  - Penalise complexity (expression depth, operator count, number of tuned constants), given the Suhonen et al. complexity–degradation finding.
  - Audit for "check gaming". Examples: tweaks that pass the sub-universe or turnover thresholds by tiny margins; truncation or decay tuned just above or below limits; alphas that pass self-correlation only by adding noise. Clusters of near-threshold passes are a red flag.
  - Track and report the engine's realised OS/IS Sharpe ratio on submitted alphas as the ground-truth KPI, not the submission count.

### Gaps
- No off-the-shelf, well-maintained Python package for alpha-investing or LORD was confirmed in this session.
- No literature was found on optimal stopping specifically for formulaic-alpha search. The stopping rules above are engineering syntheses of the cited results.

---

## Q10. Open-source implementations and licences; feasibility matrix (BRAIN-only vs external)

### Takeaway
Permissively usable pieces:
- **statsmodels** (`multipletests`, HAC standard errors);
- **arch** (bootstraps, SPA, StepM, MCS);
- a small amount of self-written code (PSR, DSR, MinTRL, MinBTL, CSCV, Ledoit–Wolf, ONC), all short.

**pypbo** is AGPL-3.0, which is viral for network-served software. **mlfinlab** is now proprietary. A clean-room implementation of the López de Prado formulas from the papers is the low-risk route.

### Cited Findings
- **pypbo** (esvhd): AGPL-3.0. Provides PBO, Probability of OOS Below Threshold, Performance Degradation, Stochastic Dominance, PSR, MinTRL, MinBTL and DSR ([GitHub](https://github.com/esvhd/pypbo)). The search summary reports about 138 stars and a statsmodels 0.8.0 requirement ([raw README](https://raw.githubusercontent.com/esvhd/pypbo/master/README.md)).
- **mlfinlab** (Hudson & Thames):
  - The current official version is proprietary: "all rights reserved", commercial use needs a purchased licence, and the non-commercial terms prohibit derivative works ([ecosyste.ms index of hudson-and-thames/mlfinlab](https://awesome.ecosyste.ms/projects/github.com%2Fhudson-and-thames%2Fmlfinlab)).
  - The public repository now holds documentation only.
  - Older releases and forks were BSD-3 ([example mirror](https://github.com/snowr/mlfinlab)), but forks such as famlafl state the Hudson & Thames licence overrides for mlfinlab files ([PyPI famlafl](https://pypi.org/project/famlafl/)).
  - This comes from a third-party index; check the LICENSE.txt of the exact version.
- **arch** (bashtage): stationary and circular block bootstrap; SPA, StepM, MCS ([GitHub](https://github.com/bashtage/arch)). The licence was not shown on the fetched page; it is believed to be NCSA, so verify.
- **statsmodels** `multipletests` methods `bonferroni`, `holm`, `fdr_bh`, `fdr_by` ([docs](https://www.statsmodels.org/stable/generated/statsmodels.stats.multitest.multipletests.html)).
- **R `pbo`** (CRAN) implements CSCV-based PBO ([vignette](https://cran.r-project.org/web/packages/pbo/vignettes/pbo.html)).
- **Community BRAIN API clients** (unofficial) exist, for example [RussellDash332/WQ-Brain](https://github.com/RussellDash332/WQ-Brain) and [wq-alpha-pipeline](https://github.com/angel4angelov-glitch/wq-alpha-pipeline). An arXiv preprint on agentic BRAIN alpha search also exists ([AgonAlpha, arXiv 2608.11250](https://arxiv.org/pdf/2608.11250)). Neither was reviewed in depth.

### Inferences
- **Feasibility matrix.** "D" = needs daily PnL recordset per alpha; "Y" = yearly stats suffice; "L" = needs the engine's trial ledger (all trials' PnL or counts); "X" = needs external data or infrastructure.

| Safeguard | Inputs | BRAIN-only feasible? |
|---|---|---|
| PSR, MinTRL, Lo-adjusted SE | daily r_t, T, γ3, γ4, ρ_k | Yes (D) |
| DSR | the above + N_eff + V[SR] of trials | Yes (D + L) |
| N_eff via ρ̄ formula or ONC | correlation matrix of all trial PnLs | Yes (D for every trial + L) |
| MinBTL / trial budget | IS length, target SR | Yes (trivial) |
| PBO via CSCV | T×N daily PnL of a family | Yes (D + L) |
| Bonferroni / Holm / BH / BY / haircut SR | p-value per trial, M | Yes (summary SR + IS length + L); better with D |
| White RC / Hansen SPA / Romano–Wolf StepM | T×M daily PnL of all trials | Yes, if all PnLs are stored (D + L); compute-heavy |
| Stationary/block bootstrap CI | daily r_t | Yes (D) |
| Ledoit–Wolf SR difference | daily r_t of both alphas | Yes (D) |
| Subperiod stability | yearly stats, or rolling D | Yes (Y or D) |
| Sub-universe consistency | extra simulations | Yes (costs sims) |
| Parameter plateau | neighbour simulations | Yes (costs sims; add to ledger) |
| Breakeven cost / margin | returns, turnover (BRAIN reports) | Yes (Y) |
| Marginal contribution to own pool | daily PnL of own submitted alphas | Yes (D) |
| Correlation with others' alphas (prod corr) | platform-side | Only via BRAIN check output |
| Factor-exposure / regime (VIX, FF factors) | external factor/index series | No (X) |
| Purged k-fold / CPCV on a local ML combiner | local model + labels | Yes for the local layer; not applicable to BRAIN expressions |
| True OOS | BRAIN hidden OS / live | Platform only; single-use |
| Reusable holdout / online FDR | ledger + engine-side gatekeeper | Engine infrastructure (L) |

- **Suggested gating pipeline**, in order of cheapness:
  1. Static checks: delay; field point-in-time status and backfill flags; complexity cap.
  2. BRAIN IS checks pass. This is necessary but not sufficient.
  3. Search-segment daily-PnL statistics:
     - DSR ≥ 0.95, with N_eff and V from the ledger;
     - Holm- or BY-adjusted p below threshold on the ledger M;
     - bootstrap lower-bound SR > SR0.
  4. Family CSCV: PBO < 0.3 and OOS-vs-IS slope > 0.
  5. Robustness: parameter plateau; ≥ 75% positive years; sub-universe sign consistency; margin well above cost.
  6. Marginal-contribution residual appraisal ratio vs the own pool clears the hurdle; BRAIN self-correlation passes.
  7. Validation segment, single look through the gatekeeper: pass/fail only, and it consumes online-FDR wealth.
  8. Submit. Record the OS result for calibration only, never as a search signal.
- **Licensing.** Avoid AGPL code (pypbo) in any network-exposed service unless you are willing to release source. Avoid current mlfinlab without a commercial licence. The formulas are short enough to reimplement from the papers.

### Gaps
- Licences for `arch` and for the CRAN `pbo` package were not confirmed from the licence files in this session.
- Official WorldQuant BRAIN API documentation (endpoint names such as the PnL and yearly-stats recordsets, and their exact fields) could not be accessed. The community search found no official reference. Whether the PnL recordset is cumulative or daily, and how book size and the Sharpe annualisation factor are defined, must be confirmed against the live API before implementing the statistics above.
