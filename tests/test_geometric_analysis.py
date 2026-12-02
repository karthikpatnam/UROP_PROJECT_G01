"""
Unit Tests for Geometric Analysis and Exact Quadratic LET Solver.

Covers:
- 3D Euclidean distances (zero, vertical, diagonal, known values)
- Relative velocity, relative speed, and radial velocity (approaching vs diverging vs tangential)
- Group mobility similarity score
- Geometric LET exact quadratic solver across all physical regimes
"""

import math
import pytest
import numpy as np

from data_engineering.geometric_analysis import (
    compute_3d_distance,
    compute_relative_kinematics,
    compute_mobility_similarity,
    compute_geometric_let
)


# ==============================================================================
# 3D Distance Tests
# ==============================================================================
def test_distance_zero_and_identity():
    """Verify distance between identical points is exactly 0.0."""
    p = np.array([12.5, -45.2, 30.0])
    assert compute_3d_distance(p, p) == 0.0


def test_distance_vertical():
    """Verify purely vertical distance calculation."""
    p1 = np.array([10.0, 20.0, 15.0])
    p2 = np.array([10.0, 20.0, 55.0])
    assert compute_3d_distance(p1, p2) == 40.0


def test_distance_diagonal_known_pythagoras():
    """Verify diagonal distance using 3D Pythagorean triples (30-40-0 and 10-20-20)."""
    p1 = np.array([0.0, 0.0, 0.0])
    p2 = np.array([30.0, 40.0, 0.0])
    assert compute_3d_distance(p1, p2) == 50.0

    p3 = np.array([10.0, 20.0, 20.0])
    # sqrt(10^2 + 20^2 + 20^2) = sqrt(100 + 400 + 400) = sqrt(900) = 30.0
    assert compute_3d_distance(p1, p3) == 30.0


# ==============================================================================
# Relative Kinematics Tests
# ==============================================================================
def test_relative_kinematics_equal_velocities():
    """Verify zero relative speed when both UAVs fly with identical velocity."""
    p1 = np.array([0.0, 0.0, 0.0])
    p2 = np.array([50.0, 0.0, 0.0])
    v = np.array([15.0, -10.0, 2.0])

    res = compute_relative_kinematics(p1, v, p2, v)
    assert res["distance_m"] == 50.0
    assert res["rel_speed_mps"] == 0.0
    assert res["radial_velocity_mps"] == 0.0
    assert not res["is_approaching"]
    assert not res["is_diverging"]


def test_relative_kinematics_pure_radial_diverging():
    """Verify radial velocity when UAVs are flying directly away from each other."""
    p1 = np.array([0.0, 0.0, 0.0])
    p2 = np.array([20.0, 0.0, 0.0])
    v1 = np.array([-5.0, 0.0, 0.0])
    v2 = np.array([5.0, 0.0, 0.0])

    res = compute_relative_kinematics(p1, v1, p2, v2)
    assert res["distance_m"] == 20.0
    assert res["rel_speed_mps"] == 10.0
    assert res["radial_velocity_mps"] == 10.0  # diverging at 10 m/s
    assert res["is_diverging"] is True
    assert res["is_approaching"] is False


def test_relative_kinematics_pure_radial_approaching():
    """Verify negative radial velocity when UAVs are converging toward each other."""
    p1 = np.array([0.0, 0.0, 0.0])
    p2 = np.array([100.0, 0.0, 0.0])
    v1 = np.array([12.0, 0.0, 0.0])
    v2 = np.array([-8.0, 0.0, 0.0])

    res = compute_relative_kinematics(p1, v1, p2, v2)
    assert res["distance_m"] == 100.0
    assert res["rel_speed_mps"] == 20.0
    assert res["radial_velocity_mps"] == -20.0  # approaching at 20 m/s
    assert res["is_approaching"] is True
    assert res["is_diverging"] is False


def test_relative_kinematics_pure_tangential_motion():
    """Verify radial separation rate is 0.0 during purely tangential flight."""
    p1 = np.array([0.0, 0.0, 0.0])
    p2 = np.array([50.0, 0.0, 0.0])  # along X axis
    v1 = np.array([0.0, 0.0, 0.0])
    v2 = np.array([0.0, 15.0, 0.0])  # along Y axis (orthogonal to line of sight)

    res = compute_relative_kinematics(p1, v1, p2, v2)
    assert res["distance_m"] == 50.0
    assert res["rel_speed_mps"] == 15.0
    assert abs(res["radial_velocity_mps"]) < 1e-9  # instantaneous radial rate is 0


# ==============================================================================
# Mobility Similarity Tests
# ==============================================================================
def test_mobility_similarity_identical_flight():
    """Verify similarity score is 1.0 for co-located drones flying with identical velocity."""
    p = np.array([10.0, 10.0, 20.0])
    v = np.array([5.0, 5.0, 0.0])
    sim = compute_mobility_similarity(p, v, p, v)
    assert abs(sim - 1.0) < 1e-4


def test_mobility_similarity_divergent_flight():
    """Verify similarity score drops for distant drones flying at different speeds in opposite directions."""
    p1 = np.array([0.0, 0.0, 0.0])
    p2 = np.array([200.0, 200.0, 0.0])
    v1 = np.array([5.0, 0.0, 0.0])
    v2 = np.array([-15.0, 0.0, 0.0])
    sim = compute_mobility_similarity(p1, v1, p2, v2)
    assert sim < 0.3


# ==============================================================================
# Geometric Link Expiration Time (LET) Tests
# ==============================================================================
def test_let_invalid_radius():
    """Verify ValueError is raised if communication radius R <= 0."""
    p = np.array([0.0, 0.0, 0.0])
    v = np.array([1.0, 0.0, 0.0])
    with pytest.raises(ValueError):
        compute_geometric_let(p, v, p, v, comm_range_r=0.0)
    with pytest.raises(ValueError):
        compute_geometric_let(p, v, p, v, comm_range_r=-10.0)


def test_let_stationary_connected_pair():
    """Verify infinite LET when connected pair has zero relative velocity."""
    p1 = np.array([0.0, 0.0, 0.0])
    p2 = np.array([20.0, 0.0, 0.0])  # d = 20m <= R=50m
    v = np.array([0.0, 0.0, 0.0])

    res = compute_geometric_let(p1, v, p2, v, comm_range_r=50.0)
    assert res["is_currently_connected"] is True
    assert res["let_seconds"] == float("inf")
    assert res["entry_time_seconds"] is None
    assert res["condition"] == "ZERO_RELATIVE_VELOCITY_STABLE_LINK"


def test_let_stationary_disconnected_pair():
    """Verify no link and no LET when pair is disconnected and stationary."""
    p1 = np.array([0.0, 0.0, 0.0])
    p2 = np.array([100.0, 0.0, 0.0])  # d = 100m > R=50m
    v = np.array([0.0, 0.0, 0.0])

    res = compute_geometric_let(p1, v, p2, v, comm_range_r=50.0)
    assert res["is_currently_connected"] is False
    assert res["let_seconds"] is None
    assert res["entry_time_seconds"] is None
    assert res["condition"] == "ZERO_RELATIVE_VELOCITY_DISCONNECTED"
    # Unambiguous semantics: connected yields inf, disconnected yields None
    assert res["let_seconds"] != float("inf")


def test_let_moving_apart_analytically_known():
    """
    Analytic Test:
    p1 = [0, 0, 0], p2 = [20, 0, 0] (d = 20m, connected under R = 50m).
    v1 = [-5, 0, 0], v2 = [5, 0, 0] => v_rel = [-10, 0, 0] (moving apart at 10 m/s).
    Distance increases by 10 m/s.
    To reach 50m from 20m takes (50 - 20) / 10 = 3.0 seconds!
    """
    p1 = np.array([0.0, 0.0, 0.0])
    p2 = np.array([20.0, 0.0, 0.0])
    v1 = np.array([-5.0, 0.0, 0.0])
    v2 = np.array([5.0, 0.0, 0.0])

    res = compute_geometric_let(p1, v1, p2, v2, comm_range_r=50.0)
    assert res["is_currently_connected"] is True
    assert abs(res["let_seconds"] - 3.0) < 1e-5


def test_let_moving_together_and_crossing():
    """
    Analytic Test:
    p1 = [-20, 0, 0], p2 = [0, 0, 0] (d = 20m, connected under R = 50m).
    v1 = [10, 0, 0], v2 = [0, 0, 0] => v_rel = [10, 0, 0].
    UAV 1 approaches UAV 2, crosses at t = 2.0s (d = 0m), then continues moving away.
    It leaves R = 50m when p1 reaches +50m, at t = (50 - (-20)) / 10 = 7.0 seconds!
    """
    p1 = np.array([-20.0, 0.0, 0.0])
    p2 = np.array([0.0, 0.0, 0.0])
    v1 = np.array([10.0, 0.0, 0.0])
    v2 = np.array([0.0, 0.0, 0.0])

    res = compute_geometric_let(p1, v1, p2, v2, comm_range_r=50.0)
    assert res["is_currently_connected"] is True
    assert abs(res["let_seconds"] - 7.0) < 1e-5


def test_let_boundary_inward_motion_analytical():
    """
    Phase 3.1.1 Analytical Test: Boundary Entry (d = R, r . v < 0, a > 0).
    At t = 0, nodes are on the communication boundary and moving toward each other.
    With c = 0, the future link expiration time must be the positive root:
        t_expire = -b / a
    where a = v . v and b = 2(r . v).
    
    Verifies that the implementation does NOT encounter a 0/0 condition,
    does NOT incorrectly return 0.0, inf, or None, and matches -b/a exactly.
    """
    # 1. 1D Collinear Inward Entry:
    # d = 50m = R, Node 1 approaches Node 2 at 10 m/s.
    # Crosses center at t = 5s, exits far boundary at t = 10s.
    p1 = np.array([0.0, 0.0, 0.0])
    p2 = np.array([50.0, 0.0, 0.0])
    v1 = np.array([10.0, 0.0, 0.0])
    v2 = np.array([0.0, 0.0, 0.0])

    r = p1 - p2
    v = v1 - v2
    a = float(np.dot(v, v))
    b = float(2.0 * np.dot(r, v))
    expected_1d = -b / a  # -(-1000) / 100 = 10.0s

    res1d = compute_geometric_let(p1, v1, p2, v2, comm_range_r=50.0)
    assert res1d["is_currently_connected"] is True
    assert res1d["let_seconds"] is not None
    assert not math.isinf(res1d["let_seconds"])
    assert res1d["let_seconds"] > 0.0
    assert abs(res1d["let_seconds"] - expected_1d) < 1e-6
    assert res1d["entry_time_seconds"] is None
    assert res1d["condition"] == "CONNECTED_LINK_DEPARTURE_PREDICTED"

    # 2. 3D Oblique Inward Entry:
    # d = sqrt(30^2 + 40^2) = 50m = R.
    # v_rel = [3, 4, 5] m/s => a = 9 + 16 + 25 = 50 (m/s)^2.
    # r = [-30, -40, 0] => r . v = -90 - 160 = -250 < 0 => b = -500.
    # expected t_expire = -b / a = 500 / 50 = 10.0s.
    p3 = np.array([0.0, 0.0, 0.0])
    p4 = np.array([30.0, 40.0, 0.0])
    v3 = np.array([3.0, 4.0, 5.0])
    v4 = np.array([0.0, 0.0, 0.0])

    r_oblique = p3 - p4
    v_oblique = v3 - v4
    a_oblique = float(np.dot(v_oblique, v_oblique))
    b_oblique = float(2.0 * np.dot(r_oblique, v_oblique))
    expected_oblique = -b_oblique / a_oblique  # 10.0s

    res_oblique = compute_geometric_let(p3, v3, p4, v4, comm_range_r=50.0)
    assert res_oblique["is_currently_connected"] is True
    assert res_oblique["let_seconds"] is not None
    assert not math.isinf(res_oblique["let_seconds"])
    assert res_oblique["let_seconds"] > 0.0
    assert abs(res_oblique["let_seconds"] - expected_oblique) < 1e-6
    assert res_oblique["entry_time_seconds"] is None
    assert res_oblique["condition"] == "CONNECTED_LINK_DEPARTURE_PREDICTED"


def test_let_boundary_outward_motion_analytical():
    """
    Phase 3.1.1 Analytical Test: Boundary Departure (d = R, r . v > 0, a > 0).
    At t = 0, nodes are on the boundary and moving away from each other.
    With c = 0 and b > 0, the link expires immediately:
        t_expire = 0.0
    """
    # 1. 1D Collinear Outward Departure:
    p1 = np.array([0.0, 0.0, 0.0])
    p2 = np.array([50.0, 0.0, 0.0])
    v1 = np.array([-10.0, 0.0, 0.0])
    v2 = np.array([0.0, 0.0, 0.0])

    res1d = compute_geometric_let(p1, v1, p2, v2, comm_range_r=50.0)
    assert res1d["is_currently_connected"] is True
    assert res1d["let_seconds"] is not None
    assert abs(res1d["let_seconds"] - 0.0) < 1e-6
    assert res1d["entry_time_seconds"] is None
    assert res1d["condition"] == "CONNECTED_LINK_DEPARTURE_PREDICTED"

    # 2. 3D Oblique Outward Departure:
    # d = sqrt(30^2 + 40^2) = 50m = R.
    # v_rel = [-3, -4, 5] m/s => r = [-30, -40, 0] => r . v = +250 > 0.
    p3 = np.array([0.0, 0.0, 0.0])
    p4 = np.array([30.0, 40.0, 0.0])
    v3 = np.array([-3.0, -4.0, 5.0])
    v4 = np.array([0.0, 0.0, 0.0])

    res_oblique = compute_geometric_let(p3, v3, p4, v4, comm_range_r=50.0)
    assert res_oblique["is_currently_connected"] is True
    assert res_oblique["let_seconds"] is not None
    assert abs(res_oblique["let_seconds"] - 0.0) < 1e-6
    assert res_oblique["entry_time_seconds"] is None
    assert res_oblique["condition"] == "CONNECTED_LINK_DEPARTURE_PREDICTED"


def test_let_numerical_stability_small_velocity():
    """
    Analytic Test for Numerical Stability:
    Tests that Citardauq / Muller stable formulation avoids catastrophic cancellation
    when relative velocity is very small (1e-4 m/s) over a narrow margin (0.1 m).
    Analytic LET = (50.0 - 49.9) / 1e-4 = 1,000.0 seconds.
    """
    p1 = np.array([0.0, 0.0, 0.0])
    p2 = np.array([49.9, 0.0, 0.0])
    v1 = np.array([-1e-4, 0.0, 0.0])
    v2 = np.array([0.0, 0.0, 0.0])

    res = compute_geometric_let(p1, v1, p2, v2, comm_range_r=50.0)
    assert res["is_currently_connected"] is True
    assert abs(res["let_seconds"] - 1000.0) < 1e-3


def test_let_disconnected_with_negative_discriminant():
    """
    Trajectory passes by the communication sphere but never intersects it.
    Discriminant < 0.
    """
    p1 = np.array([0.0, 0.0, 0.0])
    p2 = np.array([100.0, 100.0, 0.0])  # d ~ 141m > R=50m
    v1 = np.array([0.0, 0.0, 0.0])
    v2 = np.array([0.0, 20.0, 0.0])     # flies parallel to Y at X=100m (closest approach = 100m > 50m)

    res = compute_geometric_let(p1, v1, p2, v2, comm_range_r=50.0)
    assert res["is_currently_connected"] is False
    assert res["let_seconds"] is None
    assert res["entry_time_seconds"] is None
    assert res["condition"] == "DISCONNECTED_TRAJECTORY_MISSES_RANGE_SPHERE"


def test_let_disconnected_approaching_future_entry():
    """
    Currently disconnected, but heading directly toward each other.
    Must NOT report LET (since no active link), but can report entry time.
    p1 = [0, 0, 0], p2 = [100, 0, 0] (d = 100m > R=50m).
    v1 = [10, 0, 0], v2 = [0, 0, 0] (approaching at 10 m/s).
    Enters 50m range at t = (100 - 50) / 10 = 5.0 seconds!
    """
    p1 = np.array([0.0, 0.0, 0.0])
    p2 = np.array([100.0, 0.0, 0.0])
    v1 = np.array([10.0, 0.0, 0.0])
    v2 = np.array([0.0, 0.0, 0.0])

    res = compute_geometric_let(p1, v1, p2, v2, comm_range_r=50.0)
    assert res["is_currently_connected"] is False
    assert res["let_seconds"] is None
    assert abs(res["entry_time_seconds"] - 5.0) < 1e-5
    assert res["condition"] == "DISCONNECTED_APPROACHING_FUTURE_LINK_ENTRY"
