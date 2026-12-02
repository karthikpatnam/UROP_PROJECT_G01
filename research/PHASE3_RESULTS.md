# PHASE 3 — Empirical Results Report: Real UAV Mobility & Geometric FANET Analysis

## 1. Executive Summary

This report documents the empirical outcomes of **Phase 3: Real UAV Mobility Integration & Geometric FANET Analysis**. 

Using the standardized AMOVFLY telemetry datasets ingested in Phase 2, we integrated a non-extrapolating mobility playback engine ([`data_engineering/mobility_adapter.py`](file:///p:/UROP_PROJECT_G01/data_engineering/mobility_adapter.py)), applied exact quadratic Geometric Link Expiration Time (LET) calculations ([`data_engineering/geometric_analysis.py`](file:///p:/UROP_PROJECT_G01/data_engineering/geometric_analysis.py)), and executed a comprehensive communication-range sensitivity sweep across experimental transmission radii ($R \in [10\text{m}, 25\text{m}, 50\text{m}, 75\text{m}, 100\text{m}]$) using [`data_engineering/topology.py`](file:///p:/UROP_PROJECT_G01/data_engineering/topology.py).

All 49 automated tests in the test suite passed with 100% success rate.

---

## 2. Flight Pairs Evaluated

Two simultaneous real UAV flight pairs from the AMOVFLY dataset were analyzed:

1. **`PAIR_01` (`UavR_P200VarAS4_5` & `UavY_P0Random_3`):**
   - **Nominal Takeoff:** 2024-11-30 14:50:00 UTC
   - **Synchronized Duration:** 559.80 seconds (2,800 steps at $\Delta t = 0.200\text{ s}$)
   - **Flight Types:** Waypoint corridor flight (`VAFS`) paired with 3D volumetric random search (`Random`).
   - **Distance Dynamic Range:** Min $9.55\text{ m}$, Max $92.63\text{ m}$, Mean $52.70 \pm 18.94\text{ m}$.
   - **Relative Speed:** Min $0.04\text{ m/s}$, Max $12.70\text{ m/s}$, Mean $4.38 \pm 2.30\text{ m/s}$.

2. **`PAIR_02` (`UavR_P400VarAS4_5` & `UavY_P200Random_1`):**
   - **Nominal Takeoff:** 2024-11-30 15:19:00 UTC
   - **Synchronized Duration:** 527.40 seconds (2,638 steps at $\Delta t = 0.200\text{ s}$)
   - **Flight Types:** Variable speed waypoint flight paired with random spatial search.
   - **Distance Dynamic Range:** Min $2.30\text{ m}$, Max $95.30\text{ m}$, Mean $58.23 \pm 19.08\text{ m}$.
   - **Relative Speed:** Min $0.04\text{ m/s}$, Max $12.00\text{ m/s}$, Mean $4.20 \pm 1.95\text{ m/s}$.

---

## 3. Geometric Kinematics & Radial Velocity Dynamics

A crucial finding of Phase 3 is the distinction between **scalar relative speed** $\|\mathbf{v}_{ij}\|$ and **radial relative velocity** $v_{\text{radial}} = \frac{\mathbf{r}_{ij} \cdot \mathbf{v}_{ij}}{\|\mathbf{r}_{ij}\|}$.

| Kinematic Metric | Pair 1 Observed Min | Pair 1 Observed Max | Pair 1 Observed Mean | Physical Interpretation |
|---|---|---|---|---|
| **Inter-UAV Distance $d_{12}$** | $9.55\text{ m}$ | $92.63\text{ m}$ | $52.70\text{ m}$ | Low-altitude ad-hoc communication range |
| **Relative Speed $\|\mathbf{v}_{12}\|$** | $0.04\text{ m/s}$ | $12.70\text{ m/s}$ | $4.38\text{ m/s}$ | Absolute speed of coordinate divergence/convergence |
| **Radial Velocity $\dot{d}_{12}$** | $-11.95\text{ m/s}$ | $+12.16\text{ m/s}$ | $-0.01\text{ m/s}$ | Instantaneous separation rate along line of sight |
| **Mobility Similarity $S_{12}$** | $0.468$ | $0.842$ | $0.627$ | Exploratory group mobility cohesion (spatial + speed + cosine dir) |

### Key Insight
When drones fly tangentially or orbit around a common waypoint, relative speed $\|\mathbf{v}_{12}\|$ can be high ($\approx 5\text{ m/s}$) while radial separation rate $\dot{d}_{12} \approx 0\text{ m/s}$. The quadratic Geometric LET solver correctly accounts for this 3D curvature, avoiding premature link-break warnings caused by naive 1D speed projections.

---

## 4. Communication-Range Sensitivity & Topology Dynamics

We performed a parameterized sweep across experimental communication radii for `PAIR_01`:

| Communication Radius $R$ | Mean Connectivity Ratio | Connected Flight Time (%) | Disconnected Time (%) | Total Link Churn (Transitions) | Distinct Link Sessions | Mean Geometric LET ($s$) | Topology Classification |
|---|---|---|---|---|---|---|---|
| **$R = 10\text{ m}$** | $0.0039$ | $0.39\%$ | $99.61\%$ | $2$ transitions (1 app, 1 disapp) | $1$ session | $17.64\text{ s}$ | Almost completely partitioned |
| **$R = 25\text{ m}$** | $0.0925$ | $9.25\%$ | $90.75\%$ | $10$ transitions (5 app, 5 disapp) | $6$ sessions | $66.92\text{ s}$ | Sparse, intermittent contact |
| **$R = 50\text{ m}$** | $0.4271$ | $42.71\%$ | $57.29\%$ | $30$ transitions (15 app, 15 disapp) | $16$ sessions | $37.09\text{ s}$ | Dynamic clustered regime (ideal for clustering tests) |
| **$R = 75\text{ m}$** | $0.8714$ | $87.14\%$ | $12.86\%$ | $16$ transitions (8 app, 8 disapp) | $9$ sessions | $36.00\text{ s}$ | High availability, moderate churn |
| **$R = 100\text{ m}$** | $1.0000$ | $100.00\%$ | $0.00\%$ | $0$ transitions (0 app, 0 disapp) | $1$ session | $46.81\text{ s}$ | Fully connected static backbone |

> **Session vs Transition Counting Convention Note:**  
> At $R=50\text{ m}$, the flight begins connected ($t=0$, initial session active) and ends connected ($t=559.8\text{s}$, final session active). During the flight, there are 15 link loss transitions ($1 \to 0$) and 15 reconnection transitions ($0 \to 1$), yielding exactly **30 transitions**. These correspond to **16 distinct connected sessions** (1 initial session + 14 complete intermediate sessions + 1 final session). The earlier informal mention of 15 sessions counted only the 15 re-entry transitions and omitted the initial boundary session.

### Key Findings
1. **Critical Transition Range ($R = 50\text{ m}$):** At $R = 50\text{ m}$ (standard 802.11p high-throughput line-of-sight range), the network exhibits maximum link churn ($30$ state transitions between connected and disconnected). This provides the richest empirical dynamic benchmark for Link Expiration Time (LET) prediction and event-driven re-clustering algorithms.
2. **Connectivity Saturation ($R \ge 95\text{ m}$):** Because the maximum observed field separation between the two UAVs in `PAIR_01` was $92.62\text{ m}$, any communication range $R \ge 95\text{ m}$ results in $100\%$ continuous connectivity with zero link churn.

---

## 5. Visual Analysis of Generated Figures

Four publication-quality figures were rendered at 300 DPI in [`research/plots/`](file:///p:/UROP_PROJECT_G01/research/plots/):

### 1. Distance & Radial Separation Velocity ([`phase3_distance_and_radial_velocity.png`](file:///p:/UROP_PROJECT_G01/research/plots/phase3_distance_and_radial_velocity.png))
- Top panel displays continuous 3D Euclidean distance $d_{12}(t)$ fluctuating between $9.6\text{ m}$ and $92.6\text{ m}$ over the 560s flight.
- Bottom panel plots signed radial velocity $v_{\text{radial}}(t)$, with filled red regions indicating periods of active separation and filled blue regions indicating converging flight toward close proximity.

### 2. Geometric Link Expiration Time (LET) Evolution ([`phase3_geometric_let.png`](file:///p:/UROP_PROJECT_G01/research/plots/phase3_geometric_let.png))
- Illustrates instantaneous predicted time-to-disconnect for active links under $R=50\text{ m}$, $R=75\text{ m}$, and $R=100\text{ m}$.
- As drones diverge, LET monotonically decreases toward $0\text{ s}$, triggering re-clustering warnings precisely as $d_{12}$ reaches the sphere boundary.

### 3. Time-Varying Link Connectivity States ([`phase3_link_states_and_connectivity.png`](file:///p:/UROP_PROJECT_G01/research/plots/phase3_link_states_and_connectivity.png))
- Binary timeline illustrating discrete connection intervals ($d_{12} \le R$) across $R \in [10\text{m}, 25\text{m}, 50\text{m}, 75\text{m}, 100\text{m}]$.
- Visually proves that $R=50\text{ m}$ captures recurring link lifecycles ($15$ distinct link sessions).

### 4. Communication Range Sensitivity & Topology Dynamics ([`phase3_comm_range_sensitivity.png`](file:///p:/UROP_PROJECT_G01/research/plots/phase3_comm_range_sensitivity.png))
- Dual-axis sensitivity curve showing connected flight time percentage (sigmoid-like curve from $0.4\%$ to $100\%$) contrasted with link churn (bell-shaped curve peaking at $R=50\text{ m}$).

---

## 6. Exported Feature Datasets & Provenance

The following standardized feature matrices were generated and validated:

1. [`data/processed/amovfly/pair_01_mobility_features_r50m.csv`](file:///p:/UROP_PROJECT_G01/data/processed/amovfly/pair_01_mobility_features_r50m.csv)
   - $5,600$ rows ($2$ nodes $\times 2,800$ synchronized steps).
   - Columns include 3D ENU position, 3D velocity, speed, IMU acceleration, neighbor count, inter-node distance, relative speed, radial velocity, geometric LET, group mobility similarity, battery voltage, current, power, and remaining capacity percentage.
2. [`data/processed/amovfly/pair_02_mobility_features_r50m.csv`](file:///p:/UROP_PROJECT_G01/data/processed/amovfly/pair_02_mobility_features_r50m.csv)
   - $5,276$ rows ($2$ nodes $\times 2,638$ synchronized steps).
3. [`data/metadata/feature_provenance.json`](file:///p:/UROP_PROJECT_G01/data/metadata/feature_provenance.json)
   - Full schema definitions, physical units, measurement categories (`DIRECT_MEASUREMENT`, `DERIVED_FROM_MEASUREMENT`, `GEOMETRIC_MODEL`), and missing-value behaviors.
4. [`data/metadata/phase3_experiment_summary.json`](file:///p:/UROP_PROJECT_G01/data/metadata/phase3_experiment_summary.json)
   - Full machine-readable radius sensitivity metrics.

---

## 7. Conclusions & Readiness for Phase 4

Phase 3 has established a mathematically verified mobility and geometric analysis foundation:
- Real UAV trajectories are accessible through deterministic playback.
- Geometric distance, relative velocity, and LET are solved analytically with proper handling of all boundary conditions.
- No existing simulation or ML code was modified or broken.
- The project is fully prepared for Phase 4 (NS-3 network simulation or ML training pipeline integration).
