"""
test_track_b_mobility_and_streams.py
Unit and Regression Test Suite for Phase 5 Gate 2A Track B Mobility & Pilot Metrics.
"""

import os
import pytest
import numpy as np
import pandas as pd
from data_engineering.generate_track_b_mobility import (
    RPGMGMMobilityGenerator,
    validate_mobility_dataframe,
    compute_pair_cpa
)


def test_rpgm_gm_generation_and_schema():
    """Verify 20 nodes, 2 groups of 10, correct schema and step count."""
    gen = RPGMGMMobilityGenerator(seed=1001, duration=10.0, dt=0.1) # 10s fast test
    df_long, df_wide = gen.generate()

    assert len(df_long["node_id"].unique()) == 20
    assert sorted(df_long["node_id"].unique().tolist()) == list(range(20))
    assert len(df_long[df_long["group_id"] == 0]["node_id"].unique()) == 10
    assert len(df_long[df_long["group_id"] == 1]["node_id"].unique()) == 10

    expected_cols = [
        "timestamp", "node_id", "group_id", "x_m", "y_m", "z_m",
        "vx_mps", "vy_mps", "vz_mps", "speed_mps", "acc_mps2",
        "dist_to_group_center_m"
    ]
    assert list(df_long.columns) == expected_cols
    assert len(df_wide) == 101 # 0.0 to 10.0s at dt=0.1


def test_rpgm_gm_automated_validation_suite():
    """Verify that full 300s Seed 1001 trajectory passes all automated checks."""
    csv_path = "outputs/phase5_gate2_swarm20/mobility_swarm20_seed1001_long.csv"
    if not os.path.exists(csv_path):
        gen = RPGMGMMobilityGenerator(seed=1001, duration=300.0)
        df_long, _ = gen.generate()
    else:
        df_long = pd.read_csv(csv_path)

    val_results = validate_mobility_dataframe(df_long)
    assert bool(val_results["all_checks_passed"]) is True
    assert bool(val_results["node_count_pass"]) is True
    assert bool(val_results["group_structure_pass"]) is True
    assert bool(val_results["speed_bounds_pass"]) is True
    assert bool(val_results["vz_bounds_pass"]) is True
    assert bool(val_results["acc_bounds_pass"]) is True
    assert bool(val_results["boundary_pass"]) is True
    assert bool(val_results["collision_avoidance_pass"]) is True
    assert bool(val_results["group_cohesion_pass"]) is True


def test_rpgm_gm_collision_avoidance_barrier():
    """Verify that inter-UAV separation strictly satisfies d >= 5.0m across all pairs."""
    csv_path = "outputs/phase5_gate2_swarm20/mobility_swarm20_seed1001.csv"
    assert os.path.exists(csv_path)
    df_wide = pd.read_csv(csv_path)

    # Sample every 10 steps (1.0s)
    sub_df = df_wide.iloc[::10]
    min_observed_dist = float("inf")

    for _, row in sub_df.iterrows():
        coords = np.zeros((20, 3))
        for i in range(20):
            coords[i] = [row[f"uav{i}_x"], row[f"uav{i}_y"], row[f"uav{i}_z"]]
        diff = coords[:, np.newaxis, :] - coords[np.newaxis, :, :]
        dist_matrix = np.linalg.norm(diff, axis=-1)
        np.fill_diagonal(dist_matrix, float("inf"))
        step_min = dist_matrix.min()
        if step_min < min_observed_dist:
            min_observed_dist = step_min

    assert min_observed_dist >= 5.0
    assert min_observed_dist > 10.0 # observed ~11.08m with flight level separation


def test_rpgm_gm_determinism_and_seed_separation():
    """Verify bit-exact reproducibility for identical seed and divergence for different seeds."""
    gen1 = RPGMGMMobilityGenerator(seed=1001, duration=20.0)
    df1_long, _ = gen1.generate()

    gen2 = RPGMGMMobilityGenerator(seed=1001, duration=20.0)
    df2_long, _ = gen2.generate()

    # Exact bit-level reproducibility
    diff = np.abs(df1_long[["x_m", "y_m", "z_m"]].values - df2_long[["x_m", "y_m", "z_m"]].values)
    assert np.max(diff) == 0.0

    # Divergence under Seed 1002
    gen3 = RPGMGMMobilityGenerator(seed=1002, duration=20.0)
    df3_long, _ = gen3.generate()

    mean_disp = np.mean(np.linalg.norm(
        df1_long[["x_m", "y_m", "z_m"]].values - df3_long[["x_m", "y_m", "z_m"]].values,
        axis=1
    ))
    assert mean_disp > 5.0 # clear geometric divergence between seeds within 20s


def test_flowmon_swarm20_pilot_metrics():
    """Verify that FlowMonitor XML and summary CSV parse correctly and show valid QoS."""
    csv_summary = "outputs/phase5_gate2_swarm20/metrics_summary_seed1001.csv"
    xml_path = "outputs/phase5_gate2_swarm20/flowmon_swarm20_seed1001.xml"

    assert os.path.exists(csv_summary)
    assert os.path.exists(xml_path)

    df_metrics = pd.read_csv(csv_summary)
    assert len(df_metrics) == 12

    # Check that both intra-cluster and inter-cluster flows are represented
    assert "Intra-Cluster" in df_metrics["flow_type"].values
    assert "Inter-Cluster" in df_metrics["flow_type"].values

    # Check conservation: Tx = Rx + Lost
    tx_sum = df_metrics["tx_packets"].sum()
    rx_sum = df_metrics["rx_packets"].sum()
    lost_sum = df_metrics["lost_packets"].sum()
    assert tx_sum == rx_sum + lost_sum
    assert tx_sum == 34800

    # Aggregate PDR
    agg_pdr = (rx_sum / tx_sum) * 100.0
    assert 75.0 <= agg_pdr <= 95.0

    # Check delays and jitters are finite and positive
    assert (df_metrics["mean_delay_ms"] > 0.0).all()
    assert (df_metrics["mean_jitter_ms"] > 0.0).all()
    assert (df_metrics["mean_delay_ms"] < 50.0).all() # realistic low ad-hoc latency


def test_cpa_constant_separation():
    """Verify CPA when two UAVs fly parallel with identical velocity vectors (v_rel = 0)."""
    p1_0 = np.array([0.0, 0.0, 100.0])
    p1_1 = np.array([1.0, 0.0, 100.0])
    p2_0 = np.array([0.0, 20.0, 100.0])
    p2_1 = np.array([1.0, 20.0, 100.0])
    d_cpa, tau_cpa = compute_pair_cpa(p1_0, p1_1, p2_0, p2_1, dt=0.1)
    assert np.isclose(d_cpa, 20.0)
    assert np.isclose(tau_cpa, 0.0)


def test_cpa_head_on_convergence():
    """Verify CPA when two UAVs converge monotonically towards each other."""
    p1_0 = np.array([0.0, 0.0, 100.0])
    p1_1 = np.array([1.0, 0.0, 100.0])
    p2_0 = np.array([10.0, 0.0, 100.0])
    p2_1 = np.array([9.0, 0.0, 100.0])
    d_cpa, tau_cpa = compute_pair_cpa(p1_0, p1_1, p2_0, p2_1, dt=0.1)
    assert np.isclose(d_cpa, 8.0)
    assert np.isclose(tau_cpa, 0.1)


def test_cpa_closest_approach_between_waypoints():
    """Verify CPA when minimum distance occurs strictly inside interval (0 < tau < dt)."""
    p1_0 = np.array([-5.0, -1.0, 100.0])
    p1_1 = np.array([5.0, -1.0, 100.0])
    p2_0 = np.array([0.0, -10.0, 100.0])
    p2_1 = np.array([0.0, 10.0, 100.0])
    d_cpa, tau_cpa = compute_pair_cpa(p1_0, p1_1, p2_0, p2_1, dt=0.1)
    assert 0.0 < tau_cpa < 0.1
    assert np.isclose(tau_cpa, 0.046, atol=1e-3)
    assert np.isclose(d_cpa, np.sqrt(0.20), atol=1e-3)


def test_cpa_zero_relative_velocity():
    """Verify CPA safe execution when relative velocity magnitude is exactly 0.0."""
    p1_0 = np.array([15.0, 25.0, 85.0])
    p1_1 = np.array([15.0, 25.0, 85.0])
    p2_0 = np.array([15.0, 35.0, 85.0])
    p2_1 = np.array([15.0, 35.0, 85.0])
    d_cpa, tau_cpa = compute_pair_cpa(p1_0, p1_1, p2_0, p2_1, dt=0.1)
    assert np.isclose(d_cpa, 10.0)
    assert np.isclose(tau_cpa, 0.0)


def test_cpa_endpoint_pass_but_inter_waypoint_violation():
    """
    Verify detection of a trajectory pair where endpoint distances are safely above
    the 5.0m threshold (10.3m and 12.1m), but the continuous CPA dips to 0.45m (< 5.0m).
    """
    p1_0 = np.array([-5.0, -1.0, 100.0])
    p1_1 = np.array([5.0, -1.0, 100.0])
    p2_0 = np.array([0.0, -10.0, 100.0])
    p2_1 = np.array([0.0, 10.0, 100.0])

    d_start = np.linalg.norm(p1_0 - p2_0)
    d_end = np.linalg.norm(p1_1 - p2_1)

    assert d_start > 5.0
    assert d_end > 5.0
    assert np.isclose(d_start, np.sqrt(106), atol=1e-2)
    assert np.isclose(d_end, np.sqrt(146), atol=1e-2)

    d_cpa, tau_cpa = compute_pair_cpa(p1_0, p1_1, p2_0, p2_1, dt=0.1)
    assert d_cpa < 5.0
    assert np.isclose(d_cpa, np.sqrt(0.20), atol=1e-2)

