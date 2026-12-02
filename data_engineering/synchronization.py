"""
Multi-UAV Temporal Synchronization Module for FANET Mobility.

Aligns concurrent flight records onto a common, synchronized time grid,
performs interpolation where required, and computes inter-UAV distance
and relative kinematic metrics essential for FANET Link Expiration Time (LET)
and cluster formation.
"""

from datetime import datetime, timezone
from typing import Tuple, Dict, Any
import numpy as np
import pandas as pd
from scipy.interpolate import interp1d

from data_engineering.preprocessing import STANDARDIZED_COLUMNS


def synchronize_flight_pair(
    df1: pd.DataFrame,
    df2: pd.DataFrame,
    resample_interval_s: float = 0.2,
    interpolation_kind: str = "linear"
) -> Tuple[pd.DataFrame, pd.DataFrame, pd.DataFrame]:
    """
    Synchronize two concurrent UAV trajectories onto an identical temporal grid.

    Parameters:
    -----------
    df1, df2 : pd.DataFrame
        Preprocessed trajectories conforming to STANDARDIZED_COLUMNS.
    resample_interval_s : float
        Uniform sampling step in seconds (default: 0.2s matching AMOVFLY ~5 Hz).
    interpolation_kind : str
        Interpolation method ('linear' or 'cubic').

    Returns:
    --------
    Tuple[pd.DataFrame, pd.DataFrame, pd.DataFrame]
        1. Synchronized df1 on common grid
        2. Synchronized df2 on common grid
        3. Merged pairwise interaction DataFrame with inter-UAV distance and relative speed.
    """
    # 1. Convert ISO timestamps to epoch seconds for rigorous temporal alignment
    epochs1 = np.array([
        datetime.fromisoformat(ts.replace("Z", "+00:00")).timestamp()
        for ts in df1["timestamp"]
    ])
    epochs2 = np.array([
        datetime.fromisoformat(ts.replace("Z", "+00:00")).timestamp()
        for ts in df2["timestamp"]
    ])

    # Determine overlapping temporal interval
    start_epoch = max(epochs1[0], epochs2[0])
    end_epoch = min(epochs1[-1], epochs2[-1])

    if start_epoch >= end_epoch:
        raise ValueError(
            f"No temporal overlap between flight {df1['flight_id'].iloc[0]} and {df2['flight_id'].iloc[0]}!\n"
            f"Flight 1 interval: [{epochs1[0]}, {epochs1[-1]}]\n"
            f"Flight 2 interval: [{epochs2[0]}, {epochs2[-1]}]"
        )

    # Common synchronized epoch grid
    sync_epochs = np.arange(start_epoch, end_epoch, resample_interval_s)
    sync_time_elapsed = sync_epochs - start_epoch

    sync_iso = [
        datetime.fromtimestamp(ep, tz=timezone.utc).strftime("%Y-%m-%dT%H:%M:%S.%f")[:-3] + "Z"
        for ep in sync_epochs
    ]

    # Numeric columns to resample
    numeric_cols = [
        "latitude", "longitude", "altitude_m",
        "x_coord_m", "y_coord_m", "z_coord_m",
        "velocity_x_mps", "velocity_y_mps", "velocity_z_mps", "speed_mps",
        "acceleration_x_mps2", "acceleration_y_mps2", "acceleration_z_mps2", "acceleration_mps2",
        "battery_voltage_v", "battery_current_a", "battery_remaining_pct", "battery_power_w"
    ]

    def resample_trajectory(df: pd.DataFrame, src_epochs: np.ndarray) -> pd.DataFrame:
        resampled_data: Dict[str, Any] = {
            "timestamp": sync_iso,
            "flight_id": df["flight_id"].iloc[0],
            "uav_id": df["uav_id"].iloc[0],
            "time_elapsed_s": np.round(sync_time_elapsed, 4)
        }

        # Check exact matches vs interpolated
        is_exact = np.isin(np.round(sync_epochs, 4), np.round(src_epochs, 4))
        flags = np.where(is_exact, "DIRECT_MEASUREMENT", "INTERPOLATED")
        resampled_data["data_source_flag"] = flags

        for col in numeric_cols:
            interpolator = interp1d(
                src_epochs,
                df[col].values,
                kind=interpolation_kind,
                bounds_error=False,
                fill_value="extrapolate"
            )
            interp_vals = interpolator(sync_epochs)
            resampled_data[col] = np.round(interp_vals, 4)

        # Recompute scalar magnitudes to guarantee physical consistency
        vx = resampled_data["velocity_x_mps"]
        vy = resampled_data["velocity_y_mps"]
        vz = resampled_data["velocity_z_mps"]
        resampled_data["speed_mps"] = np.round(np.sqrt(vx**2 + vy**2 + vz**2), 4)

        ax = resampled_data["acceleration_x_mps2"]
        ay = resampled_data["acceleration_y_mps2"]
        az = resampled_data["acceleration_z_mps2"]
        resampled_data["acceleration_mps2"] = np.round(np.sqrt(ax**2 + ay**2 + az**2), 4)

        out_df = pd.DataFrame(resampled_data)
        return out_df[STANDARDIZED_COLUMNS]

    df1_sync = resample_trajectory(df1, epochs1)
    df2_sync = resample_trajectory(df2, epochs2)

    # 3. Compute inter-UAV Pairwise Interaction Metrics
    dx = df1_sync["x_coord_m"].values - df2_sync["x_coord_m"].values
    dy = df1_sync["y_coord_m"].values - df2_sync["y_coord_m"].values
    dz = df1_sync["z_coord_m"].values - df2_sync["z_coord_m"].values
    distance_3d = np.sqrt(dx**2 + dy**2 + dz**2)

    rel_vx = df1_sync["velocity_x_mps"].values - df2_sync["velocity_x_mps"].values
    rel_vy = df1_sync["velocity_y_mps"].values - df2_sync["velocity_y_mps"].values
    rel_vz = df1_sync["velocity_z_mps"].values - df2_sync["velocity_z_mps"].values
    rel_speed = np.sqrt(rel_vx**2 + rel_vy**2 + rel_vz**2)

    pairwise_df = pd.DataFrame({
        "timestamp": sync_iso,
        "time_elapsed_s": np.round(sync_time_elapsed, 4),
        "uav1_id": df1_sync["uav_id"].iloc[0],
        "uav1_flight_id": df1_sync["flight_id"].iloc[0],
        "uav1_x_m": df1_sync["x_coord_m"].values,
        "uav1_y_m": df1_sync["y_coord_m"].values,
        "uav1_z_m": df1_sync["z_coord_m"].values,
        "uav1_speed_mps": df1_sync["speed_mps"].values,
        "uav2_id": df2_sync["uav_id"].iloc[0],
        "uav2_flight_id": df2_sync["flight_id"].iloc[0],
        "uav2_x_m": df2_sync["x_coord_m"].values,
        "uav2_y_m": df2_sync["y_coord_m"].values,
        "uav2_z_m": df2_sync["z_coord_m"].values,
        "uav2_speed_mps": df2_sync["speed_mps"].values,
        "inter_uav_distance_m": np.round(distance_3d, 3),
        "rel_velocity_x_mps": np.round(rel_vx, 4),
        "rel_velocity_y_mps": np.round(rel_vy, 4),
        "rel_velocity_z_mps": np.round(rel_vz, 4),
        "rel_speed_mps": np.round(rel_speed, 4),
        "uav1_battery_pct": df1_sync["battery_remaining_pct"].values,
        "uav2_battery_pct": df2_sync["battery_remaining_pct"].values,
        "uav1_power_w": df1_sync["battery_power_w"].values,
        "uav2_power_w": df2_sync["battery_power_w"].values
    })

    return df1_sync, df2_sync, pairwise_df
