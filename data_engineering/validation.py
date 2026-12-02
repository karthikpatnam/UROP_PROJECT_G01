"""
Validation and Quality Assessment Module for AMOVFLY Real UAV Data.

Verifies physical consistency, schema conformity, kinematic thresholds,
and data completeness for FANET research pipelines.
"""

from typing import Dict, Any, List
import numpy as np
import pandas as pd

from data_engineering.preprocessing import STANDARDIZED_COLUMNS

# Physical boundaries for consumer/industrial multirotor UAVs (DJI M300 / Hexacopter / Quadrotor)
PHYSICAL_BOUNDS = {
    "speed_mps_max": 30.0,          # m/s (~108 km/h max dynamic speed)
    "acceleration_mps2_max": 45.0,  # m/s² (~4.5 g max transient acceleration)
    "altitude_m_min": -2.0,         # m (allowing slight barometer ground-effect drift)
    "altitude_m_max": 200.0,        # m (well within low-altitude FANET operational envelope)
    "battery_voltage_min": 10.0,    # V (4S LiPo critical cut-off: 2.5V/cell)
    "battery_voltage_max": 18.0,    # V (4S LiPo max charged: 4.35V/cell = 17.4V)
    "battery_current_min": 0.0,     # A
    "battery_current_max": 60.0,    # A
    "battery_power_min": 0.0,       # W
    "battery_power_max": 800.0      # W
}


def validate_trajectory_dataframe(df: pd.DataFrame) -> Dict[str, Any]:
    """
    Validate a single standardized trajectory DataFrame against all quality rules.

    Returns:
    --------
    Dict[str, Any]
        Dictionary detailing schema compliance, missing values, physical bound checks,
        and overall validation status.
    """
    results: Dict[str, Any] = {
        "flight_id": df["flight_id"].iloc[0] if "flight_id" in df.columns and len(df) > 0 else "UNKNOWN",
        "uav_id": df["uav_id"].iloc[0] if "uav_id" in df.columns and len(df) > 0 else "UNKNOWN",
        "record_count": len(df),
        "passed": True,
        "schema_valid": True,
        "missing_columns": [],
        "null_counts": {},
        "monotonic_time": True,
        "physical_violations": {},
        "summary": {}
    }

    # 1. Schema check
    missing = [c for c in STANDARDIZED_COLUMNS if c not in df.columns]
    if missing:
        results["schema_valid"] = False
        results["missing_columns"] = missing
        results["passed"] = False

    # 2. Null values check
    null_counts = df[STANDARDIZED_COLUMNS].isnull().sum()
    null_dict = null_counts[null_counts > 0].to_dict()
    results["null_counts"] = null_dict
    if any(k in ["timestamp", "x_coord_m", "y_coord_m", "z_coord_m", "speed_mps"] for k in null_dict):
        results["passed"] = False

    # 3. Monotonic time check
    t = df["time_elapsed_s"].values
    dt = np.diff(t)
    if len(dt) > 0 and np.any(dt <= 0):
        results["monotonic_time"] = False
        results["passed"] = False

    # 4. Kinematic & Physical Boundaries Check
    violations = {}

    max_spd = df["speed_mps"].max()
    if max_spd > PHYSICAL_BOUNDS["speed_mps_max"]:
        violations["excessive_speed"] = float(max_spd)

    max_acc = df["acceleration_mps2"].max()
    if max_acc > PHYSICAL_BOUNDS["acceleration_mps2_max"]:
        violations["excessive_acceleration"] = float(max_acc)

    min_alt, max_alt = df["altitude_m"].min(), df["altitude_m"].max()
    if min_alt < PHYSICAL_BOUNDS["altitude_m_min"] or max_alt > PHYSICAL_BOUNDS["altitude_m_max"]:
        violations["altitude_out_of_bounds"] = [float(min_alt), float(max_alt)]

    min_v, max_v = df["battery_voltage_v"].min(), df["battery_voltage_v"].max()
    if min_v < PHYSICAL_BOUNDS["battery_voltage_min"] or max_v > PHYSICAL_BOUNDS["battery_voltage_max"]:
        violations["voltage_out_of_bounds"] = [float(min_v), float(max_v)]

    results["physical_violations"] = violations
    if violations:
        # Informative flagging; severe violations fail the check
        if "excessive_speed" in violations:
            results["passed"] = False

    # 5. Summary statistics
    results["summary"] = {
        "duration_s": float(t[-1] - t[0]) if len(t) > 0 else 0.0,
        "mean_dt_s": float(np.mean(dt)) if len(dt) > 0 else 0.0,
        "max_speed_mps": float(df["speed_mps"].max()) if len(df) > 0 else 0.0,
        "mean_speed_mps": float(df["speed_mps"].mean()) if len(df) > 0 else 0.0,
        "max_altitude_m": float(df["altitude_m"].max()) if len(df) > 0 else 0.0,
        "battery_voltage_range_v": [float(min_v), float(max_v)] if len(df) > 0 else [],
        "mean_power_w": float(df["battery_power_w"].mean()) if len(df) > 0 else 0.0
    }

    return results


def validate_synchronized_pair(
    df1_sync: pd.DataFrame,
    df2_sync: pd.DataFrame,
    pairwise_df: pd.DataFrame
) -> Dict[str, Any]:
    """
    Validate quality of synchronized multi-UAV flight interaction data.
    """
    results: Dict[str, Any] = {
        "pair_validation_passed": True,
        "aligned_records": len(pairwise_df),
        "timestamp_match": True,
        "min_distance_m": float(pairwise_df["inter_uav_distance_m"].min()),
        "max_distance_m": float(pairwise_df["inter_uav_distance_m"].max()),
        "mean_distance_m": float(pairwise_df["inter_uav_distance_m"].mean()),
        "min_rel_speed_mps": float(pairwise_df["rel_speed_mps"].min()),
        "max_rel_speed_mps": float(pairwise_df["rel_speed_mps"].max()),
        "mean_rel_speed_mps": float(pairwise_df["rel_speed_mps"].mean()),
        "zero_or_negative_distance_count": int(np.sum(pairwise_df["inter_uav_distance_m"] <= 0.0))
    }

    # Length consistency
    if len(df1_sync) != len(df2_sync) or len(df1_sync) != len(pairwise_df):
        results["pair_validation_passed"] = False
        results["length_mismatch"] = True

    # Exact timestamp match
    if not np.array_equal(df1_sync["timestamp"].values, df2_sync["timestamp"].values):
        results["pair_validation_passed"] = False
        results["timestamp_match"] = False

    if results["zero_or_negative_distance_count"] > 0:
        # UAVs occupy exact same position, suspicious collision
        results["pair_validation_passed"] = False

    return results
