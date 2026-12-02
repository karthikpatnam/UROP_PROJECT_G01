"""
Data Engineering Pipeline Orchestrator for AMOVFLY Real UAV Flight Data.

Executes the end-to-end data processing workflow:
1. Load & verify cryptographic integrity of raw flight files
2. Geodetic to Cartesian ENU transformation
3. Standardization to 23-column schema
4. Multi-UAV temporal synchronization & relative kinematics calculation
5. Quality validation and metric reporting
6. Export of clean processed CSV and Parquet files
"""

import os
import sys
import json
from typing import Dict, Any, List
import pandas as pd

from data_engineering.ingestion import (
    load_selected_flights_config,
    load_provenance,
    load_raw_flight_csv,
)
from data_engineering.preprocessing import preprocess_flight_dataframe
from data_engineering.synchronization import synchronize_flight_pair
from data_engineering.validation import (
    validate_trajectory_dataframe,
    validate_synchronized_pair,
)


def run_data_engineering_pipeline(
    config_path: str = "data/metadata/selected_flights.json",
    provenance_path: str = "data/metadata/provenance.json",
    output_dir: str = "data/processed/amovfly",
    resample_interval_s: float = 0.2
) -> Dict[str, Any]:
    """
    Run full data engineering pipeline across selected flight pairs.
    """
    print("=" * 70)
    print("FANET DATA ENGINEERING PIPELINE: AMOVFLY REAL UAV DATASET")
    print("=" * 70)

    config = load_selected_flights_config(config_path)
    provenance = load_provenance(provenance_path)

    origin = config["unified_reference_origin"]
    lat0 = origin["latitude_deg"]
    lon0 = origin["longitude_deg"]
    alt0 = origin["altitude_m"]
    print(f"Unified ENU Tangent Origin: Lat {lat0:.6f}, Lon {lon0:.6f}, Alt {alt0:.1f} m")

    os.makedirs(output_dir, exist_ok=True)
    summary_report: Dict[str, Any] = {
        "processed_flights": [],
        "synchronized_pairs": [],
        "overall_status": "SUCCESS"
    }

    for pair_cfg in config["selected_flight_pairs"]:
        pair_id = pair_cfg["pair_id"]
        print(f"\n>>> Processing Flight Pair: {pair_id} <<<")
        print(f"Selection Rationale: {pair_cfg['selection_rationale']}")

        u1 = pair_cfg["uav1"]
        u2 = pair_cfg["uav2"]

        # 1. Ingest raw CSVs with integrity checks
        print(f"  Ingesting {u1['flight_id']} ({u1['uav_id']}) from {u1['source_file']}...")
        df1_raw = load_raw_flight_csv(u1["source_file"], verify_checksum=True)

        print(f"  Ingesting {u2['flight_id']} ({u2['uav_id']}) from {u2['source_file']}...")
        df2_raw = load_raw_flight_csv(u2["source_file"], verify_checksum=True)

        # 2. Preprocess & transform to 23-column standardized schema
        df1_clean = preprocess_flight_dataframe(
            raw_df=df1_raw,
            flight_id=u1["flight_id"],
            uav_id=u1["uav_id"],
            takeoff_datetime_str=u1["takeoff_datetime_str"],
            origin_lat=lat0,
            origin_lon=lon0,
            origin_alt=alt0
        )
        val1 = validate_trajectory_dataframe(df1_clean)
        print(f"    [Validation {u1['uav_id']}]: Passed={val1['passed']}, Records={val1['record_count']}, "
              f"Mean Speed={val1['summary']['mean_speed_mps']:.2f} m/s, Max Alt={val1['summary']['max_altitude_m']:.2f} m")

        df2_clean = preprocess_flight_dataframe(
            raw_df=df2_raw,
            flight_id=u2["flight_id"],
            uav_id=u2["uav_id"],
            takeoff_datetime_str=u2["takeoff_datetime_str"],
            origin_lat=lat0,
            origin_lon=lon0,
            origin_alt=alt0
        )
        val2 = validate_trajectory_dataframe(df2_clean)
        print(f"    [Validation {u2['uav_id']}]: Passed={val2['passed']}, Records={val2['record_count']}, "
              f"Mean Speed={val2['summary']['mean_speed_mps']:.2f} m/s, Max Alt={val2['summary']['max_altitude_m']:.2f} m")

        # Export individual standardized files
        out1_csv = os.path.join(output_dir, f"{u1['flight_id']}_processed.csv")
        out2_csv = os.path.join(output_dir, f"{u2['flight_id']}_processed.csv")
        df1_clean.to_csv(out1_csv, index=False)
        df2_clean.to_csv(out2_csv, index=False)
        print(f"    Exported individual trajectories to {out1_csv} and {out2_csv}")

        # 3. Synchronize pair on common temporal grid
        print(f"  Synchronizing pair on {resample_interval_s}s temporal grid...")
        df1_sync, df2_sync, pairwise_df = synchronize_flight_pair(
            df1=df1_clean,
            df2=df2_clean,
            resample_interval_s=resample_interval_s
        )
        val_pair = validate_synchronized_pair(df1_sync, df2_sync, pairwise_df)
        print(f"    [Pair Validation]: Passed={val_pair['pair_validation_passed']}, Aligned Records={val_pair['aligned_records']}, "
              f"Distance Range=[{val_pair['min_distance_m']:.1f}m, {val_pair['max_distance_m']:.1f}m], "
              f"Mean Rel Speed={val_pair['mean_rel_speed_mps']:.2f} m/s")

        out_pair_csv = os.path.join(output_dir, f"{pair_id.lower()}_synchronized_trajectory.csv")
        pairwise_df.to_csv(out_pair_csv, index=False)
        print(f"    Exported synchronized pair trajectory to {out_pair_csv}")

        # Record summary
        summary_report["processed_flights"].extend([
            {"flight_id": u1["flight_id"], "uav_id": u1["uav_id"], "validation": val1, "output_path": out1_csv.replace('\\', '/')},
            {"flight_id": u2["flight_id"], "uav_id": u2["uav_id"], "validation": val2, "output_path": out2_csv.replace('\\', '/')}
        ])
        summary_report["synchronized_pairs"].append({
            "pair_id": pair_id,
            "uav1": u1["uav_id"],
            "uav2": u2["uav_id"],
            "validation": val_pair,
            "output_path": out_pair_csv.replace('\\', '/')
        })

        if not (val1["passed"] and val2["passed"] and val_pair["pair_validation_passed"]):
            summary_report["overall_status"] = "WARNINGS_DETECTED"

    print("\n" + "=" * 70)
    print(f"PIPELINE COMPLETED WITH STATUS: {summary_report['overall_status']}")
    print("=" * 70)
    return summary_report


if __name__ == "__main__":
    run_data_engineering_pipeline()
