"""Statistical gate: reference numbers and null calibration (roadmap phase 5 acceptance)."""

import math

import numpy as np

from qros.bench import null_calibration
from qros.evaluate import stats


def test_expected_max_noise_sharpe_matches_report_tables():
    # report section E: E[max noise Sharpe] on a 5-year window ~1.46 at N=1,000 and ~1.73 at N=10,000
    t = 5 * 252
    assert abs(stats.expected_max_sr(1000, 1 / t) * stats.ANN - 1.46) < 0.01
    assert abs(stats.expected_max_sr(10000, 1 / t) * stats.ANN - 1.73) < 0.01
    assert stats.expected_max_sr(1, 1 / t) == 0.0


def test_psr_basics():
    assert abs(stats.psr(0.0, 0.0, 1000) - 0.5) < 1e-9
    assert stats.psr(0.1, 0.0, 1000) > 0.99
    assert stats.psr(0.1, 0.0, 1000, skew=-2, kurt=10) < stats.psr(0.1, 0.0, 1000)  # fat tails cost confidence


def test_effective_trials():
    assert stats.effective_trials(100, 0.0) == 100
    assert stats.effective_trials(100, 1.0) == 1
    assert 1 < stats.effective_trials(100, 0.5) < 100


def test_dsr_rejects_pure_noise_even_after_many_trials():
    res = null_calibration(m=2000, seed=3)
    assert res["naive_accepts_sharpe_ge_1.25"] >= 1   # multiple testing makes noise look good
    assert res["dsr_accepts_ge_0.95"] == 0           # deflation does not


def test_dsr_accepts_a_genuine_strong_signal():
    # 10-year IS (consultant window [A]); true annual Sharpe 2.5; 200 effective trials.
    # NOTE: on a 5-year window the same signal sits right at the 0.95 bar - deflation is strict
    # by design, which is why the trial budget per region/delay matters.
    rng = np.random.default_rng(0)
    t = 10 * 252
    good = rng.normal(2.5 / stats.ANN, 1, t)
    dsr, _ = stats.deflated_sharpe(good, n_eff=200, var_sr=1 / t)
    assert dsr > 0.95


def test_pbo_detects_selection_on_noise_and_not_on_a_dominant_strategy():
    rng = np.random.default_rng(1)
    noise = rng.normal(0, 1, (1260, 20))
    pbo_noise, _, loss_noise = stats.pbo_cscv(noise)
    assert 0.3 < pbo_noise < 0.8 and loss_noise > 0.3
    good = noise.copy()
    good[:, 0] += 0.25                                # one variant is genuinely better
    pbo_good, _, loss_good = stats.pbo_cscv(good)
    assert pbo_good < 0.1 and loss_good < 0.05


def test_multiple_testing_procedures():
    p = [0.001, 0.01, 0.02, 0.04, 0.5]
    assert stats.holm(p, 0.05) == [True, True, False, False, False]
    assert stats.benjamini_hochberg(p, 0.10) == [True, True, True, True, False]


def test_alpha_investing_spends_and_earns():
    ai = stats.AlphaInvesting(0.05, 0.05)
    rej, spent = ai.test(0.001)
    assert rej and math.isclose(spent, 0.025) and ai.wealth > 0.05
    w = ai.wealth
    rej, _ = ai.test(0.9)
    assert not rej and ai.wealth < w


def test_yearly_stats_and_max_corr():
    r = np.r_[np.full(252, 1.0), np.full(252, -0.1), np.full(252, 0.2)]
    pos, share = stats.yearly_stats(r)
    assert math.isclose(pos, 2 / 3) and share > 0.8
    c, who = stats.max_corr(r, {"same": r * 2, "other": -r})
    assert who == "same" and c > 0.99
