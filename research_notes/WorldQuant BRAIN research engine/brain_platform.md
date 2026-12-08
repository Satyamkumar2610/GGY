# WorldQuant BRAIN Platform: Verified Fact Base (as of Dec 2026)

**Evidence labels used throughout**
- **[A]** Officially documented by WorldQuant. Most [A] items come from the in-platform Learn/Documentation pages (`platform.worldquantbrain.com/learn/documentation/...`). Those pages need a login, and this session's network blocked worldquantbrain.com, worldquant.com, medium.com and arxiv.org. The [A] text was therefore read from a **third-party verbatim mirror**, the [brain-mcp-docs repo](https://github.com/Lovevaishnav0020/brain-mcp-docs). Its last commit is **2026-06-28**, and its `_discovery.json` says it was pulled from the platform's `/tutorial-pages/{pid}` endpoint. Each page keeps its original `_Source:` URL, and those URLs are cited below. **Caveat:** this content reflects the docs as of about June 2026 and was not re-checked against the live platform. Anything WorldQuant changed between July and December 2026 is not captured. Treat [A] as "official text, mirrored ≤ Jun 2026".
- **[B]** Experimentally observed or reported by users: public GitHub clients, error strings seen in logs, user notes.
- **[C]** Community assumption, folklore, or secondary summaries.
- **[D]** Unverified or unsupported, or sources conflict.

**Recommended verification channels.** These are all legitimate and authenticated, and none bypasses access controls.
1. `OPTIONS https://api.worldquantbrain.com/simulations` returns the allowed values for every setting (regions, universes, neutralizations, etc.) for *your* account [A].
2. `GET /authentication` returns your `permissions` list, e.g. `MULTI_SIMULATION` [A].
3. The `X-Ratelimit-*` response headers on `POST /simulations` [A].
4. `GET /alphas/{id}/check`, whose `checks[]` array holds the name, result, limit and value of each test [B: structure observed in clients].
5. The in-platform Learn pages, FAQ (support.worldquantbrain.com), the Genius dashboard, and the Terms and Conditions page (`/profile/agreements`).

---

## 1. Alpha expression language (Fast Expression), data types, operators, level restrictions

### Takeaway
BRAIN's main language is "Fast Expression" (`language: "FASTEXPR"`). It is a proprietary, functional, single-output DSL. It supports `;`-separated assignments, `/* */` comments and the ternary `?:`, and has no functions or classes. Data fields come in three types: **matrix**, **vector** (which must be reduced with `vec_*` operators) and **group** (inputs to `group_*` operators). Operator access is tiered by Genius level: Gold consultants get 45% of operators, Expert 63%, Master 78% and Grandmaster 100%. A **Python Alpha** language was added in 2025–26 and is in the mirror by June 2026. No official expression-length or complexity limit was found.

### Cited Findings
- [A] Fast Expression is "a proprietary programming language used by WorldQuant BRAIN". Expressions contain data fields, operators and numbers. `/* ... */` makes block comments, `;` separates statements, and "the last sentence of the entire expression is the Alpha expression". "Fast expression does not have classes, objects, pointers, or functions." — [Intro to BRAIN Expression Language](https://platform.worldquantbrain.com/learn/documentation/discover-brain/introduction-brain-expression-language) (mirror: [brain-mcp-docs](https://github.com/Lovevaishnav0020/brain-mcp-docs/blob/main/introduction-brain-expression-language.md))
- [A] The ternary and `is_nan` are valid syntax, as in the official example `is_nan(ts_zscore(etz_eps, 252)) ? ts_zscore(est_eps, 252) : ts_zscore(etz_eps, 252)`. — [Simulation Settings](https://platform.worldquantbrain.com/learn/documentation/create-alphas/simulation-settings)
- [A] **Matrix** fields have "just one value of every date and instrument" (e.g. close, returns, cap). **Vector** fields have "more than one value for every date and instrument" and "have to be converted into matrix data fields using vector operators … Otherwise, an error message will be returned." — [Understanding Data](https://platform.worldquantbrain.com/learn/documentation/understanding-data/data)
- [A] The vector→matrix operators are: `vec_avg, vec_choose(x,nth=k), vec_count, vec_ir, vec_kurtosis, vec_max, vec_min, vec_norm, vec_percentage(x,percentage=0.5), vec_powersum(x,constant=2), vec_range, vec_skewness, vec_stddev, vec_sum`. Example vector fields: `nws12_afterhsz_1_minute` (news) and `scl15_d1_sentiment` (consultant-only). — [Vector Data Fields](https://platform.worldquantbrain.com/learn/documentation/understanding-data/vector-datafields)
- [A] **Group** fields (sector, industry, subindustry, exchange, in dataset `pv1`; more under the `type == 'group'` filter in Data Explorer) are inputs to group operators. Custom groups can be made with `bucket(rank(assets), range="0.1, 1, 0.1")`. `densify()` is recommended before group use, and `group_cartesian_product(industry, country)` supports double neutralization. — [Group Data Fields](https://platform.worldquantbrain.com/learn/documentation/understanding-data/group-data-fields); [Double Neutralization](https://platform.worldquantbrain.com/learn/documentation/advanced-topics/neut-users)
- [A] Official operator inventory. This is the full list valid in SuperAlpha combo expressions, which "use most of the same operators as Alpha expressions":
  - Arithmetic and math: abs, add, subtract, multiply, divide, inverse, log, exp, power, signed_power, sqrt, sign, s_log_1p, sigmoid, tanh, arc_sin/cos/tan, floor, ceiling, round, round_down, frac, max, min, negate, reverse, purify.
  - Logical: and, or, not, equal, greater, less, if_else, is_nan, is_not_nan, is_finite, is_not_finite, nan_mask, nan_out, to_nan.
  - Time series: ts_arg_max, ts_arg_min, ts_av_diff, ts_backfill, ts_co_kurtosis, ts_co_skewness, ts_corr, ts_count_nans, ts_covariance, ts_decay_exp_window, ts_decay_linear, ts_delay, ts_delta, ts_entropy, ts_ir, ts_kurtosis, ts_max, ts_max_diff, ts_mean, ts_median, ts_min, ts_min_diff, ts_min_max_cps, ts_min_max_diff, ts_moment, ts_partial_corr, ts_percentage, ts_poly_regression, ts_product, ts_quantile, ts_rank, ts_rank_gmean_amean_diff, ts_regression, ts_returns, ts_scale, ts_skewness, ts_std_dev, ts_step, ts_sum, ts_theilsen, ts_triple_corr, ts_vector_neut, ts_vector_proj, ts_weighted_decay, ts_zscore.
  - Cross-sectional: rank, zscore, scale, scale_down, normalize, quantile, winsorize, truncate, rank_by_side, rank_gmean_amean_diff, one_side, left_tail, right_tail, tail, clamp, filter, keep, kth_element, regression_neut, regression_proj, vector_neut, vector_proj.
  - Group: group_backfill, group_count, group_extra, group_max, group_mean, group_median, group_min, group_neutralize, group_normalize, group_percentage, group_rank, group_scale, group_std_dev, group_sum, group_vector_neut, group_vector_proj, group_zscore, bucket, densify.
  - Transformational and special: trade_when, hump, hump_decay, jump_decay, days_from_last_change, last_diff_value, pasteurize, position_safeguard, inst_pnl, inst_tvr, convert, unit, replace, count, generate_stats, self_corr, reduce_* (avg, choose, count, ir, kurtosis, max, min, norm, percentage, powersum, range, skewness, stddev, sum), combo_weight.
  - Selection-only: universe_size.
  - Source: [SuperAlpha Operators appendix](https://platform.worldquantbrain.com/learn/documentation/superalpha/appendix-operators)
- [A] Operators BRAIN itself groups for search-space design: "Aggregational: ts_mean, ts_median, ts_sum; Delta-based: ts_delta, ts_av_diff, ts_zscore; Group-based: group_zscore, group_rank". — [Understanding simulation limits](https://platform.worldquantbrain.com/learn/documentation/brain-api/understanding-simulation-limits)
- [A] **Operator and data access by level** (Genius table):

  | | Gold | Expert | Master | Grand Master |
  |---|---|---|---|---|
  | Operator access | 45% of all operators | 63% | 78% | 100% |
  | Data field access | 50% of fields | 61% | 78% | 100% |

  "Base operators … have historically been observed to be most useful … Each consultant has access to all the base operators … More complex operators unlock at higher Genius levels." If a consultant drops a level they "may lose access … may prevent you from re-simulating previously created alphas". — [Brain Genius](https://platform.worldquantbrain.com/learn/documentation/consultant-information/brain-genius)
- [A] Learn pages are tagged with user tiers (🥉 Bronze, 🥈 Silver, e.g. "Vector Data Fields 🥉", "Group Data Fields 🥈"). This implies that pre-consultant Challenge levels (Bronze/Silver/Gold) also gate content. — [tutorial index](https://github.com/Lovevaishnav0020/brain-mcp-docs/blob/main/_tutorials_index.json)
- [A] **Python Alphas**: "Python Alpha is a new feature that enables you to write Alphas in Python". It is selectable as a language in the Platform UI or API, or usable in BrainLabs. An alpha is a function decorated with `@alpha(...)` that takes `(data, store)` and must return a 1-D `float32` array of shape `[n_instruments]`. Data arrays are read-only. `Brain()` defaults to EQUITY/USA/D1/TOP3000. — [Brain Python Alphas](https://platform.worldquantbrain.com/learn/documentation/consultant-information/getting-started-brain-python-alphas)
- [A] API error guidance: "Check if you are using vector data fields with vector operators, or if you have included a matrix data field in a vector operator"; "Got invalid input at index 0, must be an event data — … passing a constant into a vector operator." — [BRAIN API doc](https://platform.worldquantbrain.com/learn/documentation/brain-api/brain-api)
- [A] For Genius tie-breaks and Power Pool, `ts_backfill` and `group_backfill` "are not counted" as distinct operators. — [Brain Genius](https://platform.worldquantbrain.com/learn/documentation/consultant-information/brain-genius)
- [B] Community clients fetch the operator catalog from `GET https://api.worldquantbrain.com/operators` and filter on a `category` field. — [zhutoutoutousan/worldquant-miner operator_fetcher.py](https://github.com/zhutoutoutousan/worldquant-miner/blob/master/generation_two/data_fetcher/operator_fetcher.py)

### Inferences
- An autonomous engine must fetch `/operators` and `/data-fields` **per account** and cache them. Allowed operators and fields differ by Genius level and can shrink after a quarterly re-evaluation. A hard-coded operator list will produce invalid-expression simulations.
- Type-checking (matrix, vector or group, and vector-into-vector-operator) should happen locally before calling `/simulations`, because invalid simulations still waste time and concurrency slots.

### Gaps
- **No official expression-length, nesting-depth or character limit was found** [D]. To verify: submit progressively longer expressions and read the 400 validation errors, or ask BRAIN support.
- The exact per-operator level mapping (which operator unlocks at which level) is not public in the mirror. To verify: read the per-operator `level` and `scope` fields from the authenticated `GET /operators` response. Those field names are not confirmed in any source here.
- Full per-operator semantics (arguments such as `lookback`, `std`, `range`, `filter=true`) are on the in-platform Operators reference page (`/learn/data-and-operators/operators`). It was not in the mirror.

---

## 2. Data: datasets, categories, field listing, coverage

### Takeaway
Data is organized into dataset → data field. Each field has a type (matrix, vector or group), coverage and date coverage, an alpha count and a user count, and is scoped by region, delay and universe. The official dataset-category vocabulary has 17 entries: analyst, broker, earnings, fundamental, imbalance, insiders, institutions, macro, model, news, option, other, pv, risk, sentiment, shortinterest, socialmedia. Field counts quoted publicly range from 85k+ to 125k+.

### Cited Findings
- [A] Dataset categories used in SuperAlpha selection (`datacategories`): "analyst, broker, earnings, fundamental, imbalance, insiders, institutions, macro, model, news, option, other, pv, risk, sentiment, shortinterest, socialmedia". The same page lists ~246 dataset IDs, such as pv1, model77, news12, option6, shrt3, sta1, and "model113 ML/AI-Estimates for Research Indicators". — [Selection Expression](https://platform.worldquantbrain.com/learn/documentation/superalpha/selection-expression)
- [A] A dataset "can be identified by its name … or its dataset ID (short alphanumeric format, only relevant for advanced scripting)". — [Understanding Data](https://platform.worldquantbrain.com/learn/documentation/understanding-data/data)
- [A] The Data page shows, per field: "**Coverage**: The percentage of instruments in the universe covered by the data field"; "**Date Coverage**: The percentage of days with data available over a 10-year period"; Description; "**Alpha Count**"; "**User Count**". BRAIN explicitly suggests "You can use tools like LLMs … to find similar data field efficiently" and avoiding identifier and timestamp fields. — [Understanding simulation limits](https://platform.worldquantbrain.com/learn/documentation/brain-api/understanding-simulation-limits)
- [A] "Dataset Value Score (available for Consultants only) … signifies underutilization of a dataset." Low coverage is handled with `ts_backfill`, `kth_element`, `group_backfill`. — [Understanding Data](https://platform.worldquantbrain.com/learn/documentation/understanding-data/data)
- [A] Official recipes for profiling a new field, simulated with neutralization NONE and decay 0 and read from Long/Short Count: `datafield` (coverage), `datafield != 0 ? 1 : 0`, `ts_std_dev(datafield,N) != 0 ? 1 : 0` (update frequency; N=66 ≈ quarterly), `abs(datafield) > X` (bounds), `ts_median(datafield,1000) > X`, `X < scale_down(datafield) && scale_down(datafield) < Y` (distribution). — [Understanding Data](https://platform.worldquantbrain.com/learn/documentation/understanding-data/data)
- [A] Recommended neutralization by category: Fundamental, Analyst, Earnings and Short Interest → Industry; News → Subindustry; Options and Price Volume → Market/Sector; Social Media, Insider and Sentiment → Industry/Subindustry; Macro → Market/Sector/Industry; Model → any. — [Neutralization](https://platform.worldquantbrain.com/learn/documentation/advanced-topics/neut-cons)
- [A] Fast D1 fields use the suffix `_fast_d1` (e.g. `snt_buzz_fast_d1`). They are USA only, use the same correlation pool as D1, and "Almost 50% of the Fast D1 fields … are vector datafields". — [Fast D1](https://platform.worldquantbrain.com/learn/documentation/advanced-topics/fast-d1-documentation)
- [A] The consultant starter pack advertises "Access to 85,000+ data fields" and "550,000+ Users | 16,000+ Consultants | 17 Regions" — [Read this First Starter Pack](https://platform.worldquantbrain.com/learn/documentation/discover-brain/read-first-starter-pack). [C] This conflicts with a community guide claiming "超过 12.5 万个数据字段" (125k+ fields), 250k+ users and 9k+ consultants — [Xiaoyu-hub guide](https://github.com/Xiaoyu-hub/worldquant/blob/main/raw/articles/worldquant-brain-platform-guide.md)
- [A] Data-field API usage: `GET /data-fields` returns `count` and `results` and is paginated with `limit`/`offset`. It is filtered by dataset, region, delay, universe and instrument type. [B] This is observed in community code — [worldquant-miner alpha_generator.py](https://github.com/zhutoutoutousan/worldquant-miner/blob/master/stone_age/python/pre_consultant/alpha_generator.py). The official ACE `helpful_functions.py` "load data from the Data Explorer" — [ACE doc](https://platform.worldquantbrain.com/learn/documentation/brain-api/documentation-ace-api-library-gold)

### Inferences
- "Alpha Count", "User Count", the Dataset Value Score and the Dynamic Pyramid Multiplier are all official signals of crowding. An engine should rank datasets for exploration by under-utilization, not only by expected Sharpe.

### Gaps
- Exact `/data-fields` and `/data-sets` query parameter names and their max `limit` [C]. Community code commonly uses `instrumentType, region, delay, universe, dataset.id, search, limit, offset`, but this session did not verify it. To verify: use `OPTIONS` or GET on those endpoints with an authenticated session.
- Exact field schema, e.g. `type` ∈ {MATRIX, VECTOR, GROUP}, `coverage`, `dateCoverage`, `alphaCount`, `userCount`, `pyramidMultiplier` [D]. To verify: inspect the JSON.

---

## 3. Regions, universes, delays

### Takeaway
As of mid-2026 BRAIN covers equities only (`instrumentType: EQUITY`). The official docs name these regions: USA, EUR, ASI, CHN, GLB, IND, JPN, AMR, HKG, KOR, TWN, MEA; the starter pack claims 17. Access is level-gated. D0 exists only for USA, EUR and CHN (Power Pool docs imply more), and GLB is D1-only. Many new liquid and diversified universes were added in 2025–26.

### Cited Findings
- [A] "Only Equity instrument type can be used at the moment." — [Simulation Settings](https://platform.worldquantbrain.com/learn/documentation/create-alphas/simulation-settings)
- [A] The same page says "The only region currently available to all BRAIN users is the US market. The regions Europe and Asia are currently available only to our research consultants." This text is probably older; see the next bullet. — [Simulation Settings](https://platform.worldquantbrain.com/learn/documentation/create-alphas/simulation-settings)
- [A] Region access by Genius level: **Gold**: USA, ASI, EUR, GLB, IND, CHN; **Expert**: "Additional Pyramids across regions"; **Master**: + AMR, JPN; **Grand Master**: + HKG, KOR, TW. — [Brain Genius](https://platform.worldquantbrain.com/learn/documentation/consultant-information/brain-genius)
- [A] Universes documented:
  - USA "TOP3000 … top 3000 most liquid stocks … (highest average daily dollar volume)"
  - USA TOP2000, ASI TOP500, ASI MINVOL10M and GLB MINVOL10M (newly onboarded; higher liquidity)
  - USA TOPSP500 (~650 instruments: TOP500 plus extra S&P 500 names)
  - ILLIQUID_MINVOL1M for USA, EUR and ASI ("minimum volume of $1M")
  - GLB TOPDIV3000 (~2,200 instruments; USA slightly >50%, Asia and Europe ~25% each)
  - EUR TOP2500 ("expands from the TOP1200"), EUR TOPCS1600 (new, less-crowded countries)
  - India: top 500 by liquidity
  - AMR: ~600–650 stocks
  - MEA "TOP300, contains approximately 300 stocks"
  - GLB universe "about 9000 stocks"
  - Sources: [Simulation Settings](https://platform.worldquantbrain.com/learn/documentation/create-alphas/simulation-settings); [TOP2000/ASI/GLB new universes](https://platform.worldquantbrain.com/learn/documentation/regions-and-universes/usa-top2000-asi-minvol10m-asi-top500-glb-minvol10m-universe); [TOPSP500](https://platform.worldquantbrain.com/learn/documentation/regions-and-universes/getting-started-topsp500-universe-usa-region); [Illiquid](https://platform.worldquantbrain.com/learn/documentation/regions-and-universes/getting-started-illiquid-universes); [GLB TOPDIV3000](https://platform.worldquantbrain.com/learn/documentation/regions-and-universes/getting-started-glb-topdiv3000-universe); [EUR TOP2500](https://platform.worldquantbrain.com/learn/documentation/regions-and-universes/getting-started-eur-top2500-universe); [EUR TOPCS1600](https://platform.worldquantbrain.com/learn/documentation/regions-and-universes/getting-started-eur-topcs1600-universe); [India](https://platform.worldquantbrain.com/learn/documentation/regions-and-universes/getting-started-india-alphas); [AMR](https://platform.worldquantbrain.com/learn/documentation/regions-and-universes/getting-started-amr-alphas); [MEA](https://platform.worldquantbrain.com/learn/documentation/regions-and-universes/getting-started-mea-region); [Global](https://platform.worldquantbrain.com/learn/documentation/regions-and-universes/global-region)
- [B] Community region config lists:
  - USA: TOP3000, TOP1000, TOP500, TOP200, ILLIQUID_MINVOL1M, TOPSP500
  - EUR: TOP2500, TOP1200, TOP800, TOP400, ILLIQUID_MINVOL1M
  - ASI: MINVOL1M, ILLIQUID_MINVOL1M
  - GLB: TOP3000, MINVOL1M, TOPDIV3000
  - Source: [worldquant-miner region_config.py](https://github.com/zhutoutoutousan/worldquant-miner/blob/master/generation_two/core/region_config.py)
- [A] Delay: D1 means trading on the next day using today's data; D0 means trading before today's close using same-day data. "In expression language, delay is applied automatically." — [Simulation Settings](https://platform.worldquantbrain.com/learn/documentation/create-alphas/simulation-settings). "Currently, D0 Alphas are only available for the USA, EUR, and CHN regions", and only a subset of datasets has D0 fields. — [D0](https://platform.worldquantbrain.com/learn/documentation/advanced-topics/getting-started-d0). GLB is "available in delay-1 mode only". — [Global](https://platform.worldquantbrain.com/learn/documentation/regions-and-universes/global-region)
- [D] Conflict: the Power Pool quota scope lists "OTHER (JPN, CHN, HKG, TWN, KOR, AMR, IND) D0 and D1", which implies D0 in more regions than the D0 page states. — [Power Pool](https://platform.worldquantbrain.com/learn/documentation/consultant-information/getting-started-power-pool-alphas)
- [A] Region quirks:
  - KOR and TWN: "(-1) * Alpha is not the opposite of the alpha" because of circuit breakers. TWN margin should be at least 10 bps. KOR and HKG turnover should be <30%.
  - CHN: 10% price limits and short-selling restrictions, so flipping the sign does not flip performance.
  - AMR: neutralize by country first.
  - Sources: [HKG/KOR/TWN](https://platform.worldquantbrain.com/learn/documentation/regions-and-universes/getting-started-hkgkortwn); [China](https://platform.worldquantbrain.com/learn/documentation/regions-and-universes/china-region-consultants); [AMR](https://platform.worldquantbrain.com/learn/documentation/regions-and-universes/getting-started-amr-alphas)

### Inferences
- Region and universe enumeration must come from `OPTIONS /simulations` per account, because the list grows (e.g. TOPCS1600, MEA) and depends on level.

### Gaps
- An authoritative full list of the "17 regions" was not found in the mirror. JPN, EUR sub-universes (TOP1200/800/400) and ASI MINVOL1M appear only indirectly. To verify: `OPTIONS /simulations`.
- The MEA region's level gating was not stated.

---

## 4. Simulation settings

### Takeaway
The settings JSON keys are officially documented: `instrumentType, region, universe, delay, decay, neutralization, truncation, pasteurization, testPeriod, unitHandling, nanHandling, language, visualization, maxTrade, maxPosition`. SuperAlpha simulations add `selectionHandling` and `selectionLimit`. Neutralization goes beyond NONE/MARKET/SECTOR/INDUSTRY/SUBINDUSTRY (plus COUNTRY, and EXCHANGE for multi-country regions) to the risk models SLOW, FAST, SLOW_AND_FAST, REVERSION_AND_MOMENTUM (RAM), STATISTICAL and CROWDING.

### Cited Findings
- [A] Official request body example:
  ```json
  {"type":"REGULAR","settings":{"instrumentType":"EQUITY","region":"USA","universe":"TOP3000","delay":1,"decay":15,"neutralization":"SUBINDUSTRY","truncation":0.08,"maxTrade":"ON","pasteurization":"ON","testPeriod":"P1Y6M","unitHandling":"VERIFY","nanHandling":"OFF","language":"FASTEXPR","visualization":false},"regular":"close"}
  ```
  Other examples add `"maxPosition": "OFF"`. — [BRAIN API](https://platform.worldquantbrain.com/learn/documentation/brain-api/brain-api); [Simulation Settings](https://platform.worldquantbrain.com/learn/documentation/create-alphas/simulation-settings)
- [A] **Decay**: linear decay over n days; "Legal values … Integer n where n >= 0 … negative or non-integer values … will break simulations". — [Simulation Settings](https://platform.worldquantbrain.com/learn/documentation/create-alphas/simulation-settings)
- [A] **Truncation**: "maximum weight for each stock … When it is set to 0, there is no restriction". Legal range is 0 ≤ x ≤ 1, recommended 0.05–0.1. — [Simulation Settings](https://platform.worldquantbrain.com/learn/documentation/create-alphas/simulation-settings)
- [A] **Neutralization**: Market means `Alpha = Alpha – mean(Alpha)`; Industry and Subindustry neutralize within buckets. Neutralization in settings is the last step and equals `group_neutralize(x, group)`. When `group_neutralize` is the final operator, use Neutralization None, Decay 0 and Truncation 0 ("value 0 will disable decay and truncation operators"). For EUR and ASI, "Use 'country' and 'exchange' neutralization options". — [Neutralization](https://platform.worldquantbrain.com/learn/documentation/advanced-topics/neut-cons)
- [A] **Risk neutralizations** cover USA, EUR, ASI, CHN and GLB: "Slow Factors", "Fast Factors", "Slow + Fast Factors", "RAM", "Statistical", "Crowding". The model details are confidential "to prevent any potential overfitting". Fast factors raise turnover. All risk settings include market and industry. API enum values seen in the official docs: `STATISTICAL`, `CROWDING`, `REVERSION_AND_MOMENTUM`, `SLOW_AND_FAST`, SLOW, FAST. — [Risk Neutralized Alphas](https://platform.worldquantbrain.com/learn/documentation/advanced-topics/getting-started-risk-neutralized-alphas); [Statistical](https://platform.worldquantbrain.com/learn/documentation/advanced-topics/getting-started-statistical-risk-neutralized-alphas); [RAM](https://platform.worldquantbrain.com/learn/documentation/advanced-topics/getting-started-ram-risk-neutralized-alphas); [Crowding](https://platform.worldquantbrain.com/learn/documentation/advanced-topics/getting-started-crowding-risk-neutralized-alphas); [Simulation limits](https://platform.worldquantbrain.com/learn/documentation/brain-api/understanding-simulation-limits)
- [A] For GLB, picking SLOW, FAST or SLOW_AND_FAST makes "the group neutralization setting default to market". A COUNTRY neutralization was added for Global. — [Global](https://platform.worldquantbrain.com/learn/documentation/regions-and-universes/global-region)
- [B] Community-observed neutralization enum (same for USA, GLB, EUR, ASI): `INDUSTRY, SUBINDUSTRY, SECTOR, COUNTRY, REVERSION_AND_MOMENTUM, STATISTICAL, CROWDING, FAST, SLOW, MARKET, SLOW_AND_FAST`. — [region_config.py](https://github.com/zhutoutoutousan/worldquant-miner/blob/master/generation_two/core/region_config.py)
- [A] **Pasteurization**: when ON (the default), inputs for instruments outside the universe become NaN. When OFF, use `pasteurize(x)` manually. — [Simulation Settings](https://platform.worldquantbrain.com/learn/documentation/create-alphas/simulation-settings)
- [A] **NaN handling**: OFF by default. When ON, time-series operators with all-NaN input return 0, and group operators return the group value. — [Simulation Settings](https://platform.worldquantbrain.com/learn/documentation/create-alphas/simulation-settings)
- [A] **Unit handling** (`VERIFY`) "allows raising a warning when incompatible units are used", e.g. price + volume. — [Simulation Settings](https://platform.worldquantbrain.com/learn/documentation/create-alphas/simulation-settings)
- [A] **Test period**: the last 0–6 years of IS, as an ISO-8601 duration (e.g. `P1Y6M`; ACE default `P0Y0M0D`). It does not change the simulation; the stats are split into Train and Test. Submission tests run on the full 10-year IS, and "an Alpha … can only be submitted when the Test Period is revealed". — [Consultant Features](https://platform.worldquantbrain.com/learn/documentation/consultant-information/consultant-features)
- [A] **Max Trade** "limits the daily position changes … based on a fraction of … ADV20". It is **mandatory ON for ASI, JPN, HKG, KOR, TW**, and when ON the Investability Constrained metrics are not computed. **Max Position** caps the position as a fraction of daily dollar volume and is available in USA, ASI and EUR. — [Consultant Features](https://platform.worldquantbrain.com/learn/documentation/consultant-information/consultant-features). [D] Conflict: the investability test text lets ASI/JPN/HKG/TWN/KOR alphas pass with maxtrade OFF if the investability-constrained Sharpe is > 0.7 × the original Sharpe — [Consultant Submission Tests](https://platform.worldquantbrain.com/learn/documentation/consultant-information/consultant-submission-tests). India: "Max Trade is not mandatory in IND". — [India](https://platform.worldquantbrain.com/learn/documentation/regions-and-universes/getting-started-india-alphas)
- [A] **Visualization** (boolean) enables extra record sets (PnL by sector, capitalization, country, etc.). It is a consultant feature. — [BRAIN API](https://platform.worldquantbrain.com/learn/documentation/brain-api/brain-api); [Consultant Features](https://platform.worldquantbrain.com/learn/documentation/consultant-information/consultant-features)
- [A] **SuperAlpha settings**: `selectionHandling` (e.g. `"POSITIVE"`, "Non-NaN") and `selectionLimit` (e.g. 100, 20), plus a "Component Activation" setting (IS vs OS activation). — [BRAIN API](https://platform.worldquantbrain.com/learn/documentation/brain-api/brain-api); [SuperAlpha overview](https://platform.worldquantbrain.com/learn/documentation/superalpha/superalpha-overview); ACE `generate_alpha` defaults (`selectionHandling: "POSITIVE"`, `selectionLimit: 100`) — [ace_lib.py copy](https://github.com/bjeong991212/BJ46158_WQBrain_API/blob/main/ace_lib.py)
- [A] Simulation mechanics: $20M book every day, no reinvestment, and "Returns = Annualized PnL / Half of Book Size". daily_PnL = Σ position × (close_t/close_{t−1} − 1). — [Parameters in Simulation results](https://platform.worldquantbrain.com/learn/documentation/interpret-results/parameters-simulation-results)

### Inferences
- The engine's settings search space can be bounded with documented legal ranges (decay int ≥ 0, truncation [0,1]). Per-region mandatory constraints (Max Trade ON for ASI/JPN/HKG/KOR/TWN) should be enforced in code.

### Gaps
- The full allowed values for `pasteurization`, `unitHandling`, `nanHandling` and `language` (FASTEXPR plus the Python language enum string) are not enumerated in the docs. To verify: `OPTIONS /simulations`. The exact enum for the Python language is unknown [D].

---

## 5. Metrics, IS/OS, submission tests and thresholds

### Takeaway
The fitness formula **Sharpe × sqrt(|Returns| / max(Turnover, 0.125))** is officially confirmed. Thresholds differ between users (Challenge) and consultants. Consultants face stricter Sharpe cutoffs (D1 > 1.58, D0 > 2.69), an IS-Ladder test and prod-correlation. Region-specific tests apply to CHN, ASI, GLB, IND, illiquid universes and SuperAlphas.

### Cited Findings
- [A] Formulas:
  - IR = mean(PnL)/stdev(PnL)
  - Sharpe = sqrt(252) × IR ≈ 15.8 × IR. The consultant-tests page uses √250; the difference is minor.
  - **Fitness = Sharpe · sqrt(abs(Returns)/max(Turnover, 0.125))**
  - Turnover = dollar trading volume / book size
  - Margin = PnL / total dollars traded
  - Drawdown = largest peak-to-trough PnL / half book
  - Long/Short Count = number of instruments in long or short positions
  - Sources: [Parameters in Simulation results](https://platform.worldquantbrain.com/learn/documentation/interpret-results/parameters-simulation-results); [Consultant Submission Tests](https://platform.worldquantbrain.com/learn/documentation/consultant-information/consultant-submission-tests)
- [A] Fitness labels:

  | Label | D1 | D0 |
  |---|---|---|
  | Spectacular | > 2.5 | > 3.25 |
  | Excellent | > 2 | > 2.6 |
  | Good | > 1.5 | > 1.95 |
  | Average | > 1 | > 1.3 |

  — [Parameters](https://platform.worldquantbrain.com/learn/documentation/interpret-results/parameters-simulation-results)
- [A] **IS, semi-OS and OS**: for users, the "rolling 5-year In-Sample simulation period begins seven years ago and ends two years ago, updating daily". "The latest two years of data, the Semi-OS, are hidden". "Consultants have access to a 10-year In-sample period." — [Parameters](https://platform.worldquantbrain.com/learn/documentation/interpret-results/parameters-simulation-results)
- [A] Alpha statuses: UNSUBMITTED → ACTIVE (on submit) → DECOMMISSIONED (dataset removed or "prolonged underperformance" OS). — [Parameters](https://platform.worldquantbrain.com/learn/documentation/interpret-results/parameters-simulation-results)
- [A] **User (non-consultant) thresholds**:

  | Test | Threshold |
  |---|---|
  | Fitness | > 1.3 (D0), > 1 (D1) |
  | Sharpe | > 2 (D0), > 1.25 (D1) |
  | Turnover | 1% < TO < 70% |
  | Weight | Max weight in any stock < 10%, plus enough instruments weighted |
  | Sub-universe | Sharpe above a scaled threshold |
  | Self-correlation | < 0.7, or Sharpe ≥ 10% higher |

  — [Clear these tests before submitting](https://platform.worldquantbrain.com/learn/documentation/interpret-results/alpha-submission)
- [A] **Consultant thresholds (non-CHN)**:

  | Test | Threshold |
  |---|---|
  | Fitness | > 1.5 (D0), > 1 (D1) |
  | Sharpe | > 2.69 (D0), > 1.58 (D1) |
  | Turnover | 1%–70% |
  | Weight | < 10% |
  | Sub-universe | Scaled threshold (see below) |
  | Self-correlation | < 0.7 or +10% Sharpe |
  | Prod-correlation | "Same as the Self-correlation criteria but applied to all submitted alphas in BRAIN" |
  | IS-Ladder | See ladder table below |
  | Bias test | Forward bias; "should not fail for expression alphas" |

  — [Consultant Submission Tests](https://platform.worldquantbrain.com/learn/documentation/consultant-information/consultant-submission-tests)
- [A] **IS-Ladder** (consultants): Sharpe is computed on the most recent 2, 3, … 10 years. The test fails if the full-history Sharpe or Sharpe[N] is below FAIL; it passes if Sharpe[N] > PASS[N]; otherwise N increases.

  | | D1 | D0 |
  |---|---|---|
  | FAIL | 1.59 | 2.69 |
  | PASS, 2–5 years | 2.38 | 3.96 |
  | PASS, 6 years | 2.22 | 3.64 |
  | PASS, 7 years | 2.06 | 3.33 |
  | PASS, 8 years | 1.90 | 3.17 |
  | PASS, 9 years | 1.74 | 2.85 |
  | PASS, 10 years | 1.59 | 2.69 |

  "If the turnover of Alpha is less than 30%, the IS Sharpe Ladder PASS_THRESHOLDS are multiplied by … 0.85." — [Consultant Submission Tests](https://platform.worldquantbrain.com/learn/documentation/consultant-information/consultant-submission-tests)
- [A] **Sub-universe**:
  - TOPxxx universes: `subuniverse_sharpe >= 0.75 * sqrt(subuniverse_size/alpha_universe_size) * alpha_sharpe`. Example: TOP3000 → TOP1000 cutoff = 0.75·√(1/3)·2.73 = 1.18. Sub-universe PnL = pasteurize to the sub-universe, market-neutralize, rescale.
  - Non-TOP universes: ratio × Sharpe, with ASI MINVOL1M 0.295, USA ILLIQUID_MINVOL1M 0.41, EUR ILLIQUID_MINVOL1M 0.355.
  - Sources: [alpha-submission](https://platform.worldquantbrain.com/learn/documentation/interpret-results/alpha-submission); [Consultant Submission Tests](https://platform.worldquantbrain.com/learn/documentation/consultant-information/consultant-submission-tests)
- [A] **Region and type specific tests**:
  - **CHN**: D1 Sharpe ≥ 2.08, Returns ≥ 8%, Fitness ≥ 1.0; D0 Sharpe ≥ 3.5, Returns ≥ 12%, Fitness ≥ 1.5. Robust universe must retain ≥ 40% of returns and Sharpe.
  - **ASI**: Robust Universe Test must retain ≥ 90% of returns and Sharpe. Japan Robustness Sharpe ≥ 1.
  - **ASI/JPN/HKG/TWN/KOR**: investability Sharpe test (maxtrade ON, or IC Sharpe > 0.7 × Sharpe).
  - **GLB**: AMER, APAC and EMEA Sharpe each ≥ 1.
  - **SuperAlphas**: same criteria except turnover, which must be "2% <= turnover < 40%".
  - **ILLIQUID_MINVOL1M**: after-cost Sharpe of the most illiquid 50% must exceed ~52.5% of the original universe's after-cost Sharpe.
  - **IND**: turnover cap 40%; robust-universe Sharpe ≥ 1.
  - Sources: [Consultant Submission Tests](https://platform.worldquantbrain.com/learn/documentation/consultant-information/consultant-submission-tests); [alpha-submission](https://platform.worldquantbrain.com/learn/documentation/interpret-results/alpha-submission); [India](https://platform.worldquantbrain.com/learn/documentation/regions-and-universes/getting-started-india-alphas)
- [A] **Special alpha classes**:
  - **ATOM** (single dataset; grouping fields excluded; `inst_pnl` counts as pv1) "can skip the IS Ladder Sharpe test … must pass regular IS tests and the 2Y Sharpe test".
  - **Pyramid alpha**: contributes to at most 2 pyramids.
  - **Power Pool**: Sharpe ≥ 1.0; ≤ 8 operators (backfills excluded); ≤ 3 non-grouping fields; Power-Pool correlation < 0.5; turnover, sub-universe and robust tests pass. A 100+ character "Idea/Rationale" description is mandatory. After 3 months: ≤ 10 pure Power Pool alphas per month and ≤ 1 per day.
  - Sources: [alpha-submission](https://platform.worldquantbrain.com/learn/documentation/interpret-results/alpha-submission); [Power Pool](https://platform.worldquantbrain.com/learn/documentation/consultant-information/getting-started-power-pool-alphas)
- [D] Inconsistency inside the official docs: the alpha-submission page describes Power Pool as "USA Delay 1" with self-correlation ≤ 0.5, while the Power Pool page lists quota scopes across many regions and delays. — same two sources.
- [A] **OS tests** (consultants):
  - Bias (mandatory)
  - Checkpoint (mandatory)
  - ISSharpe vs random walk (mandatory)
  - CorrAll: position, PnL and trade correlation vs PROD (mandatory)
  - Memory Usage: > 6 GB fails (mandatory)
  - Weight: < 8% in USA (mandatory)
  - Drawdown, NewHigh, OSSharpe
  - RankSharpe: 2-year rank-Sharpe > 0.5·Sharpe or 0.15
  - SubUniverse (different formula: M = 0.065, N = 0.15 for D1; M = 0.1, N = 0.25 for D0)
  - SuperUniv: > 0.7 × Sharpe on the next larger universe
  - Source: [Consultant Features](https://platform.worldquantbrain.com/learn/documentation/consultant-information/consultant-features)
- [A] Check order and messages, users: Weight → Correlation → Fitness → checkDelay1Sharpe (D0) → SubUniverse. Consultants also get 0.75×/0.85×/1.0× ISLadder steps with messages such as "Improve Sharpe or reduce turnover". — [alpha-submission](https://platform.worldquantbrain.com/learn/documentation/interpret-results/alpha-submission); [Consultant Submission Tests](https://platform.worldquantbrain.com/learn/documentation/consultant-information/consultant-submission-tests)
- [B] Check identifiers observed in client code and UI message maps:
  - `LOW_SHARPE`, `LOW_2Y_SHARPE`, `HIGH_TURNOVER`, `LOW_TURNOVER`, `SELF_CORRELATION` ("… above cutoff of {limit} and Sharpe not better by 10.0% or more")
  - `PROD_CORRELATION`, `POWER_POOL_CORRELATION`, `IS_LADDER_SHARPE`, `LOW_SUB_UNIVERSE_SHARPE`, `CONCENTRATED_WEIGHT`
  - `LOW_GLB_AMER_SHARPE` / `LOW_GLB_APAC_SHARPE` / `LOW_GLB_EMEA_SHARPE`, `IMBALANCE`, `CLUSTER_TEST`, `HT_LIQUID_MINVOL10M_TOPDIV3000_SHARPE_RATIO`
  - Statuses: PASS / FAIL / WARNING / PENDING / ERROR. Each check carries `name`, `result`, `limit`, `value` (and `year` for the ladder).
  - Sources: [residual-lab/alpha-harness messages.ts](https://github.com/residual-lab/alpha-harness/blob/main/frontend/src/screens/alpha/messages.ts); [jdhruv1503/Brainiac simulate.py](https://github.com/jdhruv1503/Brainiac/blob/main/Simulation/simulate.py); [ace_lib.py copy](https://github.com/bjeong991212/BJ46158_WQBrain_API/blob/main/ace_lib.py)
- [C] `LOW_FITNESS` is widely assumed to be the fitness check's name, but this session did not directly confirm it.
- [D] Search-snippet claims of "Sharpe ≥ 1.625 (D1) / ≥ 2.6 (D0)" thresholds are unsupported by the official tables above. — [search summary of Scribd doc](https://www.scribd.com/document/728780335/World-Quant-Brain-Alpha-Documentation)

### Inferences
- Thresholds returned by `/alphas/{id}/check` (`limit` field) should be the runtime source of truth. Hard-coded tables are only priors, since cutoffs differ by account type, region, delay, universe and turnover (e.g. the 0.85 ladder factor).

### Gaps
- The exact weight-test minimum instrument count per universe ("Number varies with simulation universe") is not published [A gap]. To verify: read the `CONCENTRATED_WEIGHT` check output.
- Prod-correlation is computed server-side against the whole BRAIN pool. Its exact window and method are undocumented.

---

## 6. Self-correlation and production-correlation rules

### Takeaway
Confirmed [A]: an alpha passes if its PnL correlation with each prior submission is < 0.7, **or** its Sharpe is ≥ 10% higher than every alpha it is correlated with above the cutoff. Self-correlation uses a 4-year window. Prod-correlation applies the same rule against all BRAIN submissions (consultants only).

### Cited Findings
- [A] "<0.7 PnL correlation. Or Sharpe at least 10% greater than other correlated Alphas submitted by user". Example: prior alpha Sharpe 3.18 → new correlated alpha needs ≥ 3.5. "Self correlation operates on a four-year window." — [alpha-submission](https://platform.worldquantbrain.com/learn/documentation/interpret-results/alpha-submission)
- [A] Prod-correlation: "Same as the Self-correlation criteria but applied to all submitted alphas in BRAIN". "Generate Prod Correlation is only available to consultants" and shows a log-scale histogram. — [Consultant Submission Tests](https://platform.worldquantbrain.com/learn/documentation/consultant-information/consultant-submission-tests); [Consultant Features](https://platform.worldquantbrain.com/learn/documentation/consultant-information/consultant-features)
- [A] Power Pool alphas use a separate correlation pool with a 0.5 cutoff, again with the 10%-higher-Sharpe exception. A Power Pool tag is sticky in the pool. Fast D1 shares the D1 correlation pool. — [Power Pool](https://platform.worldquantbrain.com/learn/documentation/consultant-information/getting-started-power-pool-alphas); [Fast D1](https://platform.worldquantbrain.com/learn/documentation/advanced-topics/fast-d1-documentation)
- [A] Official ACE library endpoints are `GET /alphas/{id}/correlations/self` and `GET /alphas/{id}/correlations/prod`, polled with Retry-After. — [ace_lib.py copy](https://github.com/bjeong991212/BJ46158_WQBrain_API/blob/main/ace_lib.py)
- [A] "DO NOT incorporate noise in the Alpha to reduce production correlation." — [Consultant Dos and Don'ts](https://platform.worldquantbrain.com/learn/documentation/consultant-information/consultant-dos-and-donts)

### Inferences
- A local PnL-correlation filter, using daily PnL from `/recordsets/pnl` over the last 4 years of IS against your own submitted alphas, can pre-screen self-correlation cheaply. Prod-correlation must be queried from the server.

### Gaps
- Whether correlation is computed on daily PnL or returns, and how NaN or overlapping periods are handled, is not fully specified beyond "intersect of … PnL time periods".

---

## 7. SuperAlphas, multi-simulation, combination

### Takeaway
SuperAlpha = selection expression (which alphas) + combo expression (how to weight them) + selection settings. Multi-simulation means POSTing an array of 2–10 simulation objects (needs the `MULTI_SIMULATION` permission), with up to 8 concurrent multi-simulations for consultants. SuperAlpha creation requires 100+ alpha submissions.

### Cited Findings
- [A] "Multiple simulations can be run by posting an array of length 2..10 … The user requires the MULTI_SIMULATION permission … must have the same simulation type, instrument type, region, delay and language." A parent simulation tracks progress and lists `children` ids. — [BRAIN API](https://platform.worldquantbrain.com/learn/documentation/brain-api/brain-api)
- [A] "Consultants can execute up to 8 simultaneous Multi-Simulations. Each … can contain up to 10 Alphas that run sequentially." "The simulation requires more resources than are available" → reduce the count. — [Consultant Simulation Features](https://platform.worldquantbrain.com/learn/documentation/consultant-information/multi-alpha-simulation)
- [D] Conflict: an older SuperAlpha tips page says "Each person is allowed three concurrent simulations." — [Helpful Tips](https://platform.worldquantbrain.com/learn/documentation/superalpha/helpful-tips)
- [A] Official dedup guidance: "When you simulate Alphas automatically or with an LLM … A simulation hash cache can help you detect these exact duplicates". The example uses `limit_of_concurrent_simulations=1, limit_of_multi_simulations=8`. — [Avoid duplicate simulations](https://platform.worldquantbrain.com/learn/documentation/brain-api/how-can-you-avoid-duplicate-simulations)
- [A] SuperAlpha `type: "SUPER"` with `combo` and `selection` strings. `GET /simulations/super-selection` previews a selection (ACE `run_selection`). Selection variables include `category`, `datacategories`, `datacategory_count`, turnover, long_count, author_* counts, etc. — [BRAIN API](https://platform.worldquantbrain.com/learn/documentation/brain-api/brain-api); [Selection Expression](https://platform.worldquantbrain.com/learn/documentation/superalpha/selection-expression); [ace_lib.py copy](https://github.com/bjeong991212/BJ46158_WQBrain_API/blob/main/ace_lib.py)
- [A] SuperAlpha pools by level: Gold = own alphas; Expert = + same university; Master = + same country; GM = all consultants. "Any consultant (including Gold level) with 100 Alpha submissions can create SuperAlphas". The daily SuperAlpha submission quota "does not increase from 1". — [Brain Genius](https://platform.worldquantbrain.com/learn/documentation/consultant-information/brain-genius)
- [A] Component Activation warns that IS activation "can inflate performance due to overfitting at both the Alpha and SuperAlpha levels"; use OS activation as a reality check. — [SuperAlpha overview](https://platform.worldquantbrain.com/learn/documentation/superalpha/superalpha-overview)
- [B] In the ACE library, `limit_of_multi_simulations` must be 2–10 (default 3). It skips multi-sim for SUPER alphas. — [ace_lib.py copy](https://github.com/bjeong991212/BJ46158_WQBrain_API/blob/main/ace_lib.py)

### Gaps
- Concurrency limits for non-consultants and for single (non-multi) simulations are not officially stated. Use the `CONCURRENT_SIMULATION_LIMIT_EXCEEDED` 429 as the runtime signal (§9).

---

## 8. Programs: Challenge, Consultant, Genius, payments, themes, pyramids, Osmosis, IQC

### Takeaway
The path is WorldQuant Challenge (users; Bronze > 1,000, Silver > 5,000, Gold > 10,000 points) → consultant invitation at 10,000 points (eligible countries) → Genius levels (Gold/Expert/Master/Grandmaster; quarterly; slots 70/20/8/2%). Pay combines daily base payments (quality factor × theme and pyramid multipliers, Osmosis) and quarterly payments (Value Factor, Combined Alpha Performance). Payment formulas are not public.

### Cited Findings
- [A] **Challenge**: perpetual and solo. The score is per day (EST), max 2,000/day, never negative, refreshed 3 AM EST. Quality depends on universe ("smaller universes get more score"), self-correlation and delay ("D1 Alphas contribute more … than D0"), normalized across that day's submitters. Bronze > 1,000, Silver > 5,000, Gold > 10,000. "Individuals who score 10,000 points may be eligible to receive an invitation for the research consultant opportunity". — [WorldQuant Challenge](https://platform.worldquantbrain.com/learn/documentation/discover-brain/challenge-help)
- [A] Consultant pay: "Earn up to $120 per day (Activity-based) and $25,000 per quarter (Performance-based)". — [Starter Pack](https://platform.worldquantbrain.com/learn/documentation/discover-brain/read-first-starter-pack). GM "can see increases to their Quarterly Payment amounts of 80x or more, potentially earning upwards of $8,000"; Master "upwards of $2,000". — [Brain Genius](https://platform.worldquantbrain.com/learn/documentation/consultant-information/brain-genius)
- [A] **Genius levels**:
  - Re-evaluated quarterly, "starting 1st Jan 2025".
  - Eligibility has three criteria: (1) minimum signals submitted per quarter (Alphas plus SuperAlphas); (2) minimum pyramids (≥ 3 alphas in a region × delay × dataset-category); (3) minimum Combined Alpha Performance (OS Sharpe). That metric is the best of four combined OS measures, including Power Pool and Combined Osmosis Performance, and is refreshed every 4–6 weeks.
  - Thresholds are announced the quarter before.
  - Slots: Gold 70%, Expert 20%, Master 8%, GM 2%, out of consultants who used ≥ 4% of their "quarterly limit of 4 Alphas and 1 SuperAlpha per day".
  - Tie-break is a sum of ranks over: avg distinct operators/alpha (lower better), avg distinct fields/alpha (lower better), total distinct operators (higher), total distinct fields (higher), max simulation streak, and community (forum likes on ≥ 100-char posts, referrals).
  - Biometric re-auth intervals: 4h / 6h / 12h / 24h.
  - Source: [Brain Genius](https://platform.worldquantbrain.com/learn/documentation/consultant-information/brain-genius)
- [A] **Submission quota**: "Max 4 alpha submissions in a day" for consultants, and 1 SuperAlpha per day. — [Power Pool](https://platform.worldquantbrain.com/learn/documentation/consultant-information/getting-started-power-pool-alphas); [Brain Genius](https://platform.worldquantbrain.com/learn/documentation/consultant-information/brain-genius). [C] A community tool claims a "1 per day" submit limit, probably for a different account type or older rules — [VJ70/Alpha_Gen](https://github.com/VJ70/Alpha_Gen)
- [A] **Themes**: run 1–3 weeks, Monday to Sunday (US EST). They raise the "Quality Factor" of base payments. With multiple themes, final multiplier = sum of multipliers − count + 1 (e.g. 3x + 5x → 7x). — [Multiplier Rules](https://platform.worldquantbrain.com/learn/documentation/themes/multiplier-rules); [Overview of Themes](https://platform.worldquantbrain.com/learn/documentation/themes/overview-themes)
- [A] **Dynamic Pyramid Multiplier**: based on how much each pyramid is used across all BRAIN alphas (lower use gives a higher multiplier). It may change daily and is shown on the Dataset page and in simulation results. — [Overview of Themes](https://platform.worldquantbrain.com/learn/documentation/themes/overview-themes). [C] "Pyramid multiplier up to x1.1" — [community doc](https://github.com/JoshuaAnthony6/world-quant-brain-mcp/blob/main/docs/workflows/%E7%A4%BA%E4%BE%8B%E5%8F%82%E8%80%83%E6%96%87%E6%A1%A3_BRAIN_Alpha_Test_Requirements_and_Tips.md)
- [A] **Osmosis**: a personal combo built by allocating exactly 100,000 points per scope (region × delay) to ≥ 10 alphas, in ≥ 3 scopes. Allocations lock every Sunday 23:59 EST and are used 7 days later (example dated Feb 2026). It feeds the daily base-payment multiplier, Combined Osmosis Performance (Genius) and Daily Osmosis Rank. — [Osmosis Allocation Guide](https://platform.worldquantbrain.com/learn/documentation/consultant-information/osmosis-allocation-guide-consultants)
- [A] Value Factor, weight factor and after-cost performance are referenced as drivers ("may result in higher value factor and weight factor") but not defined. — [Investability Constrained Metrics](https://platform.worldquantbrain.com/learn/documentation/advanced-topics/getting-started-investability-constrained-metrics)
- [A] Other programs exist: a Research Advisory Program with advisors and advisory theme calendars, a referral program, and teams that share PnL. — [tutorial index](https://github.com/Lovevaishnav0020/brain-mcp-docs/blob/main/_tutorials_index.json); [Consultant Features](https://platform.worldquantbrain.com/learn/documentation/consultant-information/consultant-features)
- [A] (search snippets of official pages, not fetched) **IQC 2026**: the sixth edition. Stage 1 ran 17 Mar–18 May 2026. Teams of 1–4 from one university; age 18+. BRAIN Research Consultants and WQ employees are excluded. The Global Final was in Singapore (Oct 2026), with 140,000+ registrations from 150+ countries. Alphas submitted before IQC registration did not count. — [worldquant.com/iqc](https://www.worldquant.com/iqc/); [WQ news](https://www.worldquant.com/vi/ideas/worldquant-brain-launches-the-2026-international-quant-championship/); [winners announcement](https://www.webull.com/news/15707857555309568)
- [C] Mainland China path: Gold level + ≥ 20 alphas + an "Alpha research ability test". — [Xiaoyu-hub guide](https://github.com/Xiaoyu-hub/worldquant/blob/main/raw/articles/worldquant-brain-platform-guide.md)

### Inferences
- Genius tie-breakers explicitly reward **simple alphas** (few operators and fields per alpha) and **breadth** (many distinct operators and fields overall). This is a direct design target for an engine's objective function, alongside pyramid coverage.

### Gaps
- The quarterly numeric thresholds for signals, pyramids and combined performance per level are announced in-platform each quarter and not found publicly. To verify: check the Genius dashboard.
- Quality, Value and Weight Factor formulas are not public [D].
- The IQC 2026 scoring formula was not retrieved, because worldquant.com was blocked here.

---

## 9. API, authentication, limits, official libraries, MCP

### Takeaway
There is an **officially documented REST API** at `https://api.worldquantbrain.com`, documented in-platform under "BRAIN API" for consultants. WorldQuant also distributes an official Python **ACE (Alpha Creation Engine)** library (`ace_lib.py`, `helpful_functions.py`) to Gold+ consultants. The daily simulation quota is exposed via `X-Ratelimit-*` headers. Async jobs use a Location + Retry-After polling pattern. No official public PyPI SDK or official WorldQuant MCP server was confirmed, but the official docs now reference building an "MCP using the BRAIN API".

### Cited Findings
- [A] **Authentication**:
  - `POST /authentication` with HTTP Basic (email:password) → `201`, sets cookie `t=<JWT>`, and returns `user.id`, `token.expiry`, `permissions[]`. The optional body `expiry` must be 1–14400 s.
  - Repeated failures can require reCAPTCHA or cause lockout.
  - `GET /authentication` returns state (204 if not authenticated). `DELETE /authentication` logs out.
  - Biometrics: a `401` with `WWW-Authenticate: persona` and `Location: /authentication/persona?inquiry=inq_...` must be completed in a browser, then POST that URL.
  - Source: [BRAIN API](https://platform.worldquantbrain.com/learn/documentation/brain-api/brain-api)
- [A] **Simulations**: `OPTIONS /simulations` gives the allowed values. `POST /simulations` → `201 Location: /simulations/<id>`, or a `400` with per-field validation errors. `GET /simulations/<id>` → `Retry-After` while running, with `progress`. Statuses: WAITING, SIMULATING, CANCELLED, COMPLETE, WARNING, ERROR, TIMEOUT, FAIL. On error the body has `message` and `location` (property/line/start/end). On completion it has `alpha` id and `children` for multi-sims. — [BRAIN API](https://platform.worldquantbrain.com/learn/documentation/brain-api/brain-api)
- [A] **Alphas and recordsets**: `GET /alphas/<id>`; `GET /alphas/<id>/recordsets`; `GET /alphas/<id>/recordsets/<name>`. The 19 record sets are: pnl, sharpe, turnover, daily-pnl, yearly-stats, coverage, coverage-by-industry/sector, average-size-by-industry/sector/capitalization, pnl-by-industry/sector/capitalization, sharpe-by-industry/sector/capitalization, average-value-by-industry/sector. Record sets are encoded as `schema` + `records`, with types string/integer/decimal/amount/percent/permyriad/date/…, and also poll on Retry-After. — [BRAIN API](https://platform.worldquantbrain.com/learn/documentation/brain-api/brain-api)
- [A] `GET /users/<userid>/activities/diversity?grouping=region,delay,dataCategory` returns submission counts per pyramid. — [BRAIN API](https://platform.worldquantbrain.com/learn/documentation/brain-api/brain-api)
- [A] **Daily simulation limit headers**: `X-Ratelimit-Limit` (total daily), `X-Ratelimit-Remaining`, `X-Ratelimit-Reset` (seconds). The limit resets daily on EST. All successful simulations count, including multi-sim children and duplicates. The UI warns when fewer than 1,000 remain. — [Understanding simulation limits](https://platform.worldquantbrain.com/learn/documentation/brain-api/understanding-simulation-limits)
- [B] Users report a daily allowance of **5,000** simulations. The 429 error codes `DAILY_SIMULATION_LIMIT_EXCEEDED` (wait until next America/New_York midnight) and `CONCURRENT_SIMULATION_LIMIT_EXCEEDED` (slot full; back off) are distinct, and `THROTTLED` is also reported. — [untuitivist/wqb_cli notes](https://github.com/untuitivist/wqb_cli); [namtranlab/WQBrainResearch](https://github.com/namtranlab/WQBrainResearch); [residual-lab/alpha-harness errors.py](https://github.com/residual-lab/alpha-harness)
- [A] **Official ACE library** ("Documentation for ACE API Library [Gold]"): downloadable files `ace_lib.py`, `helpful_functions.py`, `how_to_use.ipynb`, `requirements.txt`, README. — [ACE doc](https://platform.worldquantbrain.com/learn/documentation/brain-api/documentation-ace-api-library-gold). A copy of `ace_lib.py` on GitHub shows these calls; [B] the file itself carries no authorship header:
  - `POST/GET /authentication`
  - `POST /simulations`, polling the Location URL
  - `GET /simulations/super-selection`
  - `GET /alphas/{id}`
  - `GET /alphas/{id}/correlations/prod`, `GET /alphas/{id}/correlations/self`
  - `GET /alphas/{id}/check`
  - `GET /{users/self|teams/{id}|competitions/{id}}/alphas/{id}/before-and-after-performance`
  - `POST /alphas/{id}/submit`, polled via GET
  - All are polled via `Retry-After`. The session is refreshed when expiry is < 1000 s.
  - Source: [ace_lib.py copy](https://github.com/bjeong991212/BJ46158_WQBrain_API/blob/main/ace_lib.py)
- [B] Community-used endpoints that are not in the mirrored official doc:
  - `GET /users/self/alphas?limit=&offset=&stage=IS&status=UNSUBMITTED&is.sharpe>=1.25&order=-dateCreated&hidden=false` and `GET /users/self/teams` — [RussellDash332/WQ-Brain](https://github.com/RussellDash332/WQ-Brain)
  - `GET /operators`, `GET /data-sets`, `GET /data-fields` — [worldquant-miner](https://github.com/zhutoutoutousan/worldquant-miner)
  - `/alphas/correlations/check` (claimed) — [qq547820639/WorldQuant-BRAIN-Alpha](https://github.com/qq547820639/WorldQuant-BRAIN-Alpha)
  - Endpoint inventory, including `/users/{id}/settings/simulation` — [untuitivist/wqb_cli](https://github.com/untuitivist/wqb_cli)
- [B] Community libraries: `wqb` on PyPI (v0.2.5, "A better machine lib", rocky-d) — [PyPI wqb](https://pypi.org/project/wqb/). `cnhkmcp` on PyPI is an MCP server for the BRAIN API with forum tools; v2.3.18 was released 2026-02-10 and v4.3.18 on 2026-12-02. Its author field is a placeholder ("cnhk@example.com"), so **WorldQuant affiliation is unverified** [D]. — [PyPI cnhkmcp](https://pypi.org/project/cnhkmcp/). Several unofficial MCP servers exist and disclaim affiliation, e.g. [duy0699cat/worldquant-brain-mcp](https://github.com/duy0699cat/worldquant-brain-mcp) and [tukorama/mcp-server-worldquantbrain](https://github.com/tukorama/mcp-server-worldquantbrain).
- [A] The official docs reference LLM and MCP workflows: "turn the data fields and operator descriptions into a lookup via MCP using the BRAIN API, and then save the entire prompt construction as a skill". — [How to translate Fast Expression Alpha into Python Alpha](https://platform.worldquantbrain.com/learn/documentation/consultant-information/how-translate-fast-expression-alpha-python-alpha)
- [B] Observed client behaviour:
  - Re-authenticate once on 401.
  - Honor `Retry-After`.
  - Use linear backoff (15 s × attempt) for `CONCURRENT_SIMULATION_LIMIT_EXCEEDED`.
  - Submit sequentially, because "wide parallel sweeps kept hitting the concurrency limit".
  - Source: [duy0699cat/worldquant-brain-mcp](https://github.com/duy0699cat/worldquant-brain-mcp)
- [A] The API is described as available to consultants ("BRAIN API documentation with Python" is listed under consultant benefits). The ACE library is labeled [Gold]. — [Starter Pack](https://platform.worldquantbrain.com/learn/documentation/discover-brain/read-first-starter-pack)

### Inferences
- A robust client should:
  - parse `X-Ratelimit-Remaining` on every POST;
  - treat 429 detail codes distinctly (daily → sleep until EST midnight; concurrent → back off);
  - never replay a mutating POST after an ambiguous auth error (a user note shows this caused an unintended burst of 240 parents: [wqb_cli](https://github.com/untuitivist/wqb_cli));
  - handle persona re-auth every 4–24 h depending on level. Biometric re-auth implies **a human must be in the loop periodically**, so a fully unattended 24/7 engine is not possible by design.

### Gaps
- Official concurrency limits for single simulations and per-level differences are not documented. Rate limits other than the daily quota are also undocumented.
- `PATCH /alphas/{id}` for setting name, tags, category, Power Pool tag or Osmosis points is plausible but unverified [D]. To verify: `OPTIONS /alphas/{id}`.
- Whether non-consultant users may use the API at all is not explicitly stated. Check the Terms and Conditions.

---

## 10. Terms, policies on automation, sharing and AI

### Takeaway
Official rules allow scripted API use within limits and "automation for cutting down the redundant task". They forbid scraping and unauthorized automated access, overloading servers, sharing credentials or alpha code, and publicly disclosing alphas or payouts. They also state **"DO NOT use automation as a source for generating Alpha ideas"**. That last rule is in direct tension with a fully autonomous, LLM-driven idea engine. Yet other official pages describe LLM-assisted workflows (deduping LLM-generated simulations, LLM translation to Python, MCP lookups).

### Cited Findings
- [A] Dos:
  - "DO follow the requirements of the BRAIN API when utilizing scripts. Ensure the scripts deployed do not lay excessive load on the server."
  - "DO use automation for cutting down the redundant task in your Alpha making process."
  - "DO ensure that Alphas make financial sense after automation."
  - "DO make sure your Alpha has economic foundation."
  - "DO restrict parameter search to simple & reasonable ones (5, 20, 60, 120, 252)."
  - Source: [Consultant Dos and Don'ts](https://platform.worldquantbrain.com/learn/documentation/consultant-information/consultant-dos-and-donts)
- [A] Don'ts:
  - "DO NOT share or disclose any User Codes … password(s) with any other person."
  - "DO NOT share your Alpha code with any other person."
  - "DO NOT disclose your Alpha details or payout information … on any public forum or social media."
  - "DO NOT engage in spidering, 'screen scraping', 'database scraping', or any other automatic or unauthorized means of accessing, logging-in or registering on BRAIN."
  - "DO NOT use BRAIN in any manner that could … overburden … BRAIN."
  - "DO NOT distribute, publish, and exploit BRAIN or BRAIN Elements unless you have received our express written prior permission."
  - "DO NOT over fit … Trying many different parameters or using too many data fields; Using too many if else; Shortening IS period; Filtering or presetting signals."
  - "DO NOT use automation as a source for generating Alpha ideas."
  - "Failure to follow the above rules would result in severe consequences including termination and suspension of accounts."
  - Source: [Consultant Dos and Don'ts](https://platform.worldquantbrain.com/learn/documentation/consultant-information/consultant-dos-and-donts)
- [A] Accounts must be recertified every three months, and employment and residence details kept current. — same source.
- [A] Official LLM-friendly guidance exists elsewhere: "When you simulate Alphas automatically or with an LLM…" (duplicate cache); use LLMs to find similar data fields; an LLM prompt template plus MCP/skill for translating FE to Python Alphas. — [Avoid duplicate simulations](https://platform.worldquantbrain.com/learn/documentation/brain-api/how-can-you-avoid-duplicate-simulations); [Simulation limits](https://platform.worldquantbrain.com/learn/documentation/brain-api/understanding-simulation-limits); [FE→Python](https://platform.worldquantbrain.com/learn/documentation/consultant-information/how-translate-fast-expression-alpha-python-alpha)
- [A] Data Explorer is "Powered by advanced AI technologies, such as NLP". — [How to use the Data Explorer](https://platform.worldquantbrain.com/learn/documentation/understanding-data/how-use-data-explorer)
- [A] Power Pool alphas need a ≥ 100-character human-readable "Idea / Rationale" description. — [Power Pool](https://platform.worldquantbrain.com/learn/documentation/consultant-information/getting-started-power-pool-alphas)
- [C] A third-party review says the BRAIN platform blocks automated (non-API) access to its web pages. — [search summary of quantt.co.uk review](https://www.quantt.co.uk/resources/worldquant-brain)

### Inferences
- The legally safest engine design is human-in-the-loop:
  - humans (or human-curated literature) source hypotheses;
  - automation handles expression templating, parameter sweeps within reasonable grids, dedup, settings search and pre-checks;
  - a human reviews economic rationale before submission;
  - the official API is used (never UI scraping) within published limits.
- Seeding the engine from public GitHub repos of others' alpha expressions risks building on content shared in breach of "DO NOT share your Alpha code". Avoid that.

### Gaps
- The full BRAIN Terms and Conditions and consultant agreement (`/profile/agreements`) were not accessible. These are the controlling documents on automation and AI and must be read by the account holder.
- No explicit official statement on "AI-generated alphas" beyond the automation clause above was found. To clarify: email support@worldquantbrain.com.

---

## 11. 2025–2026 platform changes (dated where possible)

### Takeaway
Most 2025–26 changes are visible in the June-2026 doc mirror, but few have explicit dates. Changes after June 2026 are not captured here.

### Cited Findings
- [A] Genius levels in effect from **1 Jan 2025**, with quarterly re-evaluation. — [Brain Genius](https://platform.worldquantbrain.com/learn/documentation/consultant-information/brain-genius)
- [A] Risk-neutralization settings: SLOW, FAST, SLOW_AND_FAST, RAM (REVERSION_AND_MOMENTUM), STATISTICAL, CROWDING. Risk-neutralized metrics are now computed by default for non-risk-neutralized alphas, using SLOW_AND_FAST. — [Risk Neutralized Alphas](https://platform.worldquantbrain.com/learn/documentation/advanced-topics/getting-started-risk-neutralized-alphas); [Risk Neutralization: Default setting](https://platform.worldquantbrain.com/learn/documentation/advanced-topics/getting-started-risk-neutralized-metrics)
- [A] Investability-constrained metrics, the Max Trade setting (mandatory in ASI/JPN/HKG/KOR/TWN) and the new **Max Position** setting. — [Consultant Features](https://platform.worldquantbrain.com/learn/documentation/consultant-information/consultant-features)
- [A] **Python Alphas** and **BRAIN Labs** (a Python research environment for consultants). — [Python Alphas](https://platform.worldquantbrain.com/learn/documentation/consultant-information/getting-started-brain-python-alphas); [Consultant Features](https://platform.worldquantbrain.com/learn/documentation/consultant-information/consultant-features)
- [A] **Fast D1** (USA, `_fast_d1` fields). — [Fast D1](https://platform.worldquantbrain.com/learn/documentation/advanced-topics/fast-d1-documentation)
- [A] New universes and regions: USA TOP2000, ASI TOP500 and MINVOL10M, GLB MINVOL10M and TOPDIV3000, EUR TOP2500 and TOPCS1600, MEA TOP300, IND. Also the ASI Japan Robustness test and High-Turnover guidance (turnover > 20%). — sources in §3 and §5; [High Turnover Alphas](https://platform.worldquantbrain.com/learn/documentation/discover-brain/getting-started-high-turnover-alphas)
- [A] **Osmosis** point allocation (example dates Feb 2026), **Power Pool** alphas and quotas, the **Dynamic Pyramid Multiplier**, and the Test Period. — sources in §5 and §8
- [B] `cnhkmcp` MCP package releases Feb–Dec 2026. — [PyPI](https://pypi.org/project/cnhkmcp/)

### Gaps
- Release dates for most of the features above.
- Any changes from July to December 2026: new regions, AI features inside BRAIN, changed thresholds. To verify: the in-platform announcements, the Learn "What's new" pages, or re-running `OPTIONS /simulations`.
- The academic paper "AgonAlpha" (arXiv 2608.11250, Aug 2026) on autonomous BRAIN alpha discovery appeared in search but could not be fetched (arxiv.org blocked).
- Note for the team: this session could not reach worldquantbrain.com, worldquant.com, medium.com, arxiv.org or quantt.co.uk. Re-checking with those hosts allowed is recommended.
