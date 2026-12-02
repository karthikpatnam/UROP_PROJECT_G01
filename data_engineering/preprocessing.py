"""
Preprocessing Module for AMOVFLY Real UAV Telemetry.

Transforms raw heterogeneous flight records into a standardized, clean, 23-column
trajectory dataset ready for FANET mobility, connectivity, and clustering analysis.
"""

from datetime import datetime, timezone
from typing import Dict, Any, Optional
import numpy as np
import pandas as pd

from data_engineering.coordinate_transforms import geodetic_to_enu

# 23-column standardized trajectory schema required by FANET data pipeline
STANDARDIZED_COLUMNS = [
    "timestamp",
    "flight_id",
    "uav_id",
    "time_elapsed_s",
    "latitude",
    "longitude",
    "altitude_m",
    "x_coord_m",
    "y_coord_m",
    "z_coord_m",
    "velocity_x_mps",
    "velocity_y_mps",
    "velocity_z_mps",
    "speed_mps",
    "acceleration_x_mps2",
    "acceleration_y_mps2",
    "acceleration_z_mps2",
    "acceleration_mps2",
    "battery_voltage_v",
    "battery_current_a",
    "battery_remaining_pct",
    "battery_power_w",
    "data_source_flag"
]


def preprocess_flight_dataframe(
    raw_df: pd.DataFrame,
    flight_id: str,
    uav_id: str,
    takeoff_datetime_str: str,
    origin_lat: float,
    origin_lon: float,
    origin_alt: float = 0.0
) -> pd.DataFrame:
    """
    Standardize, validate, clean, and enrich a single UAV flight DataFrame.
    
    Parameters:
    -----------
    raw_df : pd.DataFrame
        Raw AMOVFLY flight CSV data.
    flight_id : str
        Unique flight identifier (e.g. 'UavR_P200VarAS4_5').
    uav_id : str
        Canonical UAV ID (e.g. 'UAV_RED_01').
    takeoff_datetime_str : str
        Takeoff timestamp string (e.g. '2024-11-30 14:50:00').
    origin_lat, origin_lon, origin_alt : float
        Unified geodetic origin for local ENU Cartesian coordinate projection.

    Returns:
    --------
    pd.DataFrame
        Clean DataFrame strictly conforming to the 23-column standardized schema.
    """
    df = raw_df.copy()

    # 1. Clean sorting by elapsed time
    if "time" not in df.columns:
        raise KeyError(f"'time' column missing from flight data: {flight_id}")
    df = df.sort_values(by="time").reset_index(drop=True)

    # Remove duplicated timestamps if any
    df = df.drop_duplicates(subset=["time"]).reset_index(drop=True)

    # 2. Time and absolute timestamp construction
    base_dt = datetime.strptime(takeoff_datetime_str, "%Y-%m-%d %H:%M:%S").replace(tzinfo=timezone.utc)
    base_epoch = base_dt.timestamp()

    time_elapsed = df["time"].astype(float).values
    abs_epochs = base_epoch + time_elapsed
    timestamps_iso = [
        datetime.fromtimestamp(ep, tz=timezone.utc).strftime("%Y-%m-%dT%H:%M:%S.%f")[:-3] + "Z"
        for ep in abs_epochs
    ]

    # 3. Geodetic Coordinates and local ENU projection
    latitudes = df["real_lat"].astype(float).values
    longitudes = df["real_long"].astype(float).values
    altitudes = df["gps_z"].astype(float).values  # Height above ground / takeoff datum in meters

    # Perform rigorous WGS84 ellipsoidal transformation to local ENU
    x_enu, y_enu, z_enu = geodetic_to_enu(
        lat_deg=latitudes,
        lon_deg=longitudes,
        alt_m=altitudes,
        lat0_deg=origin_lat,
        lon0_deg=origin_lon,
        alt0_m=origin_alt
    )

    # 4. Velocities and Speed Calculation
    vx = df["v_x"].astype(float).values
    vy = df["v_y"].astype(float).values
    vz = df["v_z"].astype(float).values
    speed = np.sqrt(vx ** 2 + vy ** 2 + vz ** 2)

    # 5. Linear Accelerations and Magnitude
    ax = df["la_x"].astype(float).values
    ay = df["la_y"].astype(float).values
    az = df["la_z"].astype(float).values
    accel_mag = np.sqrt(ax ** 2 + ay ** 2 + az ** 2)

    # 6. Battery Telemetry and Power
    voltage = df["battery_voltage"].astype(float).values
    current = df["battery_current"].astype(float).values
    
    # Battery remaining percentage (convert 0.0 - 1.0 fraction to 0.0 - 100.0%)
    if "battery_remain" in df.columns:
        remain_raw = df["battery_remain"].astype(float).values
        if remain_raw.max() <= 1.05:
            remain_pct = np.clip(remain_raw * 100.0, 0.0, 100.0)
        else:
            remain_pct = np.clip(remain_raw, 0.0, 100.0)
    else:
        remain_pct = np.full_like(voltage, np.nan)

    # Power in Watts: use dataset power or computed V * I
    if "power" in df.columns and not df["power"].isnull().all():
        power_w = df["power"].astype(float).values
    else:
        power_w = voltage * current

    # 7. Data Source Flagging
    # Raw rows directly measured by UAV sensors
    source_flags = np.full(len(df), "DIRECT_MEASUREMENT", dtype=object)

    # Assemble into standardized output DataFrame
    clean_df = pd.DataFrame({
        "timestamp": timestamps_iso,
        "flight_id": flight_id,
        "uav_id": uav_id,
        "time_elapsed_s": np.round(time_elapsed, 4),
        "latitude": np.round(latitudes, 7),
        "longitude": np.round(longitudes, 7),
        "altitude_m": np.round(altitudes, 3),
        "x_coord_m": np.round(x_enu, 3),
        "y_coord_m": np.round(y_enu, 3),
        "z_coord_m": np.round(z_enu, 3),
        "velocity_x_mps": np.round(vx, 4),
        "velocity_y_mps": np.round(vy, 4),
        "velocity_z_mps": np.round(vz, 4),
        "speed_mps": np.round(speed, 4),
        "acceleration_x_mps2": np.round(ax, 4),
        "acceleration_y_mps2": np.round(ay, 4),
        "acceleration_z_mps2": np.round(az, 4),
        "acceleration_mps2": np.round(accel_mag, 4),
        "battery_voltage_v": np.round(voltage, 2),
        "battery_current_a": np.round(current, 2),
        "battery_remaining_pct": np.round(remain_pct, 1),
        "battery_power_w": np.round(power_w, 2),
        "data_source_flag": source_flags
    })

    return clean_df[STANDARDIZED_COLUMNS]
