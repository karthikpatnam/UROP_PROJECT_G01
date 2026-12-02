"""
Unit Tests for RealMobilityAdapter and Playback Engine.

Verifies:
- File loading and metadata mapping
- Correct UAV IDs and node mapping
- Timestamps and temporal bounds
- Position and velocity retrieval
- Strict rejection of extrapolation outside observed flight
- Deterministic step-by-step playback
"""

import pytest
import numpy as np
from data_engineering.mobility_adapter import RealMobilityAdapter


@pytest.fixture
def adapter():
    return RealMobilityAdapter(pair_id="PAIR_01")


def test_adapter_initialization(adapter):
    """Verify adapter initializes correctly with valid configuration and files."""
    assert adapter.pair_id == "PAIR_01"
    assert adapter.total_steps > 2000
    assert adapter.t_start == 0.0
    assert adapter.t_end >= 550.0
    assert len(adapter.node_id_map) == 2


def test_adapter_node_mapping(adapter):
    """Verify canonical UAV IDs are correctly mapped to integer node IDs."""
    assert adapter.node_id_map["UAV_RED_01"] == 0
    assert adapter.node_id_map["UAV_YELLOW_01"] == 1
    assert adapter.reverse_node_map[0] == "UAV_RED_01"
    assert adapter.reverse_node_map[1] == "UAV_YELLOW_01"


def test_deterministic_step_playback(adapter):
    """Verify step-by-step playback advances deterministically."""
    adapter.reset_playback()
    snap0 = adapter.step()
    assert snap0 is not None
    assert snap0["step_index"] == 0
    assert snap0["time_elapsed_s"] == 0.0

    snap1 = adapter.step()
    assert snap1 is not None
    assert snap1["step_index"] == 1
    assert snap1["time_elapsed_s"] > 0.0
    assert abs(snap1["time_elapsed_s"] - adapter.nominal_dt) < 1e-3


def test_get_snapshot_at_index_bounds(adapter):
    """Verify index boundary enforcement."""
    snap_first = adapter.get_snapshot_at_index(0)
    assert snap_first["step_index"] == 0

    snap_last = adapter.get_snapshot_at_index(adapter.total_steps - 1)
    assert snap_last["step_index"] == adapter.total_steps - 1

    with pytest.raises(IndexError):
        adapter.get_snapshot_at_index(-1)

    with pytest.raises(IndexError):
        adapter.get_snapshot_at_index(adapter.total_steps + 10)


def test_strict_no_extrapolation(adapter):
    """Verify that requesting timestamps outside observed flight raises ValueError."""
    # Negative time before takeoff
    with pytest.raises(ValueError, match="outside observed flight range"):
        adapter.get_snapshot_at_time(-5.0)

    # Time beyond observed flight duration
    with pytest.raises(ValueError, match="outside observed flight range"):
        adapter.get_snapshot_at_time(adapter.t_end + 10.0)


def test_kinematics_retrieval(adapter):
    """Verify that retrieved nodes conform to UAVNode API with 3D vectors."""
    snap = adapter.get_snapshot_at_index(100)
    node0 = snap["nodes"][0]
    node1 = snap["nodes"][1]

    assert len(node0.position) == 3
    assert len(node0.velocity) == 3
    assert node0.speed >= 0.0
    assert 0.0 <= node0.residual_energy <= 100.0

    # Ensure positions are non-trivial (real test field coordinates)
    assert not np.allclose(node0.position, [0.0, 0.0, 0.0])
    assert not np.allclose(node1.position, [0.0, 0.0, 0.0])
    assert not np.array_equal(node0.position, node1.position)


def test_pair_02_loading():
    """Verify PAIR_02 can also be loaded and stepped without error."""
    adapter2 = RealMobilityAdapter(pair_id="PAIR_02")
    assert adapter2.pair_id == "PAIR_02"
    assert adapter2.total_steps > 2000
    snap = adapter2.get_snapshot_at_index(50)
    assert snap["inter_uav_distance_m"] > 0.0
