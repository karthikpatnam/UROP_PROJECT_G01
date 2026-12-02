"""
Unit Tests for Geometric Network Topology and Churn Tracker.

Covers:
- Geometric connectivity graph generation (d <= R)
- Radius sensitivity (10m, 25m, 50m, 75m, 100m)
- Boundary conditions (d == R)
- Connected components and isolated node identification
- Link appearance, disappearance, and churn accumulation
- Empty and single-node edge cases
"""

import pytest
import numpy as np
from data_engineering.topology import GeometricTopologyTracker


def test_topology_two_nodes_within_range():
    """Verify single edge and 1 connected component when distance <= R."""
    tracker = GeometricTopologyTracker(comm_range_r=50.0)
    pos = {
        0: np.array([0.0, 0.0, 0.0]),
        1: np.array([30.0, 0.0, 0.0])  # d = 30m <= 50m
    }
    metrics = tracker.evaluate_snapshot(pos, "2024-11-30T14:50:00.000Z", 0.0)

    assert metrics["edge_count"] == 1
    assert (0, 1) in metrics["edges"] or (1, 0) in metrics["edges"]
    assert metrics["degrees"][0] == 1
    assert metrics["degrees"][1] == 1
    assert metrics["isolated_node_count"] == 0
    assert metrics["connected_components_count"] == 1
    assert metrics["connectivity_ratio"] == 1.0


def test_topology_two_nodes_out_of_range():
    """Verify 0 edges, 2 isolated nodes, and 2 connected components when distance > R."""
    tracker = GeometricTopologyTracker(comm_range_r=50.0)
    pos = {
        0: np.array([0.0, 0.0, 0.0]),
        1: np.array([80.0, 0.0, 0.0])  # d = 80m > 50m
    }
    metrics = tracker.evaluate_snapshot(pos, "2024-11-30T14:50:00.000Z", 0.0)

    assert metrics["edge_count"] == 0
    assert metrics["isolated_node_count"] == 2
    assert sorted(metrics["isolated_nodes"]) == [0, 1]
    assert metrics["connected_components_count"] == 2
    assert metrics["connectivity_ratio"] == 0.0


def test_topology_boundary_exact_r():
    """Verify link is established when distance is exactly equal to R."""
    tracker = GeometricTopologyTracker(comm_range_r=50.0)
    pos = {
        0: np.array([0.0, 0.0, 0.0]),
        1: np.array([50.0, 0.0, 0.0])  # d == 50.0m
    }
    metrics = tracker.evaluate_snapshot(pos, "2024-11-30T14:50:00.000Z", 0.0)
    assert metrics["edge_count"] == 1
    assert metrics["isolated_node_count"] == 0


def test_topology_link_appearance_and_disappearance_churn():
    """Verify link appearance, disappearance, and churn accumulation over consecutive steps."""
    tracker = GeometricTopologyTracker(comm_range_r=50.0)

    # Step 1: Disconnected (d = 60m > 50m)
    p_step1 = {0: np.array([0.0, 0.0, 0.0]), 1: np.array([60.0, 0.0, 0.0])}
    s1 = tracker.evaluate_snapshot(p_step1, "t1", 0.0)
    assert s1["edge_count"] == 0
    assert s1["link_churn"] == 0

    # Step 2: Nodes move closer -> Link appears (d = 40m <= 50m)
    p_step2 = {0: np.array([0.0, 0.0, 0.0]), 1: np.array([40.0, 0.0, 0.0])}
    s2 = tracker.evaluate_snapshot(p_step2, "t2", 1.0)
    assert s2["edge_count"] == 1
    assert s2["new_links"] == 1
    assert s2["lost_links"] == 0
    assert s2["link_churn"] == 1  # 1 link appeared

    # Step 3: Nodes move apart -> Link disappears (d = 70m > 50m)
    p_step3 = {0: np.array([0.0, 0.0, 0.0]), 1: np.array([70.0, 0.0, 0.0])}
    s3 = tracker.evaluate_snapshot(p_step3, "t3", 2.0)
    assert s3["edge_count"] == 0
    assert s3["new_links"] == 0
    assert s3["lost_links"] == 1
    assert s3["link_churn"] == 1  # 1 link lost

    summary = tracker.compute_aggregate_summary()
    assert summary["total_snapshots"] == 3
    assert summary["total_link_churn"] == 2


def test_topology_radius_sensitivity_scale():
    """Verify monotonicity with respect to communication radius."""
    pos = {
        0: np.array([0.0, 0.0, 0.0]),
        1: np.array([45.0, 0.0, 0.0])  # d = 45m
    }
    # For R in [10, 25], d > R => 0 edges
    for r in [10.0, 25.0]:
        trk = GeometricTopologyTracker(comm_range_r=r)
        s = trk.evaluate_snapshot(pos, "t", 0.0)
        assert s["edge_count"] == 0

    # For R in [50, 75, 100], d <= R => 1 edge
    for r in [50.0, 75.0, 100.0]:
        trk = GeometricTopologyTracker(comm_range_r=r)
        s = trk.evaluate_snapshot(pos, "t", 0.0)
        assert s["edge_count"] == 1


def test_topology_single_node_edge_case():
    """Verify single isolated node behaves gracefully."""
    tracker = GeometricTopologyTracker(comm_range_r=50.0)
    pos = {0: np.array([10.0, 20.0, 30.0])}
    metrics = tracker.evaluate_snapshot(pos, "t", 0.0)

    assert metrics["edge_count"] == 0
    assert metrics["node_count"] == 1
    assert metrics["isolated_node_count"] == 1
    assert metrics["connected_components_count"] == 1
    assert metrics["connectivity_ratio"] == 0.0
