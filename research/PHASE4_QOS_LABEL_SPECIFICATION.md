# PHASE 4 — QoS Ground-Truth Label Specification & Measurement Methodology

**Project:** *"An Efficient QoS-Aware Hybrid PSO–ML Framework for Adaptive Cluster Head Selection in Flying Ad-Hoc Networks (FANETs)"*  
**Document ID:** `PHASE4_QOS_LABEL_SPECIFICATION.md`  
**Phase:** 4 — Research, Feasibility & Experimental Design  
**Status:** **RESEARCH & DESIGN ONLY — ZERO CODE MODIFICATIONS**

---

## 1. Executive Summary & Scientific Purpose

Machine Learning models in QoS-aware routing and clustering require rigorous, verifiable ground-truth labels. The purpose of this document is to define the exact mathematical formulations, measurement windows, boundary treatments, physical units, and provenance classifications for all simulated network QoS metrics.

### Critical Demarcation: Telemetry vs. Communication
- **AMOVFLY Dataset:** Contains real kinematic telemetry (position, velocity, acceleration) and electrical propulsion battery telemetry (voltage, current, motor power $\sim 228\text{ W}$). It contains **zero communication packet records**.
- **NS-3 Simulator:** Generates discrete packet-level events over 3D UAV trajectories, producing true communication metrics (PDR, delay, jitter, throughput, and radio transceiver energy $\sim 100\text{ mW} - 2\text{ W}$).
- **Prohibition:** Aircraft propulsion power must **never** be used as a communication radio energy metric. They represent physically distinct energy domains separated by three orders of magnitude.

---

## 2. Mathematical Formulations & Measurement Protocols

### 2.1 Packet Delivery Ratio (PDR)

#### Definition & Formula:
Packet Delivery Ratio measures the ratio of successfully received unique data packets at the destination application layer to the total data packets transmitted by the source application layer across a defined observation window $\Delta T$:

$$\text{PDR}_{\text{flow}} = \frac{N_{\text{rx}}}{N_{\text{tx}}} = \frac{\sum_{k=1}^{N_{\text{tx}}} \mathbb{I}(\text{packet } k \text{ received successfully at destination App})}{\sum_{k=1}^{N_{\text{tx}}} \mathbb{I}(\text{packet } k \text{ transmitted by source App})}$$

For network-wide or cluster-wide aggregation:
$$\text{PDR}_{\text{network}} = \frac{\sum_{f \in \mathcal{F}} N_{\text{rx}}^{(f)}}{\sum_{f \in \mathcal{F}} N_{\text{tx}}^{(f)}}$$

#### Edge-Case & Boundary Treatments:
1. **Duplicate Packets:** Retransmissions at the 802.11 MAC layer or routing protocol route rediscovery duplicates that arrive at the destination are filtered at the transport/application layer. Duplicate packets **must not** increment $N_{\text{rx}}$. Only unique packet sequence numbers count toward $N_{\text{rx}}$.
2. **In-Flight Packets at Simulation Termination:** Packets transmitted within a closing margin $\tau_{\text{guard}} = 2.0\text{ s}$ before simulation termination ($T_{\text{sim}}$) may still be in transit. To prevent artificial loss distortion, a **warm-down window** is enforced: traffic generators stop transmitting at $T_{\text{sim}} - \tau_{\text{guard}}$, allowing all in-flight packets to either reach their destination or be legitimately dropped due to collision/queue overflow. Any packet transmitted after traffic stop that remains in flight at $T_{\text{sim}}$ is recorded as dropped.
3. **Control Packets Exclusion:** AODV routing control packets (RREQ, RREP, RERR) and 802.11 MAC management frames (Beacons, ACKs, RTS/CTS) are excluded from the payload PDR calculation; they are tracked separately under Routing Protocol Overhead.

---

### 2.2 End-to-End Packet Latency (Delay)

#### Definition & Formula:
End-to-End Delay ($\tau$) represents the total time elapsed from the instant a data packet is generated and queued at the source application layer to the instant it is completely received and decoded at the destination application layer:

$$\tau_k = t_{\text{rx}, k} - t_{\text{tx}, k}$$

where $\tau_k$ accounts for:
$$\tau_k = \tau_{\text{queue}} + \tau_{\text{proc}} + \tau_{\text{contention}} + \tau_{\text{tx}} + \tau_{\text{prop}}$$

#### Statistical Aggregations:
Because packet delay in ad-hoc networks exhibits heavy-tailed, non-Gaussian distributions due to CSMA/CA backoff and route discovery pauses, three summary statistics must be recorded:
1. **Mean Delay ($\bar{\tau}$):**
   $$\bar{\tau} = \frac{1}{N_{\text{rx}}} \sum_{k=1}^{N_{\text{rx}}} \tau_k$$
2. **Median Delay ($\tau_{\text{med}}$ / $P_{50}$):** 50th percentile of successful packet delays (robust to occasional multi-second route discovery spikes).
3. **95th Percentile Delay ($\tau_{95}$ / $P_{95}$):** Critical QoS SLA metric indicating worst-case latency tail.

#### Lost Packet Treatment:
- **Strict Rule:** Lost packets **must never** be assigned an arbitrary infinite delay ($\infty$) or penalty value in the delay sum, as this invalidates arithmetic means.
- Lost packets are recorded strictly under the **Packet Loss Ratio** metric. The delay statistics are conditioned exclusively on successfully delivered packets ($\mathcal{S}_{\text{rx}}$):
  $$\bar{\tau} = \mathbb{E}[\tau_k \mid k \in \mathcal{S}_{\text{rx}}]$$

---

### 2.3 Network Throughput

#### Definition & Formula:
Throughput measures the average rate of successful payload information delivery over a specified observation interval $\Delta t_{\text{window}}$:

$$\text{Throughput} = \frac{8 \times \sum_{k \in \mathcal{S}_{\text{rx}, \Delta t}} L_k}{\Delta t_{\text{window}}} \quad [\text{bits per second / bps}]$$

where $L_k$ is the application-layer payload size in bytes (excluding IP, UDP, and MAC headers).

#### Granularity & Units:
- **Instantaneous Windowed Throughput:** Computed over rolling sliding windows of $\Delta t = 1.0\text{ s}$ to capture the impact of high-speed UAV topology transitions.
- **Aggregate Session Throughput:** Computed over the entire active traffic duration $T_{\text{active}} = T_{\text{sim}} - T_{\text{warmup}} - \tau_{\text{guard}}$.
- **Standard Unit:** Kilobits per second ($\text{Kbps}$) or Megabits per second ($\text{Mbps}$).

---

### 2.4 Packet Loss Ratio (PLR) vs. PDR: Multicollinearity Audit

#### Mathematical Relationship:
$$\text{PLR} = \frac{N_{\text{tx}} - N_{\text{rx}}}{N_{\text{tx}}} = 1 - \text{PDR}$$

#### ML Design Implication:
- **Degenerate Multicollinearity:** PLR and PDR are linearly dependent ($r = -1.0$).
- **Rule:** Machine learning multi-target regression models **must not** train on both PDR and PLR simultaneously. Training on both introduces redundant gradients, wastes capacity, and risks contradictory predictions under model variance.
- **Selection:** **PDR is selected as the primary target metric**; PLR is treated as an auxiliary derived reporting metric.

---

### 2.5 Radio Energy Consumption vs. Airframe Propulsion Power

A rigorous FANET evaluation must maintain strict separation between communication transceiver energy and multirotor propulsion mechanics.

```
+----------------------------------------------------------------------------------------------------+
|                                    FANET ENERGY DOMAIN SEPARATION                                  |
+----------------------------------------------------------------------------------------------------+

  Domain 1: Wireless Communication Radio Energy (SIMULATOR GENERATED)
  -------------------------------------------------------------------
  - Transceiver States: TX (Transmit), RX (Receive), IDLE, SLEEP.
  - Power Levels: P_tx ~ 1.0 W - 2.0 W, P_rx ~ 0.5 W, P_idle ~ 0.1 W - 0.2 W.
  - Total Radio Energy: E_radio = \int P_radio(t) dt  [Joules]
  - Role: Directly influenced by clustering, routing hops, transmission distance, packet rate.
  - Source: NS-3 WifiRadioEnergyModel.

  Domain 2: Aircraft Aerodynamic Propulsion Power (REAL TELEMETRY / FLIGHT DYNAMICS)
  ---------------------------------------------------------------------------------
  - Mechanical Flight Loads: Hovering, thrust, climbing, rotor drag.
  - Power Levels: P_propulsion ~ 150 W - 350 W (AMOVFLY observed mean: 228.0 W).
  - Total Battery Drain: E_flight = \int V_batt(t) * I_batt(t) dt  [Joules / Watt-hours]
  - Role: Governed by aircraft mass (1.5 kg), air speed, climb rate, wind resistance.
  - Source: AMOVFLY Onboard ESC / Power Module Telemetry.
+----------------------------------------------------------------------------------------------------+
```

#### Energy Metric Classification:
1. **Radio Transceiver Energy ($E_{\text{comm}}$):**
   $$E_{\text{comm}} = \sum_{\text{state} \in \{\text{TX, RX, IDLE, SLEEP}\}} P_{\text{state}} \cdot t_{\text{state}} \quad [\text{Joules}]$$
   *Classification:* `DIRECT SIMULATOR MEASUREMENT` (via `ns3::WifiRadioEnergyModel`).
2. **Propulsion Power ($P_{\text{mech}}$):**
   $$P_{\text{mech}} = V_{\text{battery}} \times I_{\text{battery}} \quad [\text{Watts}]$$
   *Classification:* `DIRECT MEASUREMENT` from AMOVFLY telemetry.
3. **Composite Energy Efficiency Index ($\eta_{\text{net}}$):**
   $$\eta_{\text{net}} = \frac{\text{Total Payload Bits Delivered}}{E_{\text{comm}}} \quad [\text{bits / Joule}]$$
   *Classification:* `DERIVED FROM SIMULATOR MEASUREMENTS`.

---

## 3. Comprehensive Metric Provenance Matrix

| Metric Name | Symbol | Units | Provenance Level | Generating Subsystem | Scientific Interpretation |
|---|:---:|:---:|:---:|:---:|---|
| **Packet Delivery Ratio** | $\text{PDR}$ | $\%$ or $[0, 1]$ | `DIRECT SIMULATOR MEASUREMENT` | NS-3 FlowMonitor | Application layer link delivery reliability |
| **Mean End-to-End Delay** | $\bar{\tau}$ | $\text{ms}$ or $\text{s}$ | `DIRECT SIMULATOR MEASUREMENT` | NS-3 FlowMonitor | Average transmission latency of delivered packets |
| **95th Percentile Delay** | $\tau_{95}$ | $\text{ms}$ | `DIRECT SIMULATOR MEASUREMENT` | NS-3 FlowMonitor | Worst-case latency tail for QoS SLA guarantees |
| **Average Jitter** | $\sigma_{\tau}$ | $\text{ms}$ | `DIRECT SIMULATOR MEASUREMENT` | NS-3 FlowMonitor | Statistical variance in inter-packet arrival times |
| **Throughput** | $\text{Thr}$ | $\text{Kbps}$ | `DIRECT SIMULATOR MEASUREMENT` | NS-3 FlowMonitor | Successful payload information delivery rate |
| **Radio Energy Consumed** | $E_{\text{radio}}$ | $\text{Joules}$ | `DIRECT SIMULATOR MEASUREMENT` | NS-3 Energy Model | Energy consumed by wireless interface |
| **Propulsion Power** | $P_{\text{prop}}$ | $\text{Watts}$ | `REAL SENSOR MEASUREMENT` | AMOVFLY Telemetry | Electrical power drawn by lift motors/rotors |
| **Residual Battery Ratio** | $E_{\text{res}}$ | $[0, 1]$ | `REAL SENSOR MEASUREMENT` | AMOVFLY Telemetry | Remaining flight endurance |
| **Inter-UAV Distance** | $d_{ij}$ | $\text{m}$ | `DERIVED FROM MEASUREMENT` | Geometric Analysis | 3D Euclidean separation distance |
| **Radial Velocity** | $\dot{d}_{ij}$ | $\text{m/s}$ | `DERIVED FROM MEASUREMENT` | Geometric Analysis | Separation rate along line-of-sight |
| **Geometric LET** | $t_{\text{expire}}$ | $\text{s}$ | `MODEL-DEPENDENT ESTIMATE` | Exact Quadratic Solver | Kinematic extrapolation horizon until $d > R$ |
| **Mobility Similarity** | $S_{ij}$ | $[0, 1]$ | `EXPLORATORY HEURISTIC` | Cluster Formation | Heuristic combination of space, speed, and direction |
| **Predicted QoS Score** | $\hat{Q}$ | $[0, 1]$ | `ML MODEL INFERENCE` | XGBoost / SVR | Multi-factor prediction of cluster head suitability |

---

## 4. QoS Ground-Truth Output Data Schema

To ensure seamless ingestion by the Python ML pipeline, simulation results must be serialized into a strictly typed, versioned CSV and JSON schema.

### 4.1 Schema Definition (`simulated_fanet_qos_dataset.csv`)

| Column Name | Data Type | Units / Range | Nullable | Source | Description |
|---|:---:|:---:|:---:|:---:|---|
| `sim_run_id` | `string` | UUID / hash | No | Metadata | Unique identifier for the simulation execution |
| `scenario_id` | `string` | Categorical | No | Config | Scenario label (`TRACK_A_AMOVFLY`, `TRACK_B_SYNTHETIC_50N`, etc.) |
| `mobility_seed` | `int64` | $[1, 2^{31}-1]$ | No | Config | Seed used to generate or sample trajectory playback |
| `simulation_seed` | `int64` | $[1, 2^{31}-1]$ | No | Config | NS-3 `RngSeedManager` seed for wireless channel / CSMA |
| `timestamp_s` | `float64` | $[0.0, T_{\text{sim}}]$ | No | Simulator | Mid-point timestamp of observation window |
| `window_duration_s` | `float64` | $\text{s}$ ($1.0 - 5.0$) | No | Config | Observation time window for metric aggregation |
| `src_node_id` | `int32` | $[0, N-1]$ | No | Topology | Transmitting UAV node ID |
| `dst_node_id` | `int32` | $[0, N-1]$ | No | Topology | Destination UAV node ID (Cluster Head or Sink) |
| `is_ch_link` | `bool` | `True / False` | No | Topology | Whether link connects a Cluster Member to its elected CH |
| `3d_distance_m` | `float64` | $\ge 0.0\text{ m}$ | No | Trajectory | 3D Euclidean distance between src and dst at timestamp |
| `relative_speed_mps` | `float64` | $\ge 0.0\text{ m/s}$ | No | Trajectory | Scalar relative speed magnitude $\|\mathbf{v}_{\text{rel}}\|$ |
| `radial_velocity_mps`| `float64` | $[-\infty, +\infty]$ | No | Trajectory | Separation rate along line-of-sight ($\dot{d}_{ij}$) |
| `geometric_let_s` | `float64` | $\ge 0.0$ or `inf` | No | Kinematics | Quadratic geometric link expiration time |
| `tx_packets` | `int32` | $\ge 0$ | No | FlowMonitor | Unique application packets sent in window |
| `rx_packets` | `int32` | $\ge 0$ | No | FlowMonitor | Application packets received successfully in window |
| `lost_packets` | `int32` | $\ge 0$ | No | FlowMonitor | Packets dropped due to collisions, fading, or queue overflow |
| `pdr` | `float64` | $[0.0, 1.0]$ | No | Derived | Ground-truth Packet Delivery Ratio ($N_{\text{rx}} / N_{\text{tx}}$) |
| `mean_delay_s` | `float64` | $\ge 0.0$ | Yes (if $N_{\text{rx}}=0$) | FlowMonitor | Mean end-to-end latency of delivered packets |
| `p95_delay_s` | `float64` | $\ge 0.0$ | Yes (if $N_{\text{rx}}=0$) | FlowMonitor | 95th percentile latency of delivered packets |
| `throughput_kbps` | `float64` | $\ge 0.0\text{ Kbps}$ | No | FlowMonitor | Payload throughput delivered in window |
| `radio_energy_j` | `float64` | $\ge 0.0\text{ J}$ | No | EnergyModel | Radio energy expended by transmitting and receiving nodes |

---

## 5. Summary & Verification Rules

1. **No In-Flight Packet Ambiguity:** A minimum $2.0\text{ s}$ traffic pause before simulation end ensures clean closure of in-flight packet states.
2. **No Infinite Delay Insertion:** Lost packets are handled via PDR/Loss ratios; delay is calculated only over successfully received packets.
3. **No Domain Conflation:** Electrical motor power from AMOVFLY is stored under `aircraft_telemetry` and strictly separated from `radio_energy_j`.
4. **Deterministic Seeds:** Every simulation row is tagged with both `mobility_seed` and `simulation_seed` to ensure 100% bit-exact experimental replication.
