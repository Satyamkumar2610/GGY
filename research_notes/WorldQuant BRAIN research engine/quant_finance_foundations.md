# Quantitative-Finance and Mathematical Foundations of Cross-Sectional Equity Alpha Discovery (mapped to WorldQuant BRAIN FASTEXPR)

> **Notes on how this file was built (read first).**
> - **Network limits.** Publisher and preprint hosts (arxiv.org, onlinelibrary.wiley.com, academic.oup.com) could not be fetched from this session because the session's network blocks them. All verification was done through web-search result snippets, which mostly come from RePEc/EconPapers/IDEAS, NBER, SSRN listings and author pages. Full texts were not read, so specific numbers come from abstracts.
> - **Marking.** Citations confirmed in this session carry a link. Items marked **[†]** come from the researcher's background knowledge and were not re-verified here. Treat them as leads to check, not as confirmed facts.
> - **BRAIN syntax.** The expression templates are illustrative constructions by this researcher, not tested on BRAIN. Operator names follow the BRAIN operator list as reproduced in third-party sources. Field names such as `assets`, `cogs` and `est_eps` are placeholders, because real BRAIN dataset field IDs vary by dataset and region. Check every operator signature and field on the platform before use.

---

## 1. Strategy families: rationale, seminal sources, evidence strength, horizon, BRAIN template

### Takeaway
Strategy families differ a lot in how well they survive replication. Momentum (in its residual and industry forms), short-term reversal, profitability/quality, value, investment, low/idiosyncratic volatility and earnings-related signals (surprise, revisions) are the best-supported families. Liquidity/trading-friction signals mostly fail once microcaps are handled properly (Hou-Xue-Zhang: 96% fail). Most families can be written as BRAIN expressions. The main exceptions are cointegration-based pairs selection and signals built on link graphs (customer-supplier), which need external construction or a specialised dataset.

### Cited Findings
**Momentum family**
- Time-series momentum: Moskowitz, Ooi & Pedersen (2012, JFE 104(2):228–250) document significant TSMOM in each of 58 liquid futures/forwards (equity index, currency, commodity, bond). A diversified TSMOM portfolio earns substantial abnormal returns with little exposure to standard factors. — [IDEAS/RePEc](https://ideas.repec.org/a/eee/jfinec/v104y2012i2p228-250.html); [SSRN 2089463](https://papers.ssrn.com/abstract=2089463)
- Industry momentum: Moskowitz & Grinblatt (1999, JF 54(4):1249–1290). Buying past-winner industries and selling past-loser industries is highly profitable after size/BM controls, and later work cites it as largely explaining stock momentum. — [IDEAS/RePEc](https://ideas.repec.org/a/bla/jfinan/v54y1999i4p1249-1290.html)
- Residual momentum: Blitz, Huij & Martens (2011, J. Empirical Finance 18(3):506–521, DOI 10.1016/j.jempfin.2011.01.003). Total-return momentum carries large, time-varying Fama-French factor exposures. Ranking on FF residual returns roughly doubles risk-adjusted profits and gives more consistent results. — [EconPapers](https://econpapers.repec.org/RePEc:eee:empfin:v:18:y:2011:i:3:p:506-521); [accepted manuscript](https://core.ac.uk/download/18511704.pdf)
- Caveat on residual momentum: Ehsani & Linnainmaa (2022, AEA 2023 programme) argue it partly captures omitted factor momentum and betting-against-beta, not purely firm-specific momentum. — [AEA programme](https://www.aeaweb.org/conference/2023/program/paper/8Ah8THYY)
- Original cross-sectional momentum: Jegadeesh & Titman (1993, JF 48(1):65–91) [†]. 12-1 month winners minus losers, with a skip month to avoid short-term reversal.

**Overnight vs intraday (microstructure)**
- Lou, Polk & Skouras (2019, JFE 134(1):192–213). Strong firm-level continuation within the overnight and within the intraday component, with an offsetting cross-period reversal that lasts for years. Across 14 strategies, profits are earned either entirely overnight (reversal and many momentum strategies) or entirely intraday, usually with opposite signs. The smoothed overnight-minus-intraday spread forecasts time variation in close-to-close strategy performance. — [LSE Research Online](https://researchonline.lse.ac.uk/id/eprint/87481); [EconPapers](https://econpapers.repec.org/RePEc:eee:jfinec:v:134:y:2019:i:1:p:192-213); [author PDF](https://personal.lse.ac.uk/polk/research/TugOfWar.pdf)

**Profitability / quality**
- Novy-Marx (2013, JFE 108(1):1–28, DOI 10.1016/j.jfineco.2013.01.003). Gross profits-to-assets predicts returns about as well as book-to-market. Profitable firms earn higher returns despite higher valuations, and controlling for gross profitability explains most earnings-related anomalies. — [IDEAS/RePEc](https://ideas.repec.org/a/eee/jfinec/v108y2013i1p1-28.html); [NBER w15940](https://nber.org/papers/w15940)
- Fama & French (2015, JFE 116(1):1–22) five-factor model, adding RMW (robust-minus-weak operating profitability) and CMA (conservative-minus-aggressive investment) [†]. Factor returns are in the Kenneth French Data Library [†: mba.tuck.dartmouth.edu/pages/faculty/ken.french/data_library.html].

**Volatility**
- Ang, Hodrick, Xing & Zhang (2006, JF 61(1):259–299). Stocks with high idiosyncratic volatility relative to FF3 have "abysmally low" average returns. Size, BM, momentum and liquidity do not explain this. Stocks with high sensitivity to aggregate-volatility innovations also have low returns. — [EconPapers](https://econpapers.repec.org/RePEc:bla:jfinan:v:61:y:2006:i:1:p:259-299); [NBER w10852](https://www.nber.org/papers/w10852)
- Ang et al. (2009, JFE) find the same idiosyncratic-volatility pattern across 23 developed markets. — summarised in the [same search cluster, NBER w13739](https://www.nber.org/system/files/working_papers/w13739/w13739.pdf)
- Betting-against-beta: Frazzini & Pedersen (2014, JFE 111(1):1–25) [†]. Low-vol anomaly literature: Baker, Bradley & Wurgler (2011, FAJ) [†].

**Liquidity**
- Amihud (2002, J. Financial Markets 5(1):31–56, DOI 10.1016/S1386-4181(01)00024-6). Illiquidity is the average of |daily return| / dollar volume. Expected returns rise with illiquidity across stocks and over time, and the effect is stronger in small stocks. — [IDEAS/RePEc](https://ideas.repec.org:443/a/eee/finmar/v5y2002i1p31-56.html); [NYU archive](https://archive.nyu.edu/handle/2451/27420)
- Replication warning: in Hou-Xue-Zhang, 96% of "trading frictions" anomalies fail |t| ≥ 1.96 once microcaps are controlled with NYSE breakpoints and value weighting. — [IDEAS/RePEc RFS 2020](https://ideas.repec.org/a/oup/rfinst/v33y2020i5p2019-2133..html); [NBER w23394](https://www.nber.org/papers/23394)

**Information diffusion / economic links**
- Cohen & Frazzini (2008, JF 63(4):1977–2011, DOI 10.1111/j.1540-6261.2008.01379.x). With attention-constrained investors, prices do not promptly incorporate news about linked firms (customer → supplier). A long-short strategy earns monthly alphas above 150 bp, robust to FF3, liquidity, own- and industry-momentum controls. — [IDEAS/RePEc](https://ideas.repec.org/a/bla/jfinan/v63y2008i4p1977-2011.html); [AQR summary](https://www.aqr.com/Insights/Research/Journal-Article/Economic-Links-and-Predictable-Returns)
- Hong & Stein (1999, JF) gradual-information-diffusion model [†]. Hong, Lim & Stein (2000, JF): momentum is stronger in low-analyst-coverage stocks [†]. Hou (2007, RFS) intra-industry lead-lag from large to small firms [†].

**Stat arb / pairs**
- Gatev, Goetzmann & Rouwenhorst (2006, RFS 19(3):797–827). Pairs are formed by minimum distance between normalised prices. Over 1962–2002, average annualised excess returns reach up to 11%, typically above conservative transaction costs, though partly microstructure-driven. The authors attribute profits to temporary mispricing of close substitutes plus a common latent factor. The NBER draft reports up to 12% over 1962–1997, so the figure differs by version. — [EconPapers RFS](https://econpapers.repec.org/RePEc:oup:rfinst:v:19:y:2006:i:3:p:797-827); [NBER w7032](https://nber.org/papers/w7032)
- Avellaneda & Lee (2010, Quantitative Finance), "Statistical arbitrage in the US equities market" [†]. Residuals from PCA or sector-ETF regressions are modelled as an OU process and traded by s-score.

**Families not verified this session [†] (standard references)**
- Short-term reversal: Jegadeesh (1990, JF); Lehmann (1990, QJE).
- Value: Fama & French (1992, JF; 1993, JFE); Lakonishok, Shleifer & Vishny (1994, JF).
- Investment/asset growth: Cooper, Gulen & Schill (2008, JF); Titman, Wei & Xie (2004, JFQA).
- Accruals: Sloan (1996, The Accounting Review).
- PEAD: Ball & Brown (1968); Bernard & Thomas (1989, JAR).
- Analyst revisions: Chan, Jegadeesh & Lakonishok (1996, JF).
- Analyst dispersion: Diether, Malloy & Scherbina (2002, JF). High dispersion predicts low returns.
- Short interest: Dechow et al. (2001, JFE); Boehmer, Jones & Zhang (2008, JF).
- Options-implied: Cremers & Weinbaum (2010, JFQA) put-call parity deviations; Xing, Zhang & Zhao (2010, JFQA) volatility smirk; An, Ang, Bali & Cakici (2014, JF) implied-vol changes.
- Sentiment/news: Tetlock (2007, JF); Baker & Wurgler (2006, JF) sentiment index (anomalies are stronger after high sentiment, per Stambaugh, Yu & Yuan 2012, JFE).
- Volume: Gervais, Kaniel & Mingelgrin (2001, JF) high-volume return premium; Lee & Swaminathan (2000, JF) volume and momentum life cycle.
- Momentum crashes / regime: Daniel & Moskowitz (2016, JFE); Barroso & Santa-Clara (2015, JFE) volatility-managed momentum; Cooper, Gutierrez & Hameed (2004, JF) momentum depends on market state.

### Inferences
**Evidence-graded catalogue.** Grades: A = robust in multiple replication databases and international evidence; B = replicates but with small value-weighted magnitude or significant post-publication decay; C = fragile, microcap-driven or largely arbitraged. Grades are this researcher's synthesis of the replication literature (Section 2) plus background knowledge, not a published scale.

| Family | Economic rationale | Grade | Typical horizon / turnover | BRAIN template (illustrative, unverified) | Needs external work? |
|---|---|---|---|---|---|
| Cross-sectional momentum (12-1) | Underreaction / gradual diffusion; also crash risk | A– (crash-prone; decayed in US large caps) | Months; low–moderate turnover | `rank(ts_delay(close,21)/ts_delay(close,252)-1)` | No |
| Residual momentum | Removes factor timing noise from momentum | A– (but see Ehsani-Linnainmaa critique) | Months; low turnover | `rank(ts_sum(ts_regression(returns, mkt_ret, 252, rettype=0), 231))`, or simpler `group_neutralize(ts_sum(returns,231), industry)` | Factor returns as vector fields if available; otherwise industry demeaning approximates it |
| Industry momentum | Industry-level underreaction | A– | Months | `group_mean(ts_sum(returns,126), cap, industry)` then rank | No |
| Short-term reversal (1d–1m) | Liquidity provision / overreaction | A in gross terms, weak net of costs in large caps | Days; very high turnover | `-rank(ts_sum(returns,5))`, better `group_neutralize(-ts_sum(returns,5), subindustry)` | No; cost control (decay/hump) is essential |
| Overnight vs intraday split | Clientele tug-of-war (Lou-Polk-Skouras) | B (single strong paper plus follow-ups) | Days to months | `overnight = open/ts_delay(close,1)-1; intraday = close/open-1; rank(ts_sum(intraday,21)) - rank(ts_sum(overnight,21))` | No |
| Value (B/M, E/P, CF/P) | Risk (distress) or overextrapolation | B (weak 2007–2020 in US) | Quarters; low turnover | `group_rank(book_value/cap, industry)` | No |
| Gross profitability / RMW | Higher expected cash flows not priced | A | Quarters; low turnover | `group_rank((revenue-cogs)/assets, industry)` | No |
| Investment / asset growth (CMA) | q-theory: low-discount-rate firms invest more | A– | Annual; low turnover | `-group_rank(assets/ts_delay(assets,252)-1, industry)` | No |
| Accruals | Earnings-quality mispricing | B– (strong post-publication decay [†]) | Annual | `-rank((net_income-cfo)/assets)` | No |
| PEAD / SUE | Underreaction to earnings news | A– (decaying in large caps) | 1–3 months after announcement | `trade_when(days_from_last_change(eps)<63, rank(sue), -1)` or with `ts_backfill` | Event alignment needs earnings-date data |
| Analyst revisions | Underreaction to revisions | A– | Weeks–months | `rank(ts_delta(est_eps,21)/abs(ts_delay(est_eps,21)))` | Needs estimate dataset |
| Analyst dispersion | Short-sale constraints plus disagreement → overpricing | B | Months | `-rank(est_eps_std/abs(est_eps_mean))` | No |
| Low vol / IVOL | Leverage constraints, lottery preference | A– (IVOL partly a microcap / short-term-reversal effect [†]) | Months; low turnover | `-rank(ts_std_dev(returns,252))`; IVOL `-rank(ts_std_dev(ts_regression(returns, mkt_ret,252),63))` | No |
| Amihud illiquidity | Compensation for illiquidity | C in modern value-weighted universes | Months | `rank(ts_mean(abs(returns)/(volume*vwap),21))` | No, but usually a risk/conditioning variable, not an alpha |
| Volume / price patterns | Attention, liquidity shocks | B/C (many WQ-style short-horizon signals) | Days | `-ts_corr(rank(volume), rank(vwap), 10)` (101-Alphas style) | No |
| Short interest | Informed short sellers | A– where data is good | Weeks–months | `-rank(short_interest/sharesout)` | Needs dataset |
| Options-implied | Informed trading in options | B+ | Days–weeks | `rank(call_iv - put_iv)` or `-rank(iv_skew)` | Needs options dataset |
| Sentiment/news | Underreaction to tone | B | Days | `rank(ts_decay_linear(news_sentiment, 5))` | Needs dataset; NLP is done by the vendor |
| Economic links (customer-supplier) | Limited attention | A– (original), data-intensive | Month | Only if BRAIN provides a linked-return field. Otherwise not expressible: needs graph construction | **Yes** (link graph) |
| Pairs / stat arb | Temporary mispricing of close substitutes | B (profits fell after 1990s [†]) | Days–weeks | Cross-sectional approximation: `-group_neutralize(ts_zscore(close/ts_mean(close,60), 20), subindustry)` | **Yes** for pair selection, cointegration tests and OU fits |
| Regime-conditional | Anomaly payoff depends on state (sentiment, vol, market return) | B (conditioning is often overfit) | Varies | `trade_when(ts_rank(mkt_vol,252)<0.8, alpha, -1)` or `if_else(cond, a1, a2)` | Regime models (HMM) are external; simple thresholds can be done in BRAIN |

- Rationale for industry/subindustry neutralisation of most fundamental signals: industry-level differences in accounting ratios (e.g., asset intensity) are mostly not mispricing. Industry-neutral versions are standard in Finding Alphas-style workflows and keep momentum free of industry bets unless industry momentum is the target.
- Short-horizon price/volume signals make up the bulk of the 101 Alphas (holding period 0.6–6.4 days, see Section 3). They decay fastest and are the most costly to trade. Fundamental signals have low turnover and low correlation with them, so combining the two kinds is valuable.

### Gaps
- No full texts were read, so value-weighted Sharpe ratios and post-2000 performance for each family are not quoted here. jkpfactors.com and openassetpricing.com provide per-factor statistics and should be used to fill these in.
- No source was found on which of these anomalies remain profitable inside BRAIN's own universes (TOP3000, TOP1000, etc.) after BRAIN's cost model.
- Regime-conditioning evidence, such as Stambaugh-Yu-Yuan and Daniel-Moskowitz, was not verified this session.

---

## 2. Replication evidence and post-publication decay (how to weight the literature)

### Takeaway
Two camps disagree on how much of the anomaly literature replicates. Hou-Xue-Zhang (65% fail) are pessimistic. Jensen-Kelly-Pedersen (about 82% replicate) and Chen-Zimmermann (98% of clearly significant predictors reproduce) are optimistic. Much of the difference comes from methodology (value weighting with microcaps removed versus a Bayesian or equal-weighted approach), not from disagreement about the facts. All three agree that out-of-sample returns are lower; McLean-Pontiff measure about 26% lower out of sample and 58% lower post-publication. For BRAIN, expect a published anomaly to deliver well under half of its in-paper Sharpe ratio, and prefer large-cap-robust, value-weighted-robust signals.

### Cited Findings
- **Hou, Xue & Zhang (2020, RFS 33(5):2019–2133), "Replicating Anomalies."** Of 452 anomalies, 65% (including 96% of trading-frictions anomalies) fail |t| ≥ 1.96 with NYSE breakpoints and value-weighted returns. At a multiple-testing hurdle of t ≥ 2.78, 82% fail. Replicated anomalies have much smaller magnitudes than originally reported. The 2017 working paper describes "widespread p-hacking." — [IDEAS/RePEc](https://ideas.repec.org/a/oup/rfinst/v33y2020i5p2019-2133..html); [NBER w23394](https://www.nber.org/papers/23394)
- **Jensen, Kelly & Pedersen (2023, JF 78(5)), "Is There a Replication Crisis in Finance?"** Using a Bayesian model and a global dataset (153 factors, 93 countries), they find most factors replicate, cluster into 13 themes, and hold up out-of-sample. A large number of factors strengthens the evidence rather than weakening it. — [NBER w28432](https://www.nber.org/papers/w28432); [CBS publisher version](https://research-api.cbs.dk/ws/portalfiles/portal/95651880/theis_ingerslev_jensen_et_al_is_there_a_replication_crisis_in_finance_publishersversion.pdf)
- A secondary summary puts the JKP Bayesian replication rate at 82.4% versus about 35% for HXZ. — [Alpha Architect](https://alphaarchitect.com/2024/11/factors-are-global-respectable-and-repeatable/) (secondary source)
- **Chen & Zimmermann (2022, Critical Finance Review 11(2):207–264, DOI 10.1561/104.00000112), "Open Source Cross-Sectional Asset Pricing."** They cover 319 characteristics. Reproduced t-stats regress on the originals with slope 0.90 and R² 83%, and 98% of the 180 clearly significant predictors reproduce with t > 1.96. Data and code are open (openassetpricing.com). — [Federal Reserve FEDS page](https://www.federalreserve.gov/econres/feds/open-source-cross-sectional-asset-pricing.htm); [SSRN 3604626](https://papers.ssrn.com/abstract=3604626)
- **McLean & Pontiff (2016, JF 71(1):5–32).** Across 97 predictors, returns are 26% lower out-of-sample and 58% lower post-publication. The 26% is an upper bound on data mining; the additional ~32 percentage points is attributed to investors trading on the published result. — [EconPapers](https://econpapers.repec.org/RePEc:bla:jfinan:v:71:y:2016:i:1:p:5-32); [CFA Digest](https://rpc.cfainstitute.org/research/cfa-digest/2016/06/does-academic-research-destroy-stock-return-predictability-digest-summary)
- Chinese A-shares: Li, Liu, Liu & Wei (2024, Management Science 70(8):5066–5090) find that 83.37% of 469 anomaly variables do not produce significant high-minus-low quintile raw spreads. — [EconPapers](https://econpapers.repec.org/RePEc:inm:ormnsc:v:70:y:2024:i:8:p:5066-5090)
- Multiple-testing hurdle t > 3.0: Harvey, Liu & Zhu (2016, RFS), "…and the Cross-Section of Expected Returns" [†].

### Inferences
- **Use for research-engine priors.** Use HXZ's value-weighted, NYSE-breakpoint test as a conservative screen for whether a hypothesis is worth simulating at all. Use JKP themes (13 clusters) to diversify the hypothesis queue across themes rather than piling into one. Use Chen-Zimmermann code to obtain exact signal definitions.
- **Size of the decay haircut.** A haircut of roughly 50–60% on in-paper performance is consistent with McLean-Pontiff. Signals in the "trading frictions" category deserve the most scepticism as standalone alphas.
- **Methodology disagreements.** The conflict between HXZ and JKP/CZ is real but explicable: equal- versus value-weighting, microcap treatment and Bayesian shrinkage. BRAIN's large-cap universes (TOP1000/TOP3000) make HXZ's value-weighted, microcap-light results more relevant.

### Gaps
- The exact JKP published-version replication percentage was not verified from the primary source. The 82.4% figure comes from a secondary summary.
- The list of the 13 JKP themes was not retrieved.

---

## 3. Kakushadze "101 Formulaic Alphas" and follow-ups

### Takeaway
"101 Formulaic Alphas" (Kakushadze, Lauprete & Tulchinsky, Wilmott 2016) publishes 101 real WorldQuant alphas. They are mostly price/volume signals with average holding periods of 0.6–6.4 days and low average pairwise correlation (15.9% mean, 14.3% median). They are the closest public template for BRAIN expressions. Kakushadze's follow-ups give the math for combining many such alphas cheaply (cost linear in N) and for building risk/industry models from returns.

### Cited Findings
- Authors are Kakushadze, Lauprete and Tulchinsky (arXiv:1601.00991; Wilmott Magazine 2016, issue 84). The paper gives explicit formulas for 101 real-life, mostly price/volume trading alphas, and notes they are proprietary to WorldQuant LLC and used with its permission. — [IDEAS/RePEc](https://ideas.repec.org/p/arx/papers/1601.00991.html); [arXiv](https://arxiv.org/abs/1601.00991); [BL catalogue](https://eld.bl.uk/catalog/100075473286_0x000001)
- Average holding period ranges from about 0.6 to 6.4 days. Average pairwise correlation is 15.9% (median 14.3%). Turnover has poor explanatory power for alpha correlations. — [arXiv abstract via search](https://www.arxiv.org/abs/1601.00991); [HedgeFundAlpha summary](https://hedgefundalpha.com/strategies/101-formulaic-alphas/)
- **Kakushadze & Yu, "How to Combine a Billion Alphas"** (J. Asset Management 18(1) (2017) 64–80; arXiv:1603.05937). The algorithm computes optimal alpha weights with cost linear in the number of alphas N. It needs no principal components, no large-matrix inversion and no iterations. — [Springer](https://link.springer.com/article/10.1057/s41260-016-0004-9); [EconPapers](https://econpapers.repec.org/paper/arxpapers/1603.05937.htm)
- **Kakushadze & Yu, "Statistical Industry Classification"** (Journal of Risk & Control 3(1) (2016) 17–65; arXiv:1607.04883; SSRN 2802753). Industry classifications are built from returns (clustering) instead of fundamentals. They still underperform heterotic risk models based on BICS. The follow-up "Machine Learning Risk Models" (arXiv:1903.06334) finds statistical-industry-based risk models beat pure statistical (PCA) models but trail fundamental-industry models. The paper is **not** in the Journal of Risk Model Validation, as is sometimes assumed. — [EconPapers](https://econpapers.repec.org/RePEc:rmk:rmkjrc:v:3:y:2016:i:1:p:17-65); [IDEAS](https://ideas.repec.org/p/arx/papers/1607.04883.html); [ML risk models](https://arxiv.org/pdf/1903.06334)
- **Chinese markets.** No peer-reviewed replication of the 101 alphas on A-shares was found. The closest is a 2025 preprint (Peng) that reproduces all 101 on SSE/SZSE, filtering on 2020–2023 and backtesting 2023–2025 under simplifying assumptions. Its peer-review status is unknown. — [Peng preprint](https://jppeng-123.github.io/pdf/Multi_Alpha_Vol_Driven_Trading_Strategy.pdf)
- Kakushadze's other papers, "Worldwide Equity Risk Factor Models" (Kakushadze & Yu, 2017, J. Risk) and "Heterotic Risk Models" (Wilmott 2015) [†], cover building multi-factor risk models across many countries.

### Inferences
- **Structure and operator vocabulary.** The 101 alphas use a small operator set: `rank`, `delay`, `delta`, `correlation`, `covariance`, `scale`, `signedpower`, `decay_linear`, `ts_min/ts_max`, `ts_argmax/ts_argmin`, `ts_rank`, `sum`, `product`, `stddev`, `indneutralize`, plus ternary conditions. Inputs are open/high/low/close/vwap/volume/returns/adv{d}/cap/IndClass [† — operator list from background knowledge of the appendix]. These map almost one-to-one onto BRAIN: `ts_delay`, `ts_delta`, `ts_corr`, `ts_covariance`, `scale`, `signed_power`, `ts_decay_linear`, `ts_arg_max`, `ts_rank`, `ts_sum`, `ts_product`, `ts_std_dev`, `group_neutralize`, `if_else` / `trade_when`.
- **Typical recipes.**
  - Rank-correlation of price and volume, e.g., Alpha#6 ≈ `-ts_corr(open, volume, 10)` [†].
  - Short-term reversal conditioned on volume or volatility.
  - Decayed and industry-neutralised combinations.
  - Signals are almost always cross-sectionally ranked before and after time-series operators. This makes them robust to outliers and scale, but it throws away magnitude information.
- **Lesson for a research engine.** Low pairwise correlation (~16%) among 101 short-horizon alphas shows that diversity comes from different functional forms, inputs and windows, not only from different economic themes. That is why BRAIN rewards low self-correlation. It also means many alphas are needed to get breadth.
- **"Combine a billion alphas"** is outside BRAIN's expression language. It belongs to combination/portfolio construction (the platform's SuperAlpha layer or an external engine). Its practical lesson: regress alpha returns on a low-dimensional structure (cluster or factor demeaning) rather than inverting an N×N alpha covariance.
- **Statistical industry classification.** BRAIN supplies fundamental groupings (sector/industry/subindustry) and may offer statistical or cluster group fields. If not, clusters computed externally can only be used if they can be uploaded as a group field. Do not assume upload is possible. Kakushadze's evidence suggests fundamental industries are the better default anyway.

### Gaps
- The exact operator list from the 101-Alphas appendix was not re-verified, because the arXiv PDF was blocked.
- Kakushadze's "Worldwide Equity Risk Factor Models" and "Heterotic Risk Models" were not verified this session.
- No out-of-sample performance study of the 101 alphas in US equities after 2016 was found.

---

## 4. Tulchinsky et al., *Finding Alphas* (WorldQuant), key principles

### Takeaway
*Finding Alphas: A Quantitative Approach to Building Trading Strategies* (Tulchinsky et al., Wiley, 1st ed. 2015 [†], 2nd ed. Oct 2019, ISBN 9781119571216) is WorldQuant's practitioner guide. The second edition adds chapters on alpha correlation, controlling biases and machine learning, and includes a section on WebSim, BRAIN's predecessor. Its principles amount to: many weak, uncorrelated alphas plus rigorous out-of-sample discipline beat a few strong ones.

### Cited Findings
- The 2nd edition (Wiley, 2019; ~320 pp; ISBN 9781119571216) has "significant changes and updates," with new chapters on alpha correlation, controlling biases and machine learning. It is structured in five parts, including a WebSim section and "A Final Word." It is an edited volume with chapters by WorldQuant contributors. — [O'Reilly](https://www.oreilly.com/library/view/finding-alphas-2nd/9781119571216/); [British Library](https://eld.bl.uk/catalog/019534008); [TAMU catalogue](https://libcat.library.tamu.edu/Record/in00004094903)

### Inferences (principles from background knowledge [†], consistent with the BRAIN platform design; not verified page-by-page)
- An alpha is defined as a vector of weights across instruments, rebalanced daily, judged by Sharpe ratio, turnover, drawdown, fitness and correlation to existing alphas.
- Ideas come from economic intuition, papers or data, then an expression, a simulation and an out-of-sample check. Overfitting is the main enemy: prefer few parameters, round window lengths, and consistency across universes, regions and time.
- Neutralisation (market/sector/industry) removes unintended bets.
- Turnover must be controlled with decay or hump-style smoothing, because costs scale with turnover.
- Low correlation with the existing pool is as valuable as standalone Sharpe. The fundamental law motivates this: many uncorrelated weak signals increase breadth.
- Alphas decay, so research is a continuous pipeline.
- Recommended: obtain the 2nd edition's chapter list to confirm which of these themes appear explicitly.

### Gaps
- The book's specific quantitative rules of thumb, such as fitness formula thresholds, were not verified. BRAIN's own documentation defines fitness, approximately Sharpe × sqrt(|returns| / max(turnover, 0.125)) [†]. Check on the platform.

---

## 5. Mathematical/statistical methods: purpose, BRAIN-expressibility, value

### Takeaway
Methods that directly improve an alpha are mostly expressible in BRAIN: cross-sectional normalisation, robust statistics, neutralisation/residualisation, decay/turnover control, and simple conditioning. Methods that diagnose, select or combine alphas belong in the external research engine: IC/ICIR and decay analysis, PCA/statistical factors, covariance shrinkage, mutual information, stationarity/cointegration tests, HMM regimes, and Bayesian shrinkage. Several "sophisticated" tools give little benefit per unit of complexity for daily cross-sectional equity alphas; see the flags in the table.

### Cited Findings
- **Fundamental law (Grinold 1989, JPM; Grinold & Kahn, *Active Portfolio Management*).** IR ≈ IC × √breadth, where breadth is the number of independent bets per year. The Clarke-de Silva-Thorley extension adds a transfer coefficient: IR = TC × IC × √N. — [CFA Institute technical appendix](https://www.cfainstitute.org/-/media/documents/support/programs/cfa/technical-append-to-analysis-of-active-portfolio-mgmt.pdf); [arXiv physics/0601166](https://arxiv.org/pdf/physics/0601166v2)
- **Caveats on the fundamental law.** IC and breadth are not independent; loosening thresholds raises breadth but lowers IC — [Quant 4.0, arXiv 2301.04020](https://arxiv.org/pdf/2301.04020). The 1989 theory assumes constant cross-sectional IC, which is unrealistic — [J. Asset Management 2022](https://link.springer.com/article/10.1057/s41260-022-00295-9)
- **Ledoit & Wolf (2004, JPM 30(4):110–119, DOI 10.3905/jpm.2004.110).** The sample covariance matrix's estimation error is exactly what perturbs mean-variance optimisers. Shrinking toward a structured target, with an analytically optimal intensity, reduces tracking error and substantially raises realised IR. — [IDEAS/RePEc](https://ideas.repec.org/p/upf/upfgen/691.html); [UPF working paper](https://econ-papers.upf.edu/papers/691.pdf)
- **BRAIN operator semantics** (third-party reproductions, unverified against official docs):
  - `ts_regression(y, x, d, lag=0, rettype=0)` returns, by `rettype`, the residual (default), intercept, slope, fitted value or R²; the numbering may differ on BRAIN.
  - `trade_when(cond, alpha, exit_cond)` holds or updates the alpha only when the condition holds.
  - `group_neutralize(x, group)` demeans within groups such as market/sector/industry/subindustry, and groups can be combined with `group_cartesian_product`.
  - `vector_neut(x, y)` makes x orthogonal to y.
  - — [phandas operators guide](https://phandas.readthedocs.io/guide/operators_guide.html); [Scribd BRAIN operator printout](https://www.scribd.com/document/1055083126/Operators); [Market-Dependent Communication in Multi-Agent Alpha Generation, arXiv 2511.13614](https://arxiv.org/pdf/2511.13614)

### Inferences: method catalogue

| Method | Research purpose | In BRAIN? | Template / note | Value flag |
|---|---|---|---|---|
| Cross-sectional rank | Removes scale and outliers; makes signals comparable and combinable | Yes: `rank(x)` | Default first and last step | Essential |
| z-score / scale | Keeps magnitude information (unlike rank) | Yes: `zscore(x)`, `scale(x)`, `group_zscore` | Prefer after winsorising | Essential |
| Winsorisation / truncation | Robustness to bad ticks and accounting outliers | Yes: `winsorize(x, std=4)` [†]; platform truncation setting | — | Essential |
| Robust statistics (median, MAD, rank-correlation) | Outlier-resistant estimates | Partly: `ts_rank`, rank-then-`ts_corr`, `ts_median` [†] | 101-Alphas pattern `ts_corr(rank(a), rank(b), d)` ≈ Spearman-like | High |
| Group demeaning (neutralisation) | Removes market/sector/industry bets; turns a raw characteristic into within-industry mispricing | Yes: `group_neutralize`, `group_rank`, platform neutralisation setting | Choose the group level to match the hypothesis | Essential |
| Regression residualisation | Removes exposure to a specific factor (beta, size, momentum) | Yes: `ts_regression(..., rettype=residual)` for time-series; `vector_neut` / `regression_neut` [†] for cross-section | e.g., `vector_neut(alpha, rank(cap))` removes the size tilt | High |
| Residual returns (factor-adjusted) | Residual momentum, IVOL, stat-arb | Partial: needs a market/factor return field; `ts_regression(returns, group_mean(returns, cap, market), 252)` | Full FF/PCA residuals are better computed externally | High |
| IC, rank IC, ICIR | Measures predictive power independently of portfolio construction; a cheap screen before simulation | **External**, although BRAIN reports Sharpe/returns that correlate with it | IC_t = corr(rank(signal_t), rank(ret_{t+1})); ICIR = mean/std | Essential diagnostic |
| IC decay curve (IC vs horizon) | Finds the natural holding period; sets decay windows | **External** | Choose `ts_decay_linear` window ≈ half-life | Essential |
| Signal autocorrelation / turnover | Predicts trading cost; turnover ≈ 1 − autocorrelation of weights | External diagnosis; control in BRAIN (`ts_decay_linear`, `ts_mean`, `hump` [†], decay setting) | Smooth until IC loss < cost saving | Essential |
| EMA / linear decay filtering | Low-pass filter that reduces turnover and noise | Yes: `ts_decay_linear`, `ts_decay_exp_window` [†], `ts_mean` | — | Essential |
| Hump / trade thresholds (no-trade band) | Cuts small, costly rebalances | Yes: `hump(x, 0.01)` [†]; `trade_when` | Carver-style buffering is the same idea | High |
| Fundamental law (IC·√breadth) | Ex-ante budgeting: weak but broad and uncorrelated beats strong but narrow | Conceptual / external | Explains BRAIN's emphasis on low self-correlation | Essential (conceptual) |
| PCA / statistical risk factors | Hidden common factors; residualisation for stat arb; crowding diagnosis of the alpha pool | **External** (BRAIN may offer pre-computed risk-model neutralisation settings [†]) | Use PCA on alpha PnL to find redundant clusters in your own pool | High for the alpha pool; moderate for stock returns |
| Factor decomposition of alpha PnL | Checks whether the "alpha" is really known beta, size, value or momentum | External (regress alpha PnL on FF/JKP factors) | Kenneth French library / jkpfactors for factor returns | Essential |
| Covariance shrinkage (Ledoit-Wolf) | Stable covariance for alpha combination or optimisation | **External** | Use when combining more than ~20 alphas with limited history | High for combination; N/A inside expressions |
| Mutual information / entropy | Detects nonlinear dependence (e.g., U-shaped payoff) missed by IC | External | Rarely worth it: with daily cross-sections, MI estimators are noisy. A quantile (decile) return plot gives the same insight more cheaply | **Sophistication with little benefit** unless screening very many nonlinear transforms |
| Stationarity tests (ADF, KPSS) | Ensures a raw input (e.g., price levels) won't create spurious signals | External | Mostly unnecessary if you rank cross-sectionally and use returns/ratios; useful for checking raw fundamental fields with trends | Low–moderate |
| Cointegration (Engle-Granger, Johansen) | Pair/basket selection for stat arb | **External** | BRAIN is cross-sectional; true pairs need a pair list. Approximation: subindustry-demeaned price-ratio z-scores | Moderate. GGR's simple distance method performed comparably [†] |
| OU / half-life estimation | Calibrates mean-reversion windows | External, or approximated with `ts_regression(ts_delta(x,1), ts_delay(x,1), d, rettype=slope)` | Half-life = −ln2/slope | Moderate |
| Bayesian shrinkage of signal estimates | Shrinks noisy per-stock coefficients (e.g., stock-specific betas, analyst forecasts) toward a group prior | Partially: `alpha*w + group_mean(alpha)*(1−w)` is James-Stein-like | Vasicek-style beta shrinkage is expressible | Moderate–high; cheap to do |
| Shrinkage of alpha Sharpe estimates (deflated Sharpe, multiple testing) | Corrects for selection among many trials | **External** | Harvey-Liu-Zhu t > 3 [†]; Bailey & López de Prado deflated Sharpe [†] | Essential for an automated engine that generates many expressions |
| Regime detection (HMM, Markov switching) | Conditions signal weights on state | External fit. In BRAIN, only threshold rules: `trade_when`, `if_else` on `ts_rank(market_vol)` | Volatility-quantile regimes give most of the benefit | **HMM is often sophistication without benefit**: few regime transitions mean few effective observations and overfit risk. Prefer 1–2 parameter thresholds |
| Conditional signals (interaction terms) | Signal works better where the theory says it should (e.g., momentum in low-coverage stocks) | Yes: `alpha * rank(conditioner)`, `group_rank` within buckets, `bucket()` [†] groups | — | High when theory-driven, overfit-prone when mined |
| Machine-learning combination | Nonlinear combination of many alphas | External (or BRAIN SuperAlpha layer [†]) | Must use walk-forward validation | Moderate. Linear combination with shrinkage is usually competitive |

- **Recommended split.** Inside BRAIN, express *what the signal is*: normalisation, neutralisation, residualisation, smoothing, simple conditioning. Outside BRAIN (the research engine), decide *which signals to try and keep*: IC and decay screens, factor-exposure regressions, correlation clustering of the alpha pool, multiple-testing correction, and combination with shrinkage.
- **Turnover-cost control** (decay/hump) is the single highest-return "math" step for short-horizon alphas. 101 Alphas' 0.6–6.4-day holding periods imply very high turnover.

### Gaps
- Exact signatures, and in some cases existence, for `winsorize`, `hump`, `regression_neut`, `bucket`, `ts_decay_exp_window` and `ts_median` on BRAIN were not verified from official documentation.
- No study was found that quantifies the benefit of mutual-information screening for equity alphas; the "low benefit" flag is a reasoned judgement.
- Whether BRAIN offers statistical/PCA risk-factor neutralisation options was not verified.

---

## 6. Practitioner frameworks: Chan, Carver, Fama-French, Grinold-Kahn

### Takeaway
Carver supplies the most transferable engineering for alpha combination: forecast scaling to an average absolute value of 10, caps at ±20, a diversification multiplier, and "handcrafted" correlation-based weights. Chan supplies mean-reversion and regime tests (ADF, Hurst, half-life, cointegration). Fama-French and the Kenneth French library supply the factor benchmarks to residualise against. Grinold-Kahn supply the IC/breadth/transfer-coefficient accounting.

### Cited Findings
- **Carver forecast scalar.** Raw forecasts are multiplied so that their average absolute value is about 10, and capped near ±20. The scalar should be estimated by pooling across instruments with an expanding window, because short strong-trend samples bias it. — [Carver blog, pysystemtrade forecast scalars](https://qoppac.blogspot.com/2016/01/pysystemtrader-estimated-forecast.html)
- **Carver forecast diversification multiplier.** Combining imperfectly correlated forecasts lowers their dispersion, so the combination is rescaled by target vol / combined vol. Example: two assets with 0.5 correlation have 8.66% portfolio vol instead of 10%, giving a multiplier of 10/8.66 ≈ 1.15. — [Systematic Trading review](https://the7circles.uk/?p=24066); [CXO Advisory notes](https://www.cxoadvisory.com/big-ideas/a-few-notes-on-systematic-trading)
- A practitioner reported that the book's printed scalars did not reproduce on their own data, so recompute scalars on your own data. — [EliteTrader thread](https://elitetrader.com/et/threads/systematic-trading-confusion-on-ewmac-rule-example.390031/latest) (anecdotal)
- **Grinold-Kahn.** Fundamental law and transfer coefficient, as in Section 5. — [CFA Institute appendix](https://www.cfainstitute.org/-/media/documents/support/programs/cfa/technical-append-to-analysis-of-active-portfolio-mgmt.pdf)
- **Ernest Chan.** *Quantitative Trading* (2008) and *Algorithmic Trading: Winning Strategies and Their Rationale* (Wiley, 2013) [†] cover ADF/Hurst/variance-ratio tests, OU half-life, Johansen cointegration for baskets, and cross-sectional mean reversion of stocks (e.g., the Khandani-Lo-style linear long-short reversal). Not verified this session.
- Grinold-Kahn's "alpha = volatility × IC × score" refinement rule [†] converts a z-scored signal into expected-return units. It is conceptually the same as Carver's forecast scaling.

### Inferences
- **Carver's scaling maps onto BRAIN's pipeline.** BRAIN already normalises positions (unit book size per alpha), so per-alpha forecast scaling is implicit. The diversification-multiplier and handcrafting ideas apply to the research engine's combination step. Handcrafting groups alphas into correlation clusters, weights roughly equally within a cluster, then weights the clusters; this is robust where estimated optimisation weights are noisy. It is the practical counterpart of Kakushadze-Yu's "regress on clusters" combination.
- **Fama-French.** Regress each candidate alpha's daily PnL on Mkt, SMB, HML, RMW, CMA, plus UMD and short-term reversal factors from the French library (daily) to measure "new" alpha versus repackaged factors. Inside BRAIN, the analogue is neutralising to size/momentum/beta proxies (e.g., `vector_neut(alpha, rank(cap))`).
- **Chan's tests** are external diagnostics. They pick windows for mean-reversion alphas (half-life → `ts_mean`/`ts_zscore` window) and reject non-mean-reverting spreads.

### Gaps
- Carver's book text (*Systematic Trading*, Harriman House, 2015 [†]) and his "handcrafting" papers/blog posts were not directly verified.
- Chan's books were not verified this session.

---

## 7. Alpha decay, crowding and capacity (platform-level considerations)

### Takeaway
Published anomalies lose roughly half their return after publication, and short-horizon price/volume alphas are the most crowded and cost-sensitive. A BRAIN-style research engine should (a) haircut paper results, (b) favour low-correlation, theory-backed signals with controlled turnover, (c) monitor correlation to the existing pool and to known factors as crowding proxies, and (d) recognise that capacity falls with turnover and with reliance on small/illiquid names.

### Cited Findings
- Post-publication returns are 58% lower and out-of-sample returns 26% lower, which is evidence that informed trading arbitrages anomalies away. — [EconPapers McLean-Pontiff](https://econpapers.repec.org/RePEc:bla:jfinan:v:71:y:2016:i:1:p:5-32)
- Lou-Polk-Skouras argue that the opposite-signed overnight and intraday profits of strategy clienteles should weaken the strategies, and that the smoothed overnight-intraday spread forecasts strategy performance. This can serve as a crowding/timing indicator. — [LSE Research Online](https://researchonline.lse.ac.uk/id/eprint/87481)
- Trading-friction anomalies largely vanish under value weighting (96% fail), so their capacity is very limited. — [IDEAS/RePEc HXZ](https://ideas.repec.org/a/oup/rfinst/v33y2020i5p2019-2133..html)
- 101 Alphas have 0.6–6.4-day holding periods and low mutual correlation. — [arXiv 1601.00991](https://www.arxiv.org/abs/1601.00991)
- Gatev et al. note that part of pairs-trading profit may be microstructure-driven. — [NBER w7032](https://nber.org/papers/w7032)
- Related literature [†]:
  - Khandani & Lo (2007/2011), "What happened to the quants in August 2007?" Crowded stat-arb unwind.
  - Lou & Polk "comomentum" (crowding measure from abnormal return correlation among momentum stocks).
  - Novy-Marx & Velikov (2016, RFS), "A Taxonomy of Anomalies and Their Trading Costs." Most anomalies with monthly turnover above ~50% do not survive costs.
  - Frazzini, Israel & Moskowitz, "Trading Costs" (2018) on real execution costs and capacity.

### Inferences
- **Crowding proxies computable in the engine:**
  1. Correlation of a new alpha's PnL to the existing pool and to public factor returns.
  2. A rise in the factor's own pairwise return correlation (comomentum-style).
  3. A compressed valuation spread between long and short legs.

  Inside BRAIN, the platform's self-correlation and product-correlation checks act as the first-line crowding filter.
- **Capacity:**
  - Capacity scales with average daily volume in the names traded and falls with turnover.
  - Rank-based, cap-unweighted alphas over TOP3000 put weight into small names, so test robustness on TOP1000/TOP500 or with `rank(cap)` conditioning.
  - Lower-turnover fundamental alphas carry more capacity per unit of Sharpe.
- **Decay management:**
  - Expect short-horizon price/volume alphas to have the shortest alpha half-lives.
  - Maintain continuous research throughput.
  - Prefer signals using newer or less-mined datasets (options, short interest, news, supply chain). These sit in families where publication-driven arbitrage is less complete, though evidence for this specific claim was not located this session.

### Gaps
- No public data was found on BRAIN-specific alpha decay rates or on how WorldQuant measures crowding internally.
- Novy-Marx-Velikov cost results, Khandani-Lo and Lou-Polk comomentum were not verified this session.
