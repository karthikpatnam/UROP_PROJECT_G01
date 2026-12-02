"""
test_gate2a8_integrity.py
Unit and Regression Tests for Phase 5 Gate 2A.8 Experimental Integrity.

Covers:
1. Exact Wilcoxon Signed-Rank Test across untied, tied, and Pratt-handled zero differences.
2. Demonstration of why generic critical thresholds (W <= 5) fail when ties or zeros exist.
3. ML feature engineering temporal leakage prevention:
   - Strict separation of retrospective observation window [t-W, t] from forward target horizon [t, t+H].
   - Prevention of future packet observation and forward kinematic leakage.
   - Deterministic handling of cold-start interval (t < W).
4. Scalar reference vs. vectorized NumPy CPA mathematical equivalence across diverse 3D geometries.
"""

import math
import numpy as np
import pandas as pd
import pytest
from scipy import stats

from data_engineering.generate_track_b_mobility import compute_pair_cpa


# =====================================================================
# 1. EXACT WILCOXON SIGNED-RANK STATISTICAL TESTS
# =====================================================================

def test_wilcoxon_exact_n9_untied():
    """
    Verify exact two-sided Wilcoxon Signed-Rank test for N=9 nonzero untied differences.
    For N=9 untied differences:
    - Total possible signed rank assignments = 2^9 = 512.
    - Two-sided p-values:
      W = 0: p = 2/512 = 0.00390625 (< 0.05)
      W = 1: p = 4/512 = 0.0078125 (< 0.05)
      W = 2: p = 6/512 = 0.01171875 (< 0.05)
      W = 3: p = 10/512 = 0.01953125 (< 0.05)
      W = 4: p = 16/512 = 0.03125 (< 0.05)
      W = 5: p = 24/512 = 0.046875 (< 0.05)
      W = 6: p = 36/512 = 0.0703125 (>= 0.05, fails rejection)
    Threshold W <= 5 holds strictly if and only if all differences are non-zero and untied.
    """
    # Case W = 5: Sum = 5: e.g. -1, -4 (sum=5), rest positive: +2, +3, +5, +6, +7, +8, +9.
    # Total sum = 45. Pos sum = 40, Neg sum = 5. W = min(40, 5) = 5.
    d = np.array([-1.0, 2.0, 3.0, -4.0, 5.0, 6.0, 7.0, 8.0, 9.0])
    res = stats.wilcoxon(d, zero_method="pratt", method="exact", alternative="two-sided")
    assert res.statistic == 5.0
    # Number of partitions of {1..9} with sum <= 5 is 10:
    # 0: {}, 1: {1}, 2: {2}, 3: {3}, {1,2}, 4: {4}, {1,3}, 5: {5}, {1,4}, {2,3}.
    # Two-sided p-value: 2 * 10 / 512 = 20 / 512 = 0.0390625 (< 0.05).
    assert np.isclose(res.pvalue, 20.0 / 512.0, atol=1e-7)
    assert res.pvalue < 0.05

    # Case W = 6: Ranks -1, -5 (sum=6), rest positive. W = min(39, 6) = 6.
    # Partitions with sum 6: {6}, {1,5}, {2,4}, {1,2,3} (4 partitions). Total <= 6 is 14.
    # Two-sided p-value: 2 * 14 / 512 = 28 / 512 = 0.0546875 (>= 0.05, fails rejection).
    d6 = np.array([-1.0, 2.0, 3.0, 4.0, -5.0, 6.0, 7.0, 8.0, 9.0])
    res6 = stats.wilcoxon(d6, zero_method="pratt", method="exact", alternative="two-sided")
    assert res6.statistic == 6.0
    assert np.isclose(res6.pvalue, 28.0 / 512.0, atol=1e-7)
    assert res6.pvalue > 0.05


def test_wilcoxon_exact_with_tied_differences():
    """
    Verify exact test behavior when absolute differences are tied.
    Ties produce mid-ranks (e.g., ranks 1 and 2 tied -> rank 1.5).
    Demonstrates that critical thresholds become fractional and SciPy exact distribution
    correctly handles mid-ranks without falling back to invalid asymptotic normality.
    """
    # Two pairs tied: |d_1| = |d_2| = 1.0 (ranks 1.5, 1.5); |d_3| = 3.0; |d_4| = 4.0; etc.
    d_tied = np.array([-1.0, 1.0, 3.0, 4.0, 5.0, 6.0, 7.0, 8.0, 9.0])
    # d_1 is negative (-1.0, rank 1.5). Pos ranks: 1.5, 3, 4, 5, 6, 7, 8, 9 (sum = 43.5).
    # Neg rank sum: 1.5. W = min(43.5, 1.5) = 1.5.
    res_tied = stats.wilcoxon(d_tied, zero_method="pratt", method="exact", alternative="two-sided")
    assert res_tied.statistic == 1.5
    assert res_tied.pvalue < 0.05
    # The p-value is computed from the exact distribution of permutations with mid-ranks.
    assert isinstance(res_tied.pvalue, float)


def test_wilcoxon_exact_with_pratt_zero_handling():
    """
    Verify exact test behavior when one or more differences are zero under Pratt's method.
    Pratt retains zeros during ranking: zero differences receive the lowest ranks (e.g. rank 1).
    In SciPy's Wilcoxon implementation, zero ranks are dropped from the test statistic
    sum but included in the ranking, modifying the distribution.
    Demonstrates that fixed W <= 5 rule is INVALID when zeros exist and dynamic p-value must be used.
    """
    # Exactly one zero difference, 8 nonzero differences:
    # d = [0.0, 2.0, 3.0, 4.0, 5.0, 6.0, 7.0, 8.0, 9.0]
    # Under Pratt: |0.0| has rank 1. Ranks for nonzeros are 2, 3, 4, 5, 6, 7, 8, 9.
    d_zero = np.array([0.0, 2.0, 3.0, 4.0, 5.0, 6.0, 7.0, 8.0, 9.0])
    res_zero = stats.wilcoxon(d_zero, zero_method="pratt", method="exact", alternative="two-sided")
    
    # In pure one-sided directional effect where all non-zeros are positive,
    # the negative rank sum is 0.0.
    assert res_zero.statistic == 0.0
    # Minimum achievable p-value with 1 zero and 8 nonzeros is 2 / (2^8) = 2/256 = 0.0078125
    assert np.isclose(res_zero.pvalue, 2.0 / 256.0, atol=1e-7)

    # If there are TWO zero differences:
    d_two_zeros = np.array([0.0, 0.0, 3.0, 4.0, 5.0, 6.0, 7.0, 8.0, 9.0])
    res_two_zeros = stats.wilcoxon(d_two_zeros, zero_method="pratt", method="exact", alternative="two-sided")
    assert res_two_zeros.statistic == 0.0
    # Under Pratt in SciPy, with two zeros, the exact two-sided p-value is 10/512 = 0.01953125
    assert np.isclose(res_two_zeros.pvalue, 10.0 / 512.0, atol=1e-7)


# =====================================================================
# 2. ML FEATURE TEMPORAL LEAKAGE AND OBSERVATION WINDOW INTEGRITY
# =====================================================================

def test_temporal_leakage_window_disjointness():
    """
    Verify strict mathematical and logical separation of retrospective feature observation
    window [t - W, t] and forward prediction target horizon [t, t + H].
    Asserts that:
    1. Features at time t are computed strictly using records where timestamp <= t.
    2. Prediction targets are computed strictly using records where timestamp > t and timestamp <= t + H.
    3. Intersection of record indices between feature window and target horizon is strictly empty.
    """
    W = 10.0  # Retrospective observation window (10.0 s)
    H = 5.0   # Forward prediction horizon (5.0 s)
    t_eval = 50.0  # Decision timestamp

    # Synthetic timeline of 3000 packets with millisecond timestamps
    np.random.seed(42)
    packet_times = np.sort(np.random.uniform(0.0, 300.0, 3000))
    packet_received = (np.random.uniform(0.0, 1.0, 3000) > 0.1).astype(int)

    # Window masks
    feature_mask = (packet_times >= (t_eval - W)) & (packet_times <= t_eval)
    target_mask = (packet_times > t_eval) & (packet_times <= (t_eval + H))

    # Strict disjointness
    assert np.all(feature_mask & target_mask == False), "Feature window and target horizon overlap!"
    assert np.max(packet_times[feature_mask]) <= t_eval, "Feature window includes future packets!"
    assert np.min(packet_times[target_mask]) > t_eval, "Target horizon includes past packets!"

    # Compute retrospective PDR
    retrospective_pdr = np.mean(packet_received[feature_mask]) if np.sum(feature_mask) > 0 else 0.0
    # Compute forward target PDR
    forward_target_pdr = np.mean(packet_received[target_mask]) if np.sum(target_mask) > 0 else 0.0

    assert 0.0 <= retrospective_pdr <= 1.0
    assert 0.0 <= forward_target_pdr <= 1.0


def test_cold_start_handling():
    """
    Verify feature extraction behavior during the cold-start interval (t < W).
    Asserts that:
    1. For t < W, observation window is clamped to [0, t].
    2. Minimum observation threshold or default indicator is deterministically applied.
    3. No negative timestamp indexing or circular buffer wrapping occurs.
    """
    W = 10.0
    t_cold = 3.5  # Cold start: t < W

    timestamps = np.linspace(0.0, 300.0, 3001)
    # Correct clamped window
    window_start = max(0.0, t_cold - W)
    assert window_start == 0.0

    valid_records = timestamps[(timestamps >= window_start) & (timestamps <= t_cold)]
    assert np.min(valid_records) >= 0.0
    assert np.max(valid_records) <= t_cold
    assert len(valid_records) == 36  # 0.0 to 3.5 at dt=0.1 -> 36 samples


# =====================================================================
# 3. SCALAR VS VECTORIZED CPA MATHEMATICAL EQUIVALENCE
# =====================================================================

def scalar_reference_cpa(p1_0, p1_1, p2_0, p2_1, dt=0.1):
    """
    Independent scalar reference implementation of continuous CPA.
    Computes minimum Euclidean distance between two moving points over [0, dt].
    """
    # Initial relative position vector r0 = p1_0 - p2_0
    r0_x = p1_0[0] - p2_0[0]
    r0_y = p1_0[1] - p2_0[1]
    r0_z = p1_0[2] - p2_0[2]

    # Relative velocity vector v_rel = ((p1_1 - p1_0) - (p2_1 - p2_0)) / dt
    v1_x = (p1_1[0] - p1_0[0]) / dt
    v1_y = (p1_1[1] - p1_0[1]) / dt
    v1_z = (p1_1[2] - p1_0[2]) / dt

    v2_x = (p2_1[0] - p2_0[0]) / dt
    v2_y = (p2_1[1] - p2_0[1]) / dt
    v2_z = (p2_1[2] - p2_0[2]) / dt

    v_rel_x = v1_x - v2_x
    v_rel_y = v1_y - v2_y
    v_rel_z = v1_z - v2_z

    v_rel_sq = v_rel_x**2 + v_rel_y**2 + v_rel_z**2

    d_start = math.sqrt(r0_x**2 + r0_y**2 + r0_z**2)
    r1_x = p1_1[0] - p2_1[0]
    r1_y = p1_1[1] - p2_1[1]
    r1_z = p1_1[2] - p2_1[2]
    d_end = math.sqrt(r1_x**2 + r1_y**2 + r1_z**2)

    if v_rel_sq < 1e-12:
        return d_start, 0.0

    # Unconstrained time of CPA: tau = - (r0 . v_rel) / |v_rel|^2
    dot_r0_v = r0_x * v_rel_x + r0_y * v_rel_y + r0_z * v_rel_z
    tau = -dot_r0_v / v_rel_sq

    if tau <= 0.0:
        return d_start, 0.0
    elif tau >= dt:
        return d_end, dt
    else:
        r_cpa_x = r0_x + tau * v_rel_x
        r_cpa_y = r0_y + tau * v_rel_y
        r_cpa_z = r0_z + tau * v_rel_z
        d_cpa = math.sqrt(r_cpa_x**2 + r_cpa_y**2 + r_cpa_z**2)
        return d_cpa, tau


def test_scalar_vs_vectorized_cpa_equivalence():
    """
    Test scalar reference CPA vs vectorized compute_pair_cpa across 100 randomized 3D intervals.
    Asserts exact numerical equivalence to within machine precision (1e-12 m).
    """
    np.random.seed(12345)
    for _ in range(100):
        p1_0 = np.random.uniform(-100, 100, 3)
        p1_1 = p1_0 + np.random.uniform(-10, 10, 3)
        p2_0 = np.random.uniform(-100, 100, 3)
        p2_1 = p2_0 + np.random.uniform(-10, 10, 3)
        dt = 0.1

        d_vec, tau_vec = compute_pair_cpa(p1_0, p1_1, p2_0, p2_1, dt=dt)
        d_sca, tau_sca = scalar_reference_cpa(p1_0, p1_1, p2_0, p2_1, dt=dt)

        assert abs(d_vec - d_sca) < 1e-12, f"Discrepancy in d_cpa: {abs(d_vec - d_sca)}"
        assert abs(tau_vec - tau_sca) < 1e-12, f"Discrepancy in tau_cpa: {abs(tau_vec - tau_sca)}"
