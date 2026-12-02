# FANET Research Data Repository: Real AMOVFLY UAV Telemetry

This directory contains the real-world UAV trajectory dataset, configuration metadata, and processed flight records supporting the research project:

> **"An Efficient QoS-Aware Hybrid PSO–ML Framework for Adaptive Cluster Head Selection in Flying Ad-Hoc Networks (FANETs)"**

---

## 1. Directory Structure

```
data/
├── metadata/
│   ├── provenance.json           # Cryptographic SHA-256 hashes, source URLs, commit hash, file sizes
│   └── selected_flights.json     # Machine-readable multi-UAV flight configuration and geodetic origin
├── raw/
│   └── amovfly/                  # IMMUTABLE original CSV records directly fetched from repository
│       ├── Flight_info.csv
│       ├── Multi-Uav_infosheet.csv
│       ├── UavR_P200VarAS4_5.csv
│       ├── UavR_P400VarAS4_5.csv
│       ├── UavY_P0Random_3.csv
│       └── UavY_P200Random_1.csv
└── processed/
    └── amovfly/                  # Standardized 23-column trajectory and synchronized interaction CSVs
        ├── UavR_P200VarAS4_5_processed.csv
        ├── UavY_P0Random_3_processed.csv
        ├── UavR_P400VarAS4_5_processed.csv
        ├── UavY_P200Random_1_processed.csv
        ├── pair_01_synchronized_trajectory.csv
        └── pair_02_synchronized_trajectory.csv
```

---

## 2. Dataset Provenance & Integrity

- **Repository:** `https://github.com/YujiaoHu/AMOVFLY-Dataset`
- **Commit Hash:** `67069ed00ddbebd62b71aa9bb1272415e9b15ff8`
- **Retrieval Date:** 2026-11-22
- **Data Integrity:** All raw CSV files are protected against accidental tampering by SHA-256 validation enforced inside `data_engineering.ingestion.load_raw_flight_csv`.

---

## 3. Standardized 23-Column Schema

Each single UAV flight in `data/processed/amovfly/*_processed.csv` conforms to this exact schema:

1. `timestamp`: ISO-8601 UTC timestamp string (`YYYY-MM-DDTHH:MM:SS.fffZ`)
2. `flight_id`: Raw flight run name (e.g., `UavR_P200VarAS4_5`)
3. `uav_id`: Canonical UAV identifier (e.g., `UAV_RED_01`)
4. `time_elapsed_s`: Monotonic flight duration in seconds from takeoff ($0.0 \dots T$)
5. `latitude`: WGS84 GPS Latitude in degrees
6. `longitude`: WGS84 GPS Longitude in degrees
7. `altitude_m`: Altitude above ground level in meters
8. `x_coord_m`: Local Cartesian ENU Easting in meters relative to unified reference origin
9. `y_coord_m`: Local Cartesian ENU Northing in meters relative to unified reference origin
10. `z_coord_m`: Local Cartesian ENU Up coordinate in meters
11. `velocity_x_mps`: Ground velocity East component in m/s
12. `velocity_y_mps`: Ground velocity North component in m/s
13. `velocity_z_mps`: Ground velocity Up component in m/s
14. `speed_mps`: Scalar speed magnitude $\sqrt{v_x^2 + v_y^2 + v_z^2}$
15. `acceleration_x_mps2`: Linear acceleration X axis in m/s²
16. `acceleration_y_mps2`: Linear acceleration Y axis in m/s²
17. `acceleration_z_mps2`: Linear acceleration Z axis in m/s²
18. `acceleration_mps2`: Scalar acceleration magnitude $\sqrt{a_x^2 + a_y^2 + a_z^2}$
19. `battery_voltage_v`: Battery pack terminal voltage in Volts (4S LiPo)
20. `battery_current_a`: Instantaneous current draw in Amperes
21. `battery_remaining_pct`: State of Charge percentage ($0.0 - 100.0\%$)
22. `battery_power_w`: Output electrical power in Watts ($V \times I$)
23. `data_source_flag`: Traceability flag (`DIRECT_MEASUREMENT`, `DERIVED_FROM_MEASUREMENT`, `INTERPOLATED`)

---

## 4. Multi-UAV Synchronized Trajectory Schema

In `data/processed/amovfly/pair_0*_synchronized_trajectory.csv`, simultaneous flights are aligned onto a unified $0.2\text{ s}$ temporal grid ($5.0\text{ Hz}$). Additional columns include:
- `inter_uav_distance_m`: 3D Euclidean distance $D_{12}(t) = \sqrt{\Delta x^2 + \Delta y^2 + \Delta z^2}$
- `rel_velocity_x_mps`, `rel_velocity_y_mps`, `rel_velocity_z_mps`: Relative velocity vector $\vec{v}_1 - \vec{v}_2$
- `rel_speed_mps`: Relative speed magnitude $\|\vec{v}_1 - \vec{v}_2\|$
- Paired individual coordinates and battery percentages for both UAVs at identical timestamps.

---

## 5. Reproduction Instructions

### Run the Data Processing Pipeline
```powershell
python -m data_engineering.pipeline
```

### Run the Automated Test Suite (15 Test Cases)
```powershell
python -m pytest tests/test_data_engineering.py -v
```

### Re-generate Publication-Quality Visualizations
```powershell
python -m data_engineering.generate_plots
```
Visualizations are saved directly to `research/plots/`.
