"""
Unit Tests for Real Mobility Feature Export and Pipeline Integrity.

Verifies:
- Feature extraction produces expected shape and valid numeric values
- Provenance specification JSON is valid and complete
- Repeated runs produce strictly deterministic identical outputs
- Raw trajectory files and SHA-256 checksums remain unmodified
- Exactly 2 nodes are exported (no synthetic UAVs injected)
"""

import os
import json
import pytest
import numpy as np
import pandas as pd

from data_engineering.feature_export import (
    export_real_mobility_features,
    FEATURE_PROVENANCE_SPEC
)
from data_engineering.ingestion import compute_file_sha256, load_provenance


def test_feature_provenance_spec():
    """Verify feature provenance dictionary defines all exported fields."""
    required_keys = [
        "timestamp", "node_id", "x_coord_m", "y_coord_m", "z_coord_m",
        "velocity_x_mps", "velocity_y_mps", "velocity_z_mps", "speed_mps",
        "acceleration_mps2", "neighbor_count", "neighbor_distance_m",
        "relative_speed_mps", "radial_velocity_mps", "geometric_let_s",
        "mobility_similarity", "battery_voltage_v", "battery_current_a",
        "battery_power_w", "battery_remaining_pct"
    ]
    for key in required_keys:
        assert key in FEATURE_PROVENANCE_SPEC
        entry = FEATURE_PROVENANCE_SPEC[key]
        assert "definition" in entry
        assert "unit" in entry
        assert "source" in entry
        assert "category" in entry


def test_feature_export_execution(tmp_path):
    """Verify export_real_mobility_features runs and generates valid CSV and JSON."""
    df, csv_path, prov_path = export_real_mobility_features(
        pair_id="PAIR_01",
        comm_range_r=50.0,
        output_dir=str(tmp_path / "processed"),
        metadata_dir=str(tmp_path / "metadata")
    )
    assert os.path.exists(csv_path)
    assert os.path.exists(prov_path)
    assert len(df) > 4000  # 2 nodes * 2800 steps = 5600 rows

    # Verify nodes are strictly 0 and 1 (no synthetic nodes)
    unique_nodes = sorted(df["node_id"].unique().tolist())
    assert unique_nodes == [0, 1]

    # Verify no nulls in critical spatial and kinematic columns
    for col in ["x_coord_m", "y_coord_m", "z_coord_m", "speed_mps", "battery_voltage_v"]:
        assert df[col].isnull().sum() == 0


def test_feature_export_determinism(tmp_path):
    """Verify repeated feature exports produce bit-for-bit identical results."""
    df1, _, _ = export_real_mobility_features(
        pair_id="PAIR_01",
        comm_range_r=50.0,
        output_dir=str(tmp_path / "run1"),
        metadata_dir=str(tmp_path / "run1")
    )
    df2, _, _ = export_real_mobility_features(
        pair_id="PAIR_01",
        comm_range_r=50.0,
        output_dir=str(tmp_path / "run2"),
        metadata_dir=str(tmp_path / "run2")
    )
    pd.testing.assert_frame_equal(df1, df2)


def test_raw_data_remains_unmodified():
    """Verify all raw AMOVFLY files still match their Phase 2 SHA-256 provenance checksums."""
    prov = load_provenance("data/metadata/provenance.json")
    for filename, meta in prov["files"].items():
        filepath = os.path.join("data", "raw", "amovfly", filename)
        assert os.path.exists(filepath)
        curr_hash = compute_file_sha256(filepath)
        assert curr_hash.lower() == meta["sha256"].lower(), (
            f"Raw file {filename} was modified during Phase 3!"
        )
