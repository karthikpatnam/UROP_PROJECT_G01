"""
Real-Mobility Feature Export Pipeline and Provenance Tracker.

Generates verified node-level and pairwise feature matrices from real AMOVFLY UAV
flight telemetry and geometric network analysis. Exports clean CSV datasets and
a machine-readable feature provenance dictionary.

NOTE: Does NOT generate QoS labels or train ML models (Strictly Phase 3 Scope).
"""

import os
import json
from typing import Dict, List, Any, Optional
import numpy as np
import pandas as pd

from data_engineering.mobility_adapter import RealMobilityAdapter
from data_engineering.geometric_analysis import (
    compute_3d_distance,
    compute_relative_kinematics,
    compute_mobility_similarity,
    compute_geometric_let
)
from data_engineering.topology import GeometricTopologyTracker

# Feature metadata documentation definitions
FEATURE_PROVENANCE_SPEC: Dict[str, Dict[str, str]] = {
    "timestamp": {
        "definition": "Synchronized ISO-8601 UTC timestamp",
        "unit": "ISO-8601 string",
        "source": "AMOVFLY takeoff datetime + elapsed flight seconds",
        "category": "DIRECT_MEASUREMENT",
        "missing_behavior": "Strictly monotonic, no gaps"
    },
    "node_id": {
        "definition": "Canonical integer UAV node identifier (0 for UAV 1, 1 for UAV 2)",
        "unit": "integer ID",
        "source": "Platform mapping configuration",
        "category": "DIRECT_MEASUREMENT",
        "missing_behavior": "Always present"
    },
    "x_coord_m": {
        "definition": "Local Cartesian Easting coordinate relative to unified ground origin",
        "unit": "meters (m)",
        "source": "WGS84 GPS latitude/longitude transformed to local ENU",
        "category": "DERIVED_FROM_MEASUREMENT",
        "missing_behavior": "Complete, zero missing"
    },
    "y_coord_m": {
        "definition": "Local Cartesian Northing coordinate relative to unified ground origin",
        "unit": "meters (m)",
        "source": "WGS84 GPS latitude/longitude transformed to local ENU",
        "category": "DERIVED_FROM_MEASUREMENT",
        "missing_behavior": "Complete, zero missing"
    },
    "z_coord_m": {
        "definition": "Local Cartesian Up coordinate (height above takeoff datum)",
        "unit": "meters (m)",
        "source": "Fused barometric altimeter + GPS EKF altitude",
        "category": "DERIVED_FROM_MEASUREMENT",
        "missing_behavior": "Complete, zero missing"
    },
    "velocity_x_mps": {
        "definition": "Ground velocity East component",
        "unit": "m/s",
        "source": "Autopilot EKF state estimate",
        "category": "DIRECT_MEASUREMENT",
        "missing_behavior": "Complete"
    },
    "velocity_y_mps": {
        "definition": "Ground velocity North component",
        "unit": "m/s",
        "source": "Autopilot EKF state estimate",
        "category": "DIRECT_MEASUREMENT",
        "missing_behavior": "Complete"
    },
    "velocity_z_mps": {
        "definition": "Ground velocity Up (climb/descent) component",
        "unit": "m/s",
        "source": "Autopilot EKF state estimate",
        "category": "DIRECT_MEASUREMENT",
        "missing_behavior": "Complete"
    },
    "speed_mps": {
        "definition": "Scalar 3D speed magnitude sqrt(vx^2 + vy^2 + vz^2)",
        "unit": "m/s",
        "source": "Derived kinematic norm",
        "category": "DERIVED_FROM_MEASUREMENT",
        "missing_behavior": "Always non-negative"
    },
    "acceleration_mps2": {
        "definition": "Scalar 3D linear acceleration magnitude sqrt(ax^2 + ay^2 + az^2)",
        "unit": "m/s²",
        "source": "3-axis IMU linear accelerometer measurements",
        "category": "DIRECT_MEASUREMENT",
        "missing_behavior": "Complete"
    },
    "neighbor_count": {
        "definition": "Number of active geometric neighbors within communication radius R",
        "unit": "count",
        "source": "Geometric topology graph (d_ij <= R)",
        "category": "GEOMETRIC_MODEL",
        "missing_behavior": "Integer in [0, N-1]"
    },
    "neighbor_distance_m": {
        "definition": "3D Euclidean distance to the primary neighbor node",
        "unit": "meters (m)",
        "source": "Pairwise local ENU distance",
        "category": "DERIVED_FROM_MEASUREMENT",
        "missing_behavior": "Strictly positive"
    },
    "relative_speed_mps": {
        "definition": "Magnitude of relative velocity vector ||v_i - v_j||",
        "unit": "m/s",
        "source": "Pairwise kinematic velocity vector difference",
        "category": "DERIVED_FROM_MEASUREMENT",
        "missing_behavior": "Always non-negative"
    },
    "radial_velocity_mps": {
        "definition": "Radial rate of separation d(dist)/dt = (r . v_rel) / dist",
        "unit": "m/s",
        "source": "Pairwise projection of relative velocity onto line-of-sight vector",
        "category": "DERIVED_FROM_MEASUREMENT",
        "missing_behavior": "Signed float (+ for diverging, - for converging)"
    },
    "geometric_let_s": {
        "definition": "Predicted Link Expiration Time solving ||r + v*t||^2 = R^2 for connected links",
        "unit": "seconds (s)",
        "source": "Quadratic geometric link departure equation",
        "category": "GEOMETRIC_MODEL",
        "missing_behavior": "None / NaN if currently disconnected"
    },
    "mobility_similarity": {
        "definition": "Exploratory group mobility similarity heuristic combining spatial proximity, speed difference, and cosine velocity alignment (inherited from legacy cluster_formation.py; not physically validated)",
        "unit": "dimensionless score [0.0, 1.0]",
        "source": "Weighted multi-factor heuristic formula S_ij (0.4 S_spatial + 0.3 S_speed + 0.3 S_dir)",
        "category": "EXPLORATORY_HEURISTIC",
        "missing_behavior": "Clamped to [0.0, 1.0]; exploratory use only"
    },
    "battery_voltage_v": {
        "definition": "Terminal battery pack voltage",
        "unit": "Volts (V)",
        "source": "Onboard 4S LiPo battery monitor",
        "category": "DIRECT_MEASUREMENT",
        "missing_behavior": "Measured in [11.4V, 16.8V]"
    },
    "battery_current_a": {
        "definition": "Instantaneous electrical current drawn from battery",
        "unit": "Amperes (A)",
        "source": "Hall-effect power distribution board current sensor",
        "category": "DIRECT_MEASUREMENT",
        "missing_behavior": "Measured in [0A, 35A]"
    },
    "battery_power_w": {
        "definition": "Instantaneous electrical power dissipation (V * I)",
        "unit": "Watts (W)",
        "source": "Real-time product of measured voltage and current",
        "category": "DIRECT_MEASUREMENT",
        "missing_behavior": "Non-negative"
    },
    "battery_remaining_pct": {
        "definition": "Normalized remaining battery state of charge (SoC)",
        "unit": "percentage (%)",
        "source": "Autopilot Coulomb-counting EKF",
        "category": "DIRECT_MEASUREMENT",
        "missing_behavior": "Monotonically discharging in [0%, 100%]"
    }
}


def export_real_mobility_features(
    pair_id: str = "PAIR_01",
    comm_range_r: float = 50.0,
    output_dir: str = "data/processed/amovfly",
    metadata_dir: str = "data/metadata"
) -> Tuple[pd.DataFrame, str, str]:
    """
    Extract and export node-level real-mobility features across all synchronized steps
    for a given flight pair and communication radius.
    
    Returns:
    --------
    Tuple[pd.DataFrame, str, str]
        (features_df, output_csv_path, provenance_json_path)
    """
    adapter = RealMobilityAdapter(pair_id=pair_id)
    tracker = GeometricTopologyTracker(comm_range_r=comm_range_r)

    rows: List[Dict[str, Any]] = []

    for idx in range(adapter.total_steps):
        snap = adapter.get_snapshot_at_index(idx)
        t_s = snap["time_elapsed_s"]
        iso_ts = snap["timestamp"]

        p0 = snap["positions"][0]
        p1 = snap["positions"][1]
        v0 = snap["velocities"][0]
        v1 = snap["velocities"][1]
        a0 = snap["accelerations"][0]
        a1 = snap["accelerations"][1]

        # Topology update
        topo = tracker.evaluate_snapshot(snap["positions"], iso_ts, t_s)

        # Geometric kinematics & LET
        rel_kin = compute_relative_kinematics(p0, v0, p1, v1)
        sim_score = compute_mobility_similarity(p0, v0, p1, v1)
        let_res = compute_geometric_let(p0, v0, p1, v1, comm_range_r)

        let_val = let_res["let_seconds"] if let_res["is_currently_connected"] else np.nan

        # UAV Node 0
        node0 = snap["nodes"][0]
        row0 = {
            "timestamp": iso_ts,
            "node_id": 0,
            "flight_id": adapter.pair_config["uav1"]["flight_id"],
            "uav_id": adapter.pair_config["uav1"]["uav_id"],
            "time_elapsed_s": t_s,
            "x_coord_m": round(float(p0[0]), 3),
            "y_coord_m": round(float(p0[1]), 3),
            "z_coord_m": round(float(p0[2]), 3),
            "velocity_x_mps": round(float(v0[0]), 4),
            "velocity_y_mps": round(float(v0[1]), 4),
            "velocity_z_mps": round(float(v0[2]), 4),
            "speed_mps": round(node0.speed, 4),
            "acceleration_mps2": round(float(np.linalg.norm(a0)), 4),
            "neighbor_count": topo["degrees"][0],
            "neighbor_distance_m": round(rel_kin["distance_m"], 3),
            "relative_speed_mps": round(rel_kin["rel_speed_mps"], 4),
            "radial_velocity_mps": round(rel_kin["radial_velocity_mps"], 4),
            "geometric_let_s": round(let_val, 2) if not np.isnan(let_val) else np.nan,
            "mobility_similarity": round(sim_score, 4),
            "battery_voltage_v": round(float(adapter.uav1_df.iloc[min(idx, len(adapter.uav1_df)-1)]["battery_voltage_v"]), 2),
            "battery_current_a": round(float(adapter.uav1_df.iloc[min(idx, len(adapter.uav1_df)-1)]["battery_current_a"]), 2),
            "battery_power_w": round(float(adapter.uav1_df.iloc[min(idx, len(adapter.uav1_df)-1)]["battery_power_w"]), 2),
            "battery_remaining_pct": round(float(adapter.uav1_df.iloc[min(idx, len(adapter.uav1_df)-1)]["battery_remaining_pct"]), 1),
            "data_source_flag": snap["data_source_flag"]
        }
        rows.append(row0)

        # UAV Node 1
        node1 = snap["nodes"][1]
        row1 = {
            "timestamp": iso_ts,
            "node_id": 1,
            "flight_id": adapter.pair_config["uav2"]["flight_id"],
            "uav_id": adapter.pair_config["uav2"]["uav_id"],
            "time_elapsed_s": t_s,
            "x_coord_m": round(float(p1[0]), 3),
            "y_coord_m": round(float(p1[1]), 3),
            "z_coord_m": round(float(p1[2]), 3),
            "velocity_x_mps": round(float(v1[0]), 4),
            "velocity_y_mps": round(float(v1[1]), 4),
            "velocity_z_mps": round(float(v1[2]), 4),
            "speed_mps": round(node1.speed, 4),
            "acceleration_mps2": round(float(np.linalg.norm(a1)), 4),
            "neighbor_count": topo["degrees"][1],
            "neighbor_distance_m": round(rel_kin["distance_m"], 3),
            "relative_speed_mps": round(rel_kin["rel_speed_mps"], 4),
            "radial_velocity_mps": round(-rel_kin["radial_velocity_mps"], 4),  # symmetric magnitude
            "geometric_let_s": round(let_val, 2) if not np.isnan(let_val) else np.nan,
            "mobility_similarity": round(sim_score, 4),
            "battery_voltage_v": round(float(adapter.uav2_df.iloc[min(idx, len(adapter.uav2_df)-1)]["battery_voltage_v"]), 2),
            "battery_current_a": round(float(adapter.uav2_df.iloc[min(idx, len(adapter.uav2_df)-1)]["battery_current_a"]), 2),
            "battery_power_w": round(float(adapter.uav2_df.iloc[min(idx, len(adapter.uav2_df)-1)]["battery_power_w"]), 2),
            "battery_remaining_pct": round(float(adapter.uav2_df.iloc[min(idx, len(adapter.uav2_df)-1)]["battery_remaining_pct"]), 1),
            "data_source_flag": snap["data_source_flag"]
        }
        rows.append(row1)

    df_features = pd.DataFrame(rows)

    # Export to CSV
    os.makedirs(output_dir, exist_ok=True)
    os.makedirs(metadata_dir, exist_ok=True)

    csv_path = os.path.join(output_dir, f"{pair_id.lower()}_mobility_features_r{int(comm_range_r)}m.csv")
    df_features.to_csv(csv_path, index=False)

    # Export machine-readable provenance JSON
    prov_path = os.path.join(metadata_dir, "feature_provenance.json")
    with open(prov_path, "w", encoding="utf-8") as f:
        json.dump(FEATURE_PROVENANCE_SPEC, f, indent=2)

    return df_features, csv_path, prov_path
