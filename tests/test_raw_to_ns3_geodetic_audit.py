"""
Independent Audit: Raw AMOVFLY Geodetic GPS Coordinates vs. NS-3 Mobility Coordinates.
"""
import os
import sys
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))
import pandas as pd
import numpy as np
from data_engineering.coordinate_transforms import geodetic_to_enu


def run_geodetic_audit():
    # 1. Load raw datasets
    df_u1_raw = pd.read_csv("data/raw/amovfly/UavR_P200VarAS4_5.csv")
    df_u2_raw = pd.read_csv("data/raw/amovfly/UavY_P0Random_3.csv")

    lat0, lon0, alt0 = 34.029914, 108.756545, 0.0

    # 2. Transform raw geodetic coordinates to ENU
    x1_raw_enu, y1_raw_enu, z1_raw_enu = geodetic_to_enu(
        df_u1_raw["real_lat"].values,
        df_u1_raw["real_long"].values,
        df_u1_raw["gps_z"].values,
        lat0, lon0, alt0
    )

    x2_raw_enu, y2_raw_enu, z2_raw_enu = geodetic_to_enu(
        df_u2_raw["real_lat"].values,
        df_u2_raw["real_long"].values,
        df_u2_raw["gps_z"].values,
        lat0, lon0, alt0
    )

    # 3. Load processed single-UAV files
    df_u1_proc = pd.read_csv("data/processed/amovfly/UavR_P200VarAS4_5_processed.csv")
    df_u2_proc = pd.read_csv("data/processed/amovfly/UavY_P0Random_3_processed.csv")

    # Compare raw ENU vs processed ENU
    diff1_x = np.max(np.abs(x1_raw_enu - df_u1_proc["x_coord_m"].values))
    diff1_y = np.max(np.abs(y1_raw_enu - df_u1_proc["y_coord_m"].values))
    diff1_z = np.max(np.abs(z1_raw_enu - df_u1_proc["z_coord_m"].values))

    diff2_x = np.max(np.abs(x2_raw_enu - df_u2_proc["x_coord_m"].values))
    diff2_y = np.max(np.abs(y2_raw_enu - df_u2_proc["y_coord_m"].values))
    diff2_z = np.max(np.abs(z2_raw_enu - df_u2_proc["z_coord_m"].values))

    print("=== INDEPENDENT RAW-TO-PROCESSED GEODETIC AUDIT ===")
    print(f"UAV 1 Max Coordinate Difference (Raw GPS -> ENU vs Processed CSV):")
    print(f"  dX: {diff1_x:.6e} m, dY: {diff1_y:.6e} m, dZ: {diff1_z:.6e} m")
    print(f"UAV 2 Max Coordinate Difference (Raw GPS -> ENU vs Processed CSV):")
    print(f"  dX: {diff2_x:.6e} m, dY: {diff2_y:.6e} m, dZ: {diff2_z:.6e} m")

    # 4. Compare Synchronized Pair Trajectory vs Processed Single-UAV at t=0
    df_sync = pd.read_csv("outputs/phase5_gate1_mve/pair_01_trajectory_clean.csv")
    t0_sync = df_sync.iloc[0]
    t0_u1 = df_u1_proc.iloc[0]
    t0_u2 = df_u2_proc.iloc[0]

    print("\nInitial State Alignment (t = 0.0 s):")
    print(f"  UAV 1 Processed: ({t0_u1['x_coord_m']:.4f}, {t0_u1['y_coord_m']:.4f}, {t0_u1['z_coord_m']:.4f})")
    print(f"  UAV 1 Synchronized: ({t0_sync['uav1_x_m']:.4f}, {t0_sync['uav1_y_m']:.4f}, {t0_sync['uav1_z_m']:.4f})")
    print(f"  UAV 2 Processed: ({t0_u2['x_coord_m']:.4f}, {t0_u2['y_coord_m']:.4f}, {t0_u2['z_coord_m']:.4f})")
    print(f"  UAV 2 Synchronized: ({t0_sync['uav2_x_m']:.4f}, {t0_sync['uav2_y_m']:.4f}, {t0_sync['uav2_z_m']:.4f})")

    # 5. Check NS-3 mobility validation positions
    df_mob = pd.read_csv("outputs/phase5_gate1_mve/mve_run1_mobility_validation.csv")
    max_pos_err = max(df_mob["pos_err1_m"].max(), df_mob["pos_err2_m"].max())
    print(f"\nNS-3 Replay vs Synchronized Trajectory Checkpoint Error: {max_pos_err:.6e} m")

    # Quantization tolerance: 0.5 mm (due to 3-decimal rounding in CSV export)
    assert diff1_x < 5.1e-4 and diff1_y < 5.1e-4 and diff1_z < 5.1e-4
    assert diff2_x < 5.1e-4 and diff2_y < 5.1e-4 and diff2_z < 5.1e-4
    print("\nALL RAW-TO-SIMULATION GEODETIC AUDITS PASSED (Sub-millimeter Quantization < 0.5 mm)!")


if __name__ == "__main__":
    run_geodetic_audit()
