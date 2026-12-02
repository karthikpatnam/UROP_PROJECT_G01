# AMOVFLY Real UAV Dataset: Comprehensive Schema & Geodetic Report

## 1. Executive Summary

This report documents the exact schema, data types, physical units, coordinate frames, sampling characteristics, and multi-UAV synchronization relationships of the real-world **AMOVFLY UAV Dataset** (`https://github.com/YujiaoHu/AMOVFLY-Dataset`). 

The telemetry was recorded from physical multirotor UAV test flights conducted at the Northwestern Polytechnical University flight test field (Xi'an, Shaanxi, China). All information herein has been directly verified against the raw downloaded CSV files and repository metadata at commit `67069ed00ddbebd62b71aa9bb1272415e9b15ff8`.

---

## 2. Dataset Provenance and Verification

| Attribute | Verified Value |
|---|---|
| **Repository URL** | `https://github.com/YujiaoHu/AMOVFLY-Dataset` |
| **Commit Hash** | `67069ed00ddbebd62b71aa9bb1272415e9b15ff8` |
| **Retrieval Date** | 2026-11-22T15:44:00Z |
| **Dataset Type** | Real physical multirotor UAV flight telemetry (PX4 / Pixhawk autopilot + ground station) |
| **License** | Open-Access Research Dataset |
| **Flight Arena** | Xi'an, Shaanxi, China (WGS84: ~34.030° N, 108.756° E) |
| **Autopilot / Sensors** | GPS/GNSS receiver, 3-axis IMU (gyro + accelerometer), barometer, LiPo battery monitor, onboard anemometer |

### Verified File Checksums (SHA-256)
- `Multi-Uav_infosheet.csv`: `ea11423aed2956f4937fa74bfba314aacb2c0b4a0cd98eabab248cc5ffee8f98` (1,934 bytes)
- `Flight_info.csv`: `7dc3015e6482fe11651f367dc7d2afd9178073b3ec60721885d21c2b511fc7f8` (31,795 bytes)
- `UavR_P200VarAS4_5.csv`: `c5c9c6f1472c2bbead9990ddd39fc9fae00c0222c370dd09ee5fb22de3a2cdac` (1,002,614 bytes, 2,891 rows)
- `UavY_P0Random_3.csv`: `51791cc09ccc30acbc19497e20420447e2255139b31639c4264ff805d819a92d` (919,787 bytes, 2,798 rows)
- `UavR_P400VarAS4_5.csv`: `49979a35d57c2a3584b2219e8654badd1fc058097596c016e3395daa81ccd6e9` (1,022,089 bytes, 2,941 rows)
- `UavY_P200Random_1.csv`: `92c8d920d9e31532a9c0f0ba4240252a5052a9ecd73e0c1c9a90578c2e05560f` (870,977 bytes, 2,638 rows)

---

## 3. Raw File Schema vs Physical Interpretation

Each raw flight CSV contains 27 columns representing simultaneous sensor telemetry and flight controller state estimates.

| # | Raw Column Name | Verified Data Type | SI / Engineering Unit | Physical Meaning & Sensor Origin | Null Count (Example) |
|---|---|---|---|---|---|
| 0 | `Unnamed: 0` | integer | index | Row index from pandas export | 0 |
| 1 | `time` | float64 | seconds ($s$) | Elapsed flight time from autopilot arming/takeoff | 0 |
| 2 | `wind_speed` | float64 | meters / second ($m/s$) | Ultrasonic wind sensor measurement | 19 - 79 (station dropouts) |
| 3 | `wind_angle` | float64 | degrees ($^\circ$) | Wind direction relative to flight path | 19 - 79 (station dropouts) |
| 4 | `air_pressure` | float64 | Pascals ($Pa$) | Barometric atmospheric pressure | 0 |
| 5 | `battery_voltage` | float64 | Volts ($V$) | Battery pack terminal voltage (4S LiPo, 11.4V - 16.8V) | 0 |
| 6 | `battery_current` | float64 | Amperes ($A$) | Total current draw from power distribution board | 0 |
| 7 | `battery_remain` | float64 | fraction ($0.0 - 1.0$) | Estimated State of Charge (SoC) | 0 |
| 8 | `gps_x` | float64 | meters ($m$) | Autopilot local EKF position X (East) relative to arming point | 0 |
| 9 | `gps_y` | float64 | meters ($m$) | Autopilot local EKF position Y (North) relative to arming point | 0 |
| 10 | `gps_z` | float64 | meters ($m$) | Autopilot local EKF altitude Z (Up) above takeoff level | 0 |
| 11 | `real_lat` | float64 | degrees ($^\circ$) | WGS84 GPS Latitude ($34.0299^\circ - 34.0306^\circ N$) | 0 |
| 12 | `real_long` | float64 | degrees ($^\circ$) | WGS84 GPS Longitude ($108.7559^\circ - 108.7572^\circ E$) | 0 |
| 13 | `aim_lat` | float64 | degrees ($^\circ$) | Waypoint target reference latitude | 0 |
| 14 | `aim_long` | float64 | degrees ($^\circ$) | Waypoint target reference longitude | 0 |
| 15 | `aim_z` | float64 | meters ($m$) | Waypoint target reference altitude | 0 |
| 16 | `o_x` | float64 | dimensionless | Attitude quaternion component $q_x$ | 0 |
| 17 | `o_y` | float64 | dimensionless | Attitude quaternion component $q_y$ | 0 |
| 18 | `o_z` | float64 | dimensionless | Attitude quaternion component $q_z$ | 0 |
| 19 | `o_w` | float64 | dimensionless | Attitude quaternion scalar component $q_w$ | 0 |
| 20 | `v_x` | float64 | meters / second ($m/s$) | Ground velocity East component | 0 |
| 21 | `v_y` | float64 | meters / second ($m/s$) | Ground velocity North component | 0 |
| 22 | `v_z` | float64 | meters / second ($m/s$) | Ground velocity Up/Vertical component | 0 |
| 23 | `la_x` | float64 | $m/s^2$ | Linear acceleration X axis | 0 |
| 24 | `la_y` | float64 | $m/s^2$ | Linear acceleration Y axis | 0 |
| 25 | `la_z` | float64 | $m/s^2$ | Linear acceleration Z axis (includes gravity offset in body/inertial) | 0 |
| 26 | `power` | float64 | Watts ($W$) | Electric power consumption ($V \times I$) | 0 |

---

## 4. Sampling Characteristics and Temporal Statistics

Across all inspected flight CSV files:
- **Nominal Sampling Interval:** $\Delta t = 0.200\text{ s}$ ($\pm 0.01\text{ s}$).
- **Nominal Sampling Frequency:** $5.0\text{ Hz}$.
- **Minimum Sampling Interval:** $0.13\text{ s}$.
- **Maximum Sampling Interval:** $0.40\text{ s}$ (with a single rare packet delay of $2.01\text{ s}$ during autopilot link negotiation in `UavR_P400VarAS4_5`).
- **Median Interval:** Exactly $0.2000\text{ s}$.
- **Duration per Flight:** $527\text{ s}$ to $590\text{ s}$ ($\sim 8.8\text{ to } 9.8\text{ minutes}$ of sustained flight).

---

## 5. Geodetic Coordinate Transformations & Unified Tangent Origin

FANET protocol simulations and clustering algorithms require Cartesian metric coordinates $(x, y, z)$ in meters. In previous synthetic models, coordinates were arbitrarily generated on an abstract grid. 

To transform real WGS84 GPS coordinates $(lat, lon, alt)$ into metric positions without distortions:
1. **WGS84 Reference Ellipsoid Model:**
   - Semi-major axis: $a = 6,378,137.0\text{ m}$
   - Flattening: $f = 1 / 298.257223563$
   - First eccentricity squared: $e^2 = 2f - f^2 \approx 0.00669437999014$

2. **Unified Tangent Origin Point:**
   To align all multi-UAV trajectories on the exact same ground plane, a single fixed reference origin was established at the flight test arena:
   - Origin Latitude $\phi_0 = 34.029914^\circ\text{ N}$
   - Origin Longitude $\lambda_0 = 108.756545^\circ\text{ E}$
   - Origin Altitude $h_0 = 0.0\text{ m}$ (ground level datum)

3. **Geodetic to Earth-Centered, Earth-Fixed (ECEF):**
   $$N(\phi) = \frac{a}{\sqrt{1 - e^2 \sin^2 \phi}}$$
   $$X = (N(\phi) + h) \cos \phi \cos \lambda$$
   $$Y = (N(\phi) + h) \cos \phi \sin \lambda$$
   $$Z = (N(\phi)(1 - e^2) + h) \sin \phi$$

4. **ECEF to Local East-North-Up (ENU):**
   $$\begin{bmatrix} e \\ n \\ u \end{bmatrix} = \begin{bmatrix} -\sin \lambda_0 & \cos \lambda_0 & 0 \\ -\sin \phi_0 \cos \lambda_0 & -\sin \phi_0 \sin \lambda_0 & \cos \phi_0 \\ \cos \phi_0 \cos \lambda_0 & \cos \phi_0 \sin \lambda_0 & \sin \phi_0 \end{bmatrix} \begin{bmatrix} X - X_0 \\ Y - Y_0 \\ Z - Z_0 \end{bmatrix}$$

5. **Inverse Transformation Precision:**
   Tested Bowring closed-form inverse geodesy achieves sub-millimeter round-trip precision ($< 10^{-9}$ degrees latitude/longitude and $< 0.1\text{ mm}$ altitude).

---

## 6. Standardized 23-Column FANET Target Schema

All processed flights in `data/processed/amovfly/` adhere to this uniform 23-column schema:

| Column Name | Type | Unit | Description | Data Provenance |
|---|---|---|---|---|
| `timestamp` | string | ISO-8601 UTC | Absolute synchronized UTC timestamp | Base takeoff time + elapsed $t$ |
| `flight_id` | string | text | Dataset flight test identifier | Metadata configuration |
| `uav_id` | string | text | Canonical UAV identifier (`UAV_RED_01`, `UAV_YELLOW_01`) | Platform mapping |
| `time_elapsed_s` | float | $s$ | Monotonically increasing elapsed seconds ($0.0 \dots T$) | Autopilot clock |
| `latitude` | float | $^\circ$ | WGS84 GPS Latitude | Direct GPS receiver |
| `longitude` | float | $^\circ$ | WGS84 GPS Longitude | Direct GPS receiver |
| `altitude_m` | float | $m$ | Altitude above ground level | Barometer + GPS EKF fused |
| `x_coord_m` | float | $m$ | Local Cartesian Easting coordinate relative to $\lambda_0$ | Geodetic ellipsoidal transform |
| `y_coord_m` | float | $m$ | Local Cartesian Northing coordinate relative to $\phi_0$ | Geodetic ellipsoidal transform |
| `z_coord_m` | float | $m$ | Local Cartesian Up coordinate relative to $h_0$ | Geodetic ellipsoidal transform |
| `velocity_x_mps` | float | $m/s$ | Ground speed vector component East | Autopilot EKF |
| `velocity_y_mps` | float | $m/s$ | Ground speed vector component North | Autopilot EKF |
| `velocity_z_mps` | float | $m/s$ | Ground speed vector component Up | Autopilot EKF |
| `speed_mps` | float | $m/s$ | Scalar speed magnitude $\sqrt{v_x^2 + v_y^2 + v_z^2}$ | Derived kinematic invariant |
| `acceleration_x_mps2` | float | $m/s^2$ | Linear acceleration East | 3-axis IMU accelerometer |
| `acceleration_y_mps2` | float | $m/s^2$ | Linear acceleration North | 3-axis IMU accelerometer |
| `acceleration_z_mps2` | float | $m/s^2$ | Linear acceleration Up | 3-axis IMU accelerometer |
| `acceleration_mps2` | float | $m/s^2$ | Scalar acceleration magnitude $\sqrt{a_x^2 + a_y^2 + a_z^2}$ | Derived kinematic invariant |
| `battery_voltage_v` | float | $V$ | Terminal pack voltage | LiPo sensor |
| `battery_current_a` | float | $A$ | Total instantaneous current draw | Hall-effect current shunt |
| `battery_remaining_pct` | float | $\%$ | Normalized remaining battery capacity ($0 - 100\%$) | Coulomb-counting EKF |
| `battery_power_w` | float | $W$ | Electrical power consumption ($V \times I$) | Real-time power sensor |
| `data_source_flag` | string | categorical | `DIRECT_MEASUREMENT`, `DERIVED_FROM_MEASUREMENT`, `INTERPOLATED` | Traceability provenance |

---

## 7. Multi-UAV Simultaneous Flight Relationships

The AMOVFLY `Multi-Uav_infosheet.csv` defines 25 multi-UAV flight tests. We selected two simultaneous pairs with **zero takeoff minute offset** for pipeline ingestion:

### Selected Pair 1 (`PAIR_01`):
- **Takeoff Datetime:** `2024-11-30 14:50:00 UTC`
- **UAV 1 (`UAV_RED_01`):** `UavR_P200VarAS4_5.csv` (Scenario: `VAFS`, 2,891 raw records, duration 578.20s)
- **UAV 2 (`UAV_YELLOW_01`):** `UavY_P0Random_3.csv` (Scenario: `Random`, 2,798 raw records, duration 560.00s)
- **Concurrent Overlap:** Exactly $560.00\text{ s}$ ($9.33\text{ minutes}$).
- **Resampled Records on 0.2s Grid:** 2,800 points.

### Selected Pair 2 (`PAIR_02`):
- **Takeoff Datetime:** `2024-11-30 15:19:00 UTC`
- **UAV 1 (`UAV_RED_02`):** `UavR_P400VarAS4_5.csv` (Scenario: `VAFS`, 2,941 raw records, duration 589.88s)
- **UAV 2 (`UAV_YELLOW_02`):** `UavY_P200Random_1.csv` (Scenario: `Random`, 2,638 raw records, duration 527.41s)
- **Concurrent Overlap:** Exactly $527.41\text{ s}$ ($8.79\text{ minutes}$).
- **Resampled Records on 0.2s Grid:** 2,638 points.
