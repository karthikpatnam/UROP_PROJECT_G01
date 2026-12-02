"""
Automated Test Suite for AMOVFLY Data Engineering Pipeline.

Covers the 8 mandatory test categories:
1. File loading and raw data immutability verification
2. Schema conformity (23 columns, correct names and types)
3. Timestamps and temporal monotonicity
4. Coordinate transformations and geodetic round-trip precision
5. Trajectory processing and cleaning
6. Multi-UAV temporal synchronization and grid alignment
7. Derived kinematics consistency (speed, acceleration, power)
8. Physical boundaries and data integrity
"""

import os
import pytest
import numpy as np
import pandas as pd

from data_engineering.coordinate_transforms import (
    geodetic_to_ecef,
    ecef_to_geodetic,
    ecef_to_enu,
    enu_to_ecef,
    geodetic_to_enu,
    enu_to_geodetic,
    haversine_distance_m,
    euclidean_distance_3d,
)
from data_engineering.ingestion import (
    compute_file_sha256,
    verify_file_integrity,
    load_provenance,
    load_selected_flights_config,
    load_raw_flight_csv,
)
from data_engineering.preprocessing import (
    preprocess_flight_dataframe,
    STANDARDIZED_COLUMNS,
)
from data_engineering.synchronization import synchronize_flight_pair
from data_engineering.validation import (
    validate_trajectory_dataframe,
    validate_synchronized_pair,
)


@pytest.fixture(scope="module")
def config():
    return load_selected_flights_config("data/metadata/selected_flights.json")


@pytest.fixture(scope="module")
def provenance():
    return load_provenance("data/metadata/provenance.json")


@pytest.fixture(scope="module")
def sample_pair(config):
    pair_cfg = config["selected_flight_pairs"][0]
    origin = config["unified_reference_origin"]
    
    df1_raw = load_raw_flight_csv(pair_cfg["uav1"]["source_file"], verify_checksum=True)
    df2_raw = load_raw_flight_csv(pair_cfg["uav2"]["source_file"], verify_checksum=True)

    df1_clean = preprocess_flight_dataframe(
        raw_df=df1_raw,
        flight_id=pair_cfg["uav1"]["flight_id"],
        uav_id=pair_cfg["uav1"]["uav_id"],
        takeoff_datetime_str=pair_cfg["uav1"]["takeoff_datetime_str"],
        origin_lat=origin["latitude_deg"],
        origin_lon=origin["longitude_deg"],
        origin_alt=origin["altitude_m"]
    )
    df2_clean = preprocess_flight_dataframe(
        raw_df=df2_raw,
        flight_id=pair_cfg["uav2"]["flight_id"],
        uav_id=pair_cfg["uav2"]["uav_id"],
        takeoff_datetime_str=pair_cfg["uav2"]["takeoff_datetime_str"],
        origin_lat=origin["latitude_deg"],
        origin_lon=origin["longitude_deg"],
        origin_alt=origin["altitude_m"]
    )
    df1_sync, df2_sync, pairwise = synchronize_flight_pair(df1_clean, df2_clean, resample_interval_s=0.2)
    return {
        "cfg": pair_cfg,
        "df1_clean": df1_clean,
        "df2_clean": df2_clean,
        "df1_sync": df1_sync,
        "df2_sync": df2_sync,
        "pairwise": pairwise
    }


# ==============================================================================
# Category 1: File Loading & Raw Data Immutability
# ==============================================================================
def test_category_1_raw_file_integrity(provenance):
    """Test that all raw flight CSVs exist and exactly match their provenance SHA-256 checksums."""
    for filename, meta in provenance["files"].items():
        filepath = os.path.join("data", "raw", "amovfly", filename)
        assert os.path.exists(filepath), f"Raw file missing: {filepath}"
        actual_hash = compute_file_sha256(filepath)
        assert actual_hash.lower() == meta["sha256"].lower(), (
            f"Checksum mismatch for {filename}! Raw data has been altered."
        )


def test_category_1_raw_loader_raises_on_tamper(tmp_path):
    """Test that loader raises ValueError when checksum does not match."""
    dummy_file = tmp_path / "tampered.csv"
    dummy_file.write_text("dummy,content\n1,2\n")
    with pytest.raises(ValueError, match="Integrity check failed"):
        load_raw_flight_csv(str(dummy_file), expected_sha256="0000000000000000000000000000000000000000000000000000000000000000")


# ==============================================================================
# Category 2: Schema Conformity (23 Columns)
# ==============================================================================
def test_category_2_schema_columns(sample_pair):
    """Test that processed DataFrames contain exactly all 23 required standardized columns."""
    df1 = sample_pair["df1_clean"]
    df2 = sample_pair["df2_clean"]
    assert list(df1.columns) == STANDARDIZED_COLUMNS
    assert list(df2.columns) == STANDARDIZED_COLUMNS
    assert len(df1.columns) == 23


def test_category_2_column_types(sample_pair):
    """Verify numeric data types in the processed dataset."""
    df = sample_pair["df1_clean"]
    for col in ["latitude", "longitude", "altitude_m", "x_coord_m", "y_coord_m", "z_coord_m",
                "speed_mps", "acceleration_mps2", "battery_voltage_v"]:
        assert np.issubdtype(df[col].dtype, np.floating)


# ==============================================================================
# Category 3: Timestamps & Monotonicity
# ==============================================================================
def test_category_3_monotonic_time(sample_pair):
    """Verify time_elapsed_s is strictly positive and monotonically increasing."""
    df1 = sample_pair["df1_clean"]
    t = df1["time_elapsed_s"].values
    dt = np.diff(t)
    assert np.all(dt > 0.0), "Time steps must be strictly positive"
    assert t[0] >= 0.0
    assert len(t) > 2000


def test_category_3_iso_timestamp_format(sample_pair):
    """Verify timestamp strings follow valid ISO-8601 UTC format."""
    df1 = sample_pair["df1_clean"]
    ts0 = df1["timestamp"].iloc[0]
    assert ts0.endswith("Z")
    assert "T" in ts0
    assert len(ts0) >= 23


# ==============================================================================
# Category 4: Geodesy & Coordinate Transformations
# ==============================================================================
def test_category_4_geodesy_round_trip():
    """Verify round-trip WGS84 Geodetic -> ECEF -> ENU -> ECEF -> Geodetic accuracy is sub-millimeter."""
    lat_orig = 34.030512
    lon_orig = 108.756821
    alt_orig = 45.2

    lat0, lon0, alt0 = 34.029914, 108.756545, 0.0

    # 1. Geodetic -> ENU
    e, n, u = geodetic_to_enu(lat_orig, lon_orig, alt_orig, lat0, lon0, alt0)

    # 2. ENU -> Geodetic
    lat_rt, lon_rt, alt_rt = enu_to_geodetic(e, n, u, lat0, lon0, alt0)

    # Check accuracy
    assert abs(lat_rt - lat_orig) < 1e-9, f"Latitude discrepancy: {lat_rt - lat_orig}"
    assert abs(lon_rt - lon_orig) < 1e-9, f"Longitude discrepancy: {lon_rt - lon_orig}"
    assert abs(alt_rt - alt_orig) < 1e-4, f"Altitude discrepancy: {alt_rt - alt_orig}"


def test_category_4_enu_metric_scale():
    """Verify local ENU coordinates produce metric distances consistent with Haversine distance."""
    lat1, lon1 = 34.029914, 108.756545
    lat2, lon2 = 34.030624, 108.757262
    h_dist = haversine_distance_m(lat1, lon1, lat2, lon2)

    e1, n1, _ = geodetic_to_enu(lat1, lon1, 0.0, lat1, lon1, 0.0)
    e2, n2, _ = geodetic_to_enu(lat2, lon2, 0.0, lat1, lon1, 0.0)
    enu_dist = np.sqrt((e2 - e1)**2 + (n2 - n1)**2)

    # Within 0.2% discrepancy between ellipsoidal and spherical models over ~100m
    rel_error = abs(enu_dist - h_dist) / h_dist
    assert rel_error < 0.005, f"Relative error {rel_error} exceeds 0.5%"


# ==============================================================================
# Category 5: Trajectory Processing & Validation
# ==============================================================================
def test_category_5_trajectory_validation(sample_pair):
    """Verify that processed trajectories pass all validation checks without errors."""
    val1 = validate_trajectory_dataframe(sample_pair["df1_clean"])
    val2 = validate_trajectory_dataframe(sample_pair["df2_clean"])

    assert val1["passed"] is True
    assert val2["passed"] is True
    assert val1["schema_valid"] is True
    assert val2["schema_valid"] is True
    assert val1["monotonic_time"] is True
    assert val2["monotonic_time"] is True


# ==============================================================================
# Category 6: Multi-UAV Temporal Synchronization
# ==============================================================================
def test_category_6_synchronization_alignment(sample_pair):
    """Verify that synchronized trajectories have identical timestamps and row counts."""
    sync1 = sample_pair["df1_sync"]
    sync2 = sample_pair["df2_sync"]
    pw = sample_pair["pairwise"]

    assert len(sync1) == len(sync2) == len(pw)
    assert np.array_equal(sync1["timestamp"].values, sync2["timestamp"].values)
    assert np.array_equal(sync1["time_elapsed_s"].values, sync2["time_elapsed_s"].values)

    # Check pair validation function
    val_pair = validate_synchronized_pair(sync1, sync2, pw)
    assert val_pair["pair_validation_passed"] is True
    assert val_pair["timestamp_match"] is True
    assert val_pair["zero_or_negative_distance_count"] == 0


def test_category_6_inter_uav_distance_range(sample_pair):
    """Verify inter-UAV distance values are realistic (> 0 and < 300m for visual line-of-sight test)."""
    pw = sample_pair["pairwise"]
    dist = pw["inter_uav_distance_m"].values
    assert np.all(dist > 0.0)
    assert dist.min() >= 1.0  # Safe physical separation
    assert dist.max() <= 200.0  # Test field boundary


# ==============================================================================
# Category 7: Derived Kinematics Verification
# ==============================================================================
def test_category_7_speed_and_acceleration_formula(sample_pair):
    """Verify speed_mps = sqrt(vx^2 + vy^2 + vz^2) and acceleration_mps2 = sqrt(ax^2 + ay^2 + az^2)."""
    df = sample_pair["df1_clean"]
    
    expected_speed = np.sqrt(
        df["velocity_x_mps"]**2 + df["velocity_y_mps"]**2 + df["velocity_z_mps"]**2
    )
    diff_speed = np.abs(df["speed_mps"].values - expected_speed.values)
    assert np.max(diff_speed) < 1e-3, "Speed magnitude formula discrepancy"

    expected_acc = np.sqrt(
        df["acceleration_x_mps2"]**2 + df["acceleration_y_mps2"]**2 + df["acceleration_z_mps2"]**2
    )
    diff_acc = np.abs(df["acceleration_mps2"].values - expected_acc.values)
    assert np.max(diff_acc) < 1e-3, "Acceleration magnitude formula discrepancy"


def test_category_7_power_consistency(sample_pair):
    """Verify power = voltage * current (within rounding tolerances)."""
    df = sample_pair["df1_clean"]
    calc_power = df["battery_voltage_v"] * df["battery_current_a"]
    diff_power = np.abs(df["battery_power_w"].values - calc_power.values)
    # Allows minor rounding or sensor discrepancy (< 1.5 W)
    assert np.mean(diff_power) < 1.5


# ==============================================================================
# Category 8: Data Integrity and Physical Limits
# ==============================================================================
def test_category_8_no_nulls_in_critical_fields(sample_pair):
    """Ensure zero NaN or null values in critical flight fields."""
    critical_cols = [
        "timestamp", "latitude", "longitude", "altitude_m",
        "x_coord_m", "y_coord_m", "z_coord_m",
        "speed_mps", "acceleration_mps2", "battery_voltage_v"
    ]
    for df in [sample_pair["df1_clean"], sample_pair["df2_clean"], sample_pair["df1_sync"]]:
        nulls = df[critical_cols].isnull().sum()
        assert nulls.sum() == 0, f"Critical columns contain null values: {nulls[nulls > 0]}"


def test_category_8_physical_kinematic_bounds(sample_pair):
    """Ensure drone flight parameters stay within real-world physical limits."""
    for df in [sample_pair["df1_clean"], sample_pair["df2_clean"]]:
        assert df["speed_mps"].max() <= 30.0, "UAV speed exceeds physical maximum (30 m/s)"
        assert df["speed_mps"].min() >= 0.0
        assert df["acceleration_mps2"].max() <= 45.0, "UAV acceleration exceeds physical maximum"
        assert df["battery_voltage_v"].min() >= 10.0, "Battery voltage below cut-off"
        assert df["battery_voltage_v"].max() <= 18.0, "Battery voltage above maximum"
