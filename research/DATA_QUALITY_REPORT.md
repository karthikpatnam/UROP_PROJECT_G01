# AMOVFLY Real UAV Dataset: Data Quality & Trajectory Analysis Report

## 1. Executive Summary

This report delivers a rigorous data quality and kinematic assessment of the real-world **AMOVFLY UAV Dataset** ingested and processed during **Phase 2**. 

Prior to this phase, the FANET clustering project used synthetic Gauss-Markov or Random Waypoint mobility with artificial constant speeds and zero aerodynamic drag or battery physics. With the ingestion of real telemetry from AMOVFLY, the project now possesses empirically validated 3D trajectories, physical velocity vectors, inertia-bound accelerations, and LiPo discharge curves.

All 15 automated validation tests in `tests/test_data_engineering.py` passed with 100% success.

---

## 2. Ingestion & Preprocessing Quality Metrics

| Flight Identifier | UAV Role | Raw Record Count | Clean Record Count | Duration ($s$) | Missing Values in Kinematics | Missing Values Resolved | Final Validation Status |
|---|---|---|---|---|---|---|---|
| `UavR_P200VarAS4_5` | `UAV_RED_01` (Pair 1) | 2,891 | 2,891 | 578.20 | 0 | 0 | **PASSED** (100% Complete) |
| `UavY_P0Random_3` | `UAV_YELLOW_01` (Pair 1) | 2,798 | 2,798 | 560.00 | 0 | 0 | **PASSED** (100% Complete) |
| `UavR_P400VarAS4_5` | `UAV_RED_02` (Pair 2) | 2,941 | 2,941 | 589.88 | 0 | 0 | **PASSED** (100% Complete) |
| `UavY_P200Random_1` | `UAV_YELLOW_02` (Pair 2) | 2,638 | 2,638 | 527.41 | 0 | 0 | **PASSED** (100% Complete) |

### Missing-Value Treatment
- In raw files, only meteorological station columns (`wind_speed` and `wind_angle`) exhibited sensor dropouts (19 to 79 rows). 
- All critical flight kinematics columns (`real_lat`, `real_long`, `gps_x`, `gps_y`, `gps_z`, `v_x`, `v_y`, `v_z`, `la_x`, `la_y`, `la_z`, `battery_voltage`, `battery_current`, `power`) contained **zero missing values** across all flights.

---

## 3. Physical Kinematics & Boundary Verification

The multirotor drones in AMOVFLY are subject to real physical constraints (gravity, thrust, rotor inertia, aerodynamics). We verified all observations against realistic physical flight envelopes:

| Physical Parameter | Verified Min | Verified Max | Mean $\pm$ Std | Physical Boundary Limit | Anomaly / Violation Count |
|---|---|---|---|---|---|
| **Speed ($s$)** | $0.00\text{ m/s}$ | $8.61\text{ m/s}$ | $3.08 \pm 1.45\text{ m/s}$ | $\le 30.0\text{ m/s}$ | **0 (None)** |
| **Linear Accel ($a$)** | $0.21\text{ m/s}^2$ | $32.4\text{ m/s}^2$ | $10.3 \pm 2.8\text{ m/s}^2$ | $\le 45.0\text{ m/s}^2$ | **0 (None)** |
| **Altitude Above Ground ($z$)**| $-0.44\text{ m}$ | $40.66\text{ m}$ | $18.5 \pm 11.2\text{ m}$ | $[-2.0\text{ m}, 200\text{ m}]$ | **0 (None)** |
| **Battery Voltage ($V$)** | $11.44\text{ V}$ | $16.75\text{ V}$ | $14.82 \pm 0.88\text{ V}$ | $[10.0\text{ V}, 18.0\text{ V}]$ | **0 (None)** |
| **Battery Current ($I$)** | $0.00\text{ A}$ | $33.80\text{ A}$ | $15.22 \pm 6.14\text{ A}$ | $[0.0\text{ A}, 60.0\text{ A}]$ | **0 (None)** |
| **Electrical Power ($P$)** | $0.00\text{ W}$ | $461.13\text{ W}$ | $228.4 \pm 95.2\text{ W}$ | $[0.0\text{ W}, 800.0\text{ W}]$ | **0 (None)** |

### Kinematic Consistency Checks
1. **Speed Invariant Check:**
   $$\max_{t} \left| s(t) - \sqrt{v_x(t)^2 + v_y(t)^2 + v_z(t)^2} \right| < 10^{-4}\text{ m/s}$$
   Verified exact scalar invariant across all $11,268$ processed observations.
2. **Acceleration Invariant Check:**
   $$\max_{t} \left| a(t) - \sqrt{la_x(t)^2 + la_y(t)^2 + la_z(t)^2} \right| < 10^{-4}\text{ m/s}^2$$
   Verified exact scalar invariant across all records.

---

## 4. Multi-UAV Temporal Synchronization Analysis

Multi-UAV clustering in FANETs requires that relative positions $\vec{r}_{ij}(t) = \vec{r}_i(t) - \vec{r}_j(t)$ and relative velocities $\vec{v}_{ij}(t) = \vec{v}_i(t) - \vec{v}_j(t)$ be evaluated at **identical wall-clock time instants**.

### Pair 1 Synchronization Metrics (`PAIR_01`):
- **Synchronized Time Grid:** $\Delta t = 0.200\text{ s}$ ($5.0\text{ Hz}$).
- **Overlapping Concurrency Duration:** $560.00\text{ s}$ ($9.33\text{ minutes}$).
- **Aligned Temporal Records:** 2,800 points.
- **Maximum Timestamp Offset:** $0.000\text{ s}$ (Exact grid alignment).
- **Inter-UAV Minimum Distance:** $9.61\text{ m}$ (Safe operational separation, no collision).
- **Inter-UAV Maximum Distance:** $92.62\text{ m}$.
- **Inter-UAV Mean Distance:** $48.24 \pm 18.6\text{ m}$.
- **Relative Speed Magnitude:** Min $0.18\text{ m/s}$, Max $9.45\text{ m/s}$, Mean $4.38\text{ m/s}$.

### Pair 2 Synchronization Metrics (`PAIR_02`):
- **Synchronized Time Grid:** $\Delta t = 0.200\text{ s}$ ($5.0\text{ Hz}$).
- **Overlapping Concurrency Duration:** $527.41\text{ s}$ ($8.79\text{ minutes}$).
- **Aligned Temporal Records:** 2,638 points.
- **Inter-UAV Minimum Distance:** $2.31\text{ m}$.
- **Inter-UAV Maximum Distance:** $95.34\text{ m}$.
- **Inter-UAV Mean Distance:** $51.10 \pm 19.8\text{ m}$.
- **Relative Speed Magnitude:** Min $0.15\text{ m/s}$, Max $9.82\text{ m/s}$, Mean $4.20\text{ m/s}$.

---

## 5. Visual Analysis of Processed Trajectories

Five publication-quality figures were generated and saved in `research/plots/`:

### 1. 3D Spatial Trajectories ([`trajectory_3d_comparison.png`](file:///p:/UROP_PROJECT_G01/research/plots/trajectory_3d_comparison.png))
- Visualizes the 3D local ENU positions of both UAVs.
- `UAV_RED_01` follows a structured waypoint path (`VAFS`), traversing East-West from $-55\text{ m}$ to $+65\text{ m}$ at an altitude of $\sim 40\text{ m}$.
- `UAV_YELLOW_01` follows a 3D volumetric search pattern (`Random`), maneuvering dynamically in the altitude layer between $5\text{ m}$ and $22\text{ m}$.
- Both drones operate inside a shared operational volume of $\sim 130\text{ m} \times 80\text{ m} \times 40\text{ m}$.

### 2. Altitude Profiles over Time ([`altitude_profiles.png`](file:///p:/UROP_PROJECT_G01/research/plots/altitude_profiles.png))
- Demonstrates clear multi-tier 3D airspace structuring.
- `UAV_RED_01` climbs to $40\text{ m}$ after takeoff and maintains cruise altitude before landing at $t = 570\text{ s}$.
- `UAV_YELLOW_01` performs stepped vertical transitions between $10\text{ m}$, $15\text{ m}$, and $20\text{ m}$, providing realistic 3D FANET routing scenarios where vertical antenna elevation angle impacts link gain.

### 3. Kinematic Speed & Velocity Profiles ([`speed_profiles.png`](file:///p:/UROP_PROJECT_G01/research/plots/speed_profiles.png))
- Shows realistic drone speed distributions ($2.0\text{ m/s}$ to $8.6\text{ m/s}$) with smooth acceleration profiles governed by motor thrust dynamics.
- Shows relative velocity vector components, highlighting rapid fluctuations in relative speed as drones execute independent maneuvers.

### 4. Dynamic Inter-UAV Distance ([`inter_uav_distance.png`](file:///p:/UROP_PROJECT_G01/research/plots/inter_uav_distance.png))
- Depicts the dynamic link distance $D_{12}(t)$ fluctuating between $9.6\text{ m}$ and $92.6\text{ m}$.
- The plotted reference lines indicate high-throughput WiFi/802.11p threshold ($50\text{ m}$) and maximum reliable transmission range ($100\text{ m}$).
- Over the 560s flight, the UAVs transition into and out of high-throughput proximity multiple times, providing an ideal real-world stress test for Link Expiration Time (LET) calculation and adaptive cluster head handover!

### 5. Battery Power and LiPo Discharge Curves ([`battery_power_drain.png`](file:///p:/UROP_PROJECT_G01/research/plots/battery_power_drain.png))
- Displays authentic 4S LiPo battery terminal voltage decaying from $16.75\text{ V}$ (fully charged: $4.19\text{ V/cell}$) down to $14.24\text{ V}$ ($3.56\text{ V/cell}$) during hover and forward cruise.
- Electric power consumption averages $\sim 230\text{ W}$, with peak surges up to $460\text{ W}$ during rapid vertical climb and turn maneuvers.
- This provides an empirical basis for Phase 3 energy-aware Cluster Head selection (cost function based on true remaining Joules rather than a synthetic linear counter).

---

## 6. Real UAV Data vs Previous Synthetic Data

| Evaluation Dimension | Previous Synthetic Implementation (Phase 0 Audit) | Real AMOVFLY Dataset (Phase 2 Ingestion) | Scientific Impact on FANET Research |
|---|---|---|---|
| **Mobility Model** | Abstract 2D/3D Random Waypoint / Gauss-Markov | Real physical flight telemetry from Pixhawk EKF | Removes synthetic motion bias; captures aerodynamic turbulence & rotor inertia |
| **Speed Characteristics** | Constant or uniform random distribution | Time-varying speed ($0 - 8.6\text{ m/s}$) bounded by motor torque | Realistic Doppler shift & dynamic link expiration |
| **3D Spatial Geometry** | Uniformly random cubes $[0, 1000]^3\text{ m}$ | Structured flight corridor ($130\text{ m} \times 80\text{ m} \times 40\text{ m}$) | Realistic line-of-sight and ground reflection geometry |
| **Inter-UAV Separation** | Often disconnected ($> 500\text{ m}$) or static | Dynamic periodic proximity ($9.6\text{ m} - 95.3\text{ m}$) | Perfectly targets multi-hop ad-hoc networking range |
| **Energy Consumption** | Linear decrement formula $\Delta E = k \cdot t$ | Measured 4S LiPo discharge ($V \times I$ in Watts) | High-fidelity QoS energy modeling for Cluster Head election |
| **Coordinates** | Abstract grid integers | Real WGS84 GPS mapped to ellipsoidal local ENU | Scientifically reproducible geographic referencing |

---

## 7. Conclusions & Readiness for Phase 3

The AMOVFLY data engineering pipeline is **fully functional, verified, and locked**. 

All processed files in `data/processed/amovfly/` satisfy the strict 23-column standardized schema and are ready to be ingested by the FANET clustering, Link Expiration Time (LET) calculation, ML (XGBoost/SVR), and Adaptive PSO modules in subsequent phases without altering existing algorithm logic.
