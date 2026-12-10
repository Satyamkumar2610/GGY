# Benchmark protocol (report section I, adapted to this codebase)

## Implemented now (`qros bench`)
- Arm **naive**: accept every alpha whose BRAIN checks all pass (community practice).
- Arm **engine**: qros finalists (search gate → validation gate → lock-box + alpha-investing).
- Both evaluated on the SAME simulations in a throwaway ledger on FakeBrain, with ground truth:
  cards in `TRUE_CARDS` express planted effects; `FALSE_CARDS` cannot work by construction.
- Metrics: accepted count, false discoveries, mean sealed-test Sharpe, share of accepted with
  test Sharpe ≤ 0, mean pairwise PnL correlation (redundancy).
- **Null calibration**: M pure-noise strategies; naive `Sharpe ≥ 1.25` accepts vs DSR ≥ 0.95 accepts.

## Regression thresholds (CI should enforce)
- engine `false_discoveries == 0`
- null calibration `dsr_accepts_ge_0.95 == 0` at M = 1,000 and 10,000
- engine finalists mean pairwise correlation < 0.3

## To add (roadmap phase 7)
| Arm | Generator | Isolates |
|---|---|---|
| R | uniform sampling from the typed grammar (`ir/`), fields from objective categories | null baseline |
| T | templates × fields × grid, no bandit, no repair | value of allocation/repair |
| L | LLM writes expressions from objective text, syntax repair only | value of the typed compiler |
| G | strongly typed GP (mutation/crossover over the IR) | value of evolutionary search |
| H | adopted cards, no bandit / repair learning | value of learning components |
| Y | full engine; ablations Y−bandit, Y−repair, Y−surrogate, Y−QD | marginal value per component |

Protocol: equal SUCCESSFUL-simulation budget per arm; randomised daily blocks on live BRAIN;
frozen reference pool (no submissions during the study); `testPeriod` lock-box for every arm;
pre-register endpoints and analysis code hash; ~686 sims/arm to detect a 10% vs 15% pass-rate
difference at α = 0.05, power 0.8; Holm correction across arm pairs; report every arm.

Compliance: arms R, L, G and L3 parts of Y count as "automation as a source of alpha ideas".
Run them on BRAIN only after written WorldQuant confirmation; otherwise run them on FakeBrain or an
offline proxy built from public data and say plainly that results may not transfer.
