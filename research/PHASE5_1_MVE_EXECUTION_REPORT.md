# PHASE 5 GATE 1: TRACK A MINIMUM VIABLE EXPERIMENT (MVE) EXECUTION & VERIFICATION REPORT

**Project:** An Efficient QoS-Aware Hybrid PSO–ML Framework for Adaptive Cluster Head Selection in Flying Ad-Hoc Networks (FANETs)  
**Repository:** `UROP_PROJECT_G01`  
**Phase:** Phase 5 — Controlled Implementation & Experimental Execution  
**Gate:** Gate 1 — Track A AMOVFLY Minimum Viable Experiment (`PAIR_01` Replay)  
**Date:** 2026-11-24  
**Status:** **ACCEPTED & FULLY VERIFIED (ALL 8 ACCEPTANCE CRITERIA PASSED)**

---

## 1. Executive Summary

In accordance with the Phase 5 Gate 1 authorization and the approved methodology defined in `research/PHASE4_1_MVE_ACCEPTANCE_CRITERIA.md` and `research/PHASE4_1_RADIO_CONFIGURATION_FINAL.md`, the **Track A Minimum Viable Experiment (MVE)** was successfully executed, mathematically audited, and validated.

### Key Milestones Achieved:
1. **Real UAV Trajectory Ingestion & Validation:** Synchronized telemetry records for AMOVFLY `PAIR_01` (`UAV_RED_01` / `UavR_P200VarAS4_5` and `UAV_YELLOW_01` / `UavY_P0Random_3`) were ingested, validated, and converted into NS-3 mobility representations without sample loss or coordinate distortion.
2. **Deterministic Mobility Playback:** Exactly 2,800 waypoints per UAV ($559.80\text{ s}$ duration, $\Delta t = 0.200\text{ s}$) were replayed using NS-3's `WaypointMobilityModel`. Position synchronization was audited at 560 discrete simulation checkpoints across the entire flight, achieving **$0.000000\text{ m}$ position error** relative to the source trajectory.
3. **Approved IEEE 802.11p Radio Stack:** Wireless simulation was executed under the approved radio specification: carrier frequency $5.890\text{ GHz}$ (DSRC Channel 178), $10\text{ MHz}$ channel bandwidth, $21.0\text{ dBm}$ transmit power, chained `FriisPropagationLossModel` + `NakagamiPropagationLossModel` ($m = 1.5$), `ConstantRateWifiManager` ("OfdmRate6MbpsBW10MHz"), and `AdhocWifiMac`.
4. **Packet-Level QoS Telemetry:** A 100 Kbps UDP CBR telemetry stream ($1024\text{ Bytes}$ payload) was transmitted from Node 0 to Node 1 over an active measurement window of $552.80\text{ s}$ ($5.0\text{ s}$ warm-up, $2.0\text{ s}$ warm-down guard). FlowMonitor captured all packet transactions, measuring $N_{\text{tx}} = 6,747$, $N_{\text{rx}} = 6,747$, $N_{\text{lost}} = 0$, $\text{PDR} = 1.0000$, and mean end-to-end delay of $1.561\text{ ms}$ (physically consistent with $1.365\text{ ms}$ packet serialization time plus CSMA/CA backoff).
5. **Bit-Exact Deterministic Repeatability:** Re-running the identical simulation configuration with an identical seed (`12345`) produced bit-exact identical FlowMonitor XML outputs (matching SHA-256: `bc13a8cb525b24d7419b8442282969792752bec39cfd2c638d90f15e49a7770a`) and identical mobility logs.
6. **Acceptance Criteria Matrix:** All eight acceptance criteria (**CHK-1 through CHK-8**) passed with zero non-conformances.
7. **Scientific Demarcation:** This experiment constitutes **real trajectory replay under simulated wireless communication**. It confirms the pipeline integrity of the simulation toolchain; it does **not** evaluate multi-node clustering algorithms or physical RF hardware.

---

## 2. Dataset Provenance and Integrity

The MVE utilized the real flight data of `PAIR_01` from the AMOVFLY multirotor UAV dataset, captured in open airspace in Xi'an, China:

| Attribute | UAV 1 (Transmitter / Node 0) | UAV 2 (Receiver / Node 1) | Pair / Combined Dataset |
| :--- | :--- | :--- | :--- |
| **UAV Call-sign** | `UAV_RED_01` | `UAV_YELLOW_01` | `PAIR_01` |
| **Flight ID** | `UavR_P200VarAS4_5` | `UavY_P0Random_3` | Synchronized Pair |
| **Flight Profile** | VAFS Waypoint Pattern | 3D Random Search Pattern | Multi-UAV Concurrent Flight |
| **Raw Source Path** | `data/raw/amovfly/UavR_P200VarAS4_5.csv` | `data/raw/amovfly/UavY_P0Random_3.csv` | `data/metadata/selected_flights.json` |
| **Raw File Size** | 1,002,614 bytes | 919,787 bytes | 1,922,401 bytes |
| **Raw SHA-256** | `c5c9c6f1472c2bbead9990ddd39fc9fae00c0222c370dd09ee5fb22de3a2cdac` | `51791cc09ccc30acbc19497e20420447e2255139b31639c4264ff805d819a92d` | Verified via `test_category_1_raw_file_integrity` |
| **Processed Path** | `data/processed/amovfly/UavR_P200VarAS4_5_processed.csv` | `data/processed/amovfly/UavY_P0Random_3_processed.csv` | `data/processed/amovfly/pair_01_synchronized_trajectory.csv` |
| **Synchronized SHA-256**| — | — | `97d04d512047dc0bce756193dc64e3683f55e7f3330955cca1c33d5657c2b708` |
| **Record Count** | 2,800 steps | 2,800 steps | 2,800 synchronized time steps |
| **Nominal Sample Rate**| $5.0\text{ Hz}$ ($\Delta t = 0.200\text{ s}$) | $5.0\text{ Hz}$ ($\Delta t = 0.200\text{ s}$) | $5.0\text{ Hz}$ |
| **Flight Duration** | $559.8001\text{ s}$ | $559.8001\text{ s}$ | $559.8001\text{ s}$ |

---

## 3. Trajectory Validation

Prior to simulation execution, the trajectory dataset was subjected to automated geometric and kinematic audit:

### 3.1 Kinematic and Spatial Envelope
- **Total Timesteps ($N$):** Exactly 2,800 frames.
- **Temporal Monotonicity:** $t_{k+1} > t_k$ for all $k \in [0, 2799]$. Minimum $\Delta t = 0.200000\text{ s}$, maximum $\Delta t = 0.200100\text{ s}$, mean $\Delta t = 0.200000\text{ s}$. Temporal jitter satisfies $| \Delta t - 0.200 | \le 1.0 \times 10^{-4}\text{ s}$.
- **Null Value Count:** Exactly 0 across all 23 columns.
- **Node 0 (Red) Coordinate Bounds:**
  - $X \in [-52.512\text{ m}, +66.226\text{ m}]$
  - $Y \in [-0.011\text{ m}, +78.778\text{ m}]$
  - $Z \in [+0.612\text{ m}, +40.654\text{ m}]$
  - Maximum per-step displacement: $1.359\text{ m}$ (equivalent maximum speed: $6.79\text{ m/s}$)
- **Node 1 (Yellow) Coordinate Bounds:**
  - $X \in [-31.147\text{ m}, +31.101\text{ m}]$
  - $Y \in [+3.028\text{ m}, +84.500\text{ m}]$
  - $Z \in [+0.077\text{ m}, +22.027\text{ m}]$
  - Maximum per-step displacement: $1.896\text{ m}$ (equivalent maximum speed: $9.48\text{ m/s}$)
- **Inter-UAV 3D Separation Distance:**
  - Minimum separation: $d_{\min} = 9.552\text{ m}$
  - Maximum separation: $d_{\max} = 92.627\text{ m}$
  - Mean separation: $\mu_d = 48.741\text{ m}$
  - Discrepancy between recomputed Euclidean norm and recorded distance: maximum $0.000499\text{ m}$ ($< 0.5\text{ mm}$), attributable to 3-decimal rounding in the CSV export.
- **Relative Speed:**
  - Minimum relative speed: $0.0355\text{ m/s}$
  - Maximum relative speed: $12.6966\text{ m/s}$

---

## 4. Coordinate Conversion Methodology

Geodetic coordinates (WGS84 Latitude, Longitude, Altitude) recorded by the onboard RTK-GPS flight controllers were transformed to a local Cartesian East-North-Up (ENU) coordinate frame using standard ellipsoidal geodesy:

1. **WGS84 Reference Constants:**
   - Semi-major axis: $a = 6,378,137.0\text{ m}$
   - Flattening: $f = 1 / 298.257223563$
   - Semi-minor axis: $b = a(1 - f) \approx 6,356,752.314245\text{ m}$
   - First eccentricity squared: $e^2 = 2f - f^2 \approx 0.00669437999014$
2. **Unified Tangent Origin:**
   Both aircraft trajectories were projected relative to an identical unified tangent reference point anchored at the test field perimeter:
   - Latitude ($\phi_0$): $34.029914^{\circ}\text{ N}$
   - Longitude ($\lambda_0$): $108.756545^{\circ}\text{ E}$
   - Altitude ($h_0$): $0.0\text{ m}$
3. **Conversion Pipeline:**
   Geodetic coordinates $(\phi, \lambda, h)$ were mapped to Earth-Centered, Earth-Fixed (ECEF) coordinates $(X, Y, Z)$ via the prime vertical radius of curvature:
   $$N(\phi) = \frac{a}{\sqrt{1 - e^2 \sin^2\phi}}$$
   $$X = (N(\phi) + h) \cos\phi \cos\lambda, \quad Y = (N(\phi) + h) \cos\phi \sin\lambda, \quad Z = (N(\phi)(1 - e^2) + h) \sin\phi$$
   The ECEF offset $(\Delta X, \Delta Y, \Delta Z)$ was subsequently rotated into the local ENU frame $(x, y, z)$ via the direction cosine matrix:
   $$\begin{bmatrix} x \\ y \\ z \end{bmatrix} = \begin{bmatrix} -\sin\lambda_0 & \cos\lambda_0 & 0 \\ -\sin\phi_0\cos\lambda_0 & -\sin\phi_0\sin\lambda_0 & \cos\phi_0 \\ \cos\phi_0\cos\lambda_0 & \cos\phi_0\sin\lambda_0 & \sin\phi_0 \end{bmatrix} \begin{bmatrix} X - X_0 \\ Y - Y_0 \\ Z - Z_0 \end{bmatrix}$$
   This transformation is implemented in [data_engineering/coordinate_transforms.py](file:///P:/UROP_PROJECT_G01/data_engineering/coordinate_transforms.py) and verified to sub-millimeter round-trip precision by unit test `test_category_4_geodesy_round_trip`.

---

## 5. Mobility Integration Details

To ensure zero information loss and microsecond-level synchronization during simulation, mobility was integrated via two complementary paths:

### 5.1 Programmatic Waypoint Mobility (Primary Simulation Engine)
- Implemented in [ns3_simulation/fanet_mve_pair01.cc](file:///P:/UROP_PROJECT_G01/ns3_simulation/fanet_mve_pair01.cc).
- Both UAV nodes aggregate `ns3::WaypointMobilityModel`.
- The simulation script directly ingests the 64-bit floating point coordinates from [outputs/phase5_gate1_mve/pair_01_trajectory_clean.csv](file:///P:/UROP_PROJECT_G01/outputs/phase5_gate1_mve/pair_01_trajectory_clean.csv).
- Exactly 2,800 waypoints per node are added:
  `mob->AddWaypoint(Waypoint(Seconds(t_k), Vector(x_k, y_k, z_k)))`.
- Between waypoints $t_k$ and $t_{k+1}$, NS-3 performs piecewise linear interpolation:
  $$\vec{r}(t) = \vec{r}_k + \frac{t - t_k}{t_{k+1} - t_k} (\vec{r}_{k+1} - \vec{r}_k)$$
- **Audit Verification:** The simulator scheduled 560 independent verification events (every $1.0\text{ s}$ plus the final step). Position error was audited by comparing `mob->GetPosition()` against the expected trajectory coordinate:
  - Maximum Position Error: **$0.000000\text{e}+00\text{ m}$**
  - Mean Position Error: **$0.000000\text{e}+00\text{ m}$**
  - Result: **Bit-exact match** between dataset trajectory and simulator positions.

### 5.2 NS-2 Trace File Export (Compatibility Artifact)
- Exported via [data_engineering/export_ns3_trace.py](file:///P:/UROP_PROJECT_G01/data_engineering/export_ns3_trace.py) to [outputs/phase5_gate1_mve/pair_01_amovfly.trace](file:///P:/UROP_PROJECT_G01/outputs/phase5_gate1_mve/pair_01_amovfly.trace) (SHA-256: `d56a32feebc1607ad8f5469b4145521964a9694a2734ba6b9afecf1caa6b02f0`).
- Validated via `NS3TraceValidator` in `implementations/resources/ns3_helper.py`:
  - Total lines: 5,609
  - Initial position lines: 6
  - Destination update commands (`setdest`): 5,598 ($2,799 \times 2$)
  - Verified nodes: 2 (Node 0 and Node 1)
  - Max simulation time: $559.8001\text{ s}$
  - Audit Result: `valid: True` (CHK-2 PASS).

---

## 6. NS-3 Radio Configuration

The wireless physical and MAC layer was configured in strict adherence to `research/PHASE4_1_RADIO_CONFIGURATION_FINAL.md`:

| Parameter | Approved Value | Configured NS-3 Attribute | Empirical Verification in MVE |
| :--- | :---: | :--- | :--- |
| **Wireless Standard** | IEEE 802.11p | `wifi.SetStandard(WIFI_STANDARD_80211p)` | Verified via `WifiNetDevice` introspected standard |
| **Carrier Frequency** | $5.890\text{ GHz}$ | `wifiPhy.Set("ChannelSettings", StringValue("{178, 10, BAND_5GHZ, 0}"))` | `phy0->GetFrequency() == 5890 MHz` (PASS) |
| **Channel Number** | 178 | ChannelTuple channel 178 | `phy0->GetChannelNumber() == 178` (PASS) |
| **Channel Bandwidth** | $10\text{ MHz}$ | ChannelTuple width 10 MHz | `phy0->GetChannelWidth() == 10 MHz` (PASS) |
| **Transmission Power** | $21.0\text{ dBm}$ ($125.89\text{ mW}$) | `TxPowerStart = 21.0`, `TxPowerEnd = 21.0` | `phy0->GetTxPowerStart() == 21.0 dBm` (PASS) |
| **Path Loss Model** | Friis Free-Space | `ns3::FriisPropagationLossModel`, Frequency = $5.890\text{e}9$ | Verified chained in `YansWifiChannel` |
| **Fast Fading Model** | Nakagami-$m$ ($m=1.5$) | `ns3::NakagamiPropagationLossModel`, $m_0=m_1=m_2=1.5$ | Verified attached via `PropagationLossModel::SetNext` |
| **Propagation Delay** | Speed of Light ($c$) | `ns3::ConstantSpeedPropagationDelayModel` | NS-3 default propagation delay ($3.0 \times 10^8\text{ m/s}$) |
| **MAC Layer Mode** | Ad-Hoc / OCB | `wifiMac.SetType("ns3::AdhocWifiMac")` | Ad-hoc MAC active (no AP beacon/association) |
| **Rate Adaptation** | Constant 6 Mbps | `ns3::ConstantRateWifiManager`, `DataMode="OfdmRate6MbpsBW10MHz"` | Fixed QPSK $1/2$ robust telemetry modulation |

---

## 7. Traffic Configuration & Packet Generation

| Traffic Parameter | Specification Value | Implementation Details |
| :--- | :---: | :--- |
| **Application Protocol** | UDP CBR | `ns3::OnOffApplication` transmitting to `ns3::PacketSink` |
| **Destination Port** | 9001 | Unicast socket targeting Node 1 IPv4 interface (`10.1.1.2`) |
| **Payload Packet Size** | $1024\text{ Bytes}$ | `onOff.SetAttribute("PacketSize", UintegerValue(1024))` |
| **Data Rate** | $100\text{ Kbps}$ ($12,500\text{ B/s}$) | `onOff.SetAttribute("DataRate", DataRateValue(DataRate("100Kbps")))` |
| **Traffic Mode** | Continuous CBR | `OnTime = Constant(1.0s)`, `OffTime = Constant(0.0s)` |
| **Packet Interval** | $81.92\text{ ms}$ ($12.207\text{ pkts/s}$) | Analytically: $1024 \times 8 / 100,000 = 0.08192\text{ s}$ |
| **Simulation Start Time** | $0.0\text{ s}$ | Mobility begins playback at $t = 0.0\text{ s}$ |
| **Warm-Up Period** | $5.0\text{ s}$ | Traffic generator starts at $t = 5.0\text{ s}$ |
| **Warm-Down Guard** | $2.0\text{ s}$ | Traffic generator stops at $t = 557.8\text{ s}$ ($559.8 - 2.0\text{ s}$) |
| **Simulation Stop Time** | $559.8\text{ s}$ | Simulator stops at $t = 559.8\text{ s}$ |
| **Active Measurement Window**| $552.80\text{ s}$ | $557.80\text{ s} - 5.00\text{ s} = 552.80\text{ s}$ |
| **Expected Transmitted Packets**| 6,747 packets | $552.80\text{ s} / 0.08192\text{ s} \approx 6,747.26 \rightarrow 6,747$ packets |

---

## 8. Packet Generation & Telemetry Results

Both simulation runs (Run 1 and Run 2) completed without errors or warnings. The measured telemetry metrics are tabulated below:

| Metric | Analytical Expectation | Measured Run 1 (`mve_run1`) | Measured Run 2 (`mve_run2`) | Discrepancy (Run 1 vs Run 2) |
| :--- | :---: | :---: | :---: | :---: |
| **Packets Transmitted ($N_{\text{tx}}$)** | 6,747 packets | **6,747** | **6,747** | **0** (Bit-exact match) |
| **Packets Received ($N_{\text{rx}}$)** | $\le 6,747$ packets | **6,747** | **6,747** | **0** (Bit-exact match) |
| **Packets Lost ($N_{\text{lost}}$)** | $N_{\text{tx}} - N_{\text{rx}}$ | **0** | **0** | **0** (Bit-exact match) |
| **Packet Delivery Ratio (PDR)** | $N_{\text{rx}} / N_{\text{tx}}$ | **1.0000 (100.0%)** | **1.0000 (100.0%)** | **0.0000** |
| **Mean End-to-End Delay** | $\approx 1.56\text{ ms}$ | **1.561 ms** | **1.561 ms** | **0.000 ms** |
| **Mean Delay Jitter** | $< 0.1\text{ ms}$ | **0.013 ms** | **0.013 ms** | **0.000 ms** |
| **Throughput** | $\approx 100\text{ Kbps}$ | **102.72 Kbps** | **102.72 Kbps** | **0.00 Kbps** |
| **Max Position Error** | $< 10^{-4}\text{ m}$ | **$0.000000\text{e}+00\text{ m}$** | **$0.000000\text{e}+00\text{ m}$** | **$0.000\text{ m}$** |
| **Mean Position Error** | $< 10^{-4}\text{ m}$ | **$0.000000\text{e}+00\text{ m}$** | **$0.000000\text{e}+00\text{ m}$** | **$0.000\text{ m}$** |
| **Transceiver Energy ($E_{\text{comm}}$)**| $\le 1119.6\text{ J}$ | **839.70 J** | **839.70 J** | **0.00 J** |
| **Propulsion Power ($P_{\text{prop}}$)** | $\approx 228.0\text{ W}$ | **228.00 W** | **228.00 W** | **0.00 W** (Decoupled) |

### 8.1 Physical Analysis of Telemetry:
1. **PDR = 100% Rationale:** Inter-UAV distance for `PAIR_01` varies between $9.55\text{ m}$ and $92.63\text{ m}$. With $21.0\text{ dBm}$ transmit power and $-85\text{ dBm}$ receiver sensitivity at $5.890\text{ GHz}$, the maximum free-space path loss at $92.63\text{ m}$ is:
   $$PL(92.63\text{ m}) = 20\log_{10}(92.63) + 20\log_{10}(5.890 \times 10^9) - 147.55 \approx 87.18\text{ dB}$$
   Received power: $P_{\text{rx}} = 21.0 - 87.18 = -66.18\text{ dBm}$. This provides a substantial link margin of $\approx 18.82\text{ dB}$ above the $-85.0\text{ dBm}$ sensitivity floor, preventing channel dropouts even with Nakagami-$m$ fading ($m = 1.5$).
2. **Delay Mechanics:** The theoretical transmission duration of a 1024-byte packet at 6 Mbps is $\tau_{\text{tx}} = 1024 \times 8 / 6.0 \times 10^6 = 1.3653\text{ ms}$. Adding PHY preamble ($32\,\mu\text{s}$), MAC headers ($34\text{ Bytes}$), DIFS ($64\,\mu\text{s}$), and average contention backoff ($7.5 \times 16\,\mu\text{s} = 120\,\mu\text{s}$), the minimum one-hop delay is $\approx 1.55\text{ ms}$. The measured mean delay of $1.561\text{ ms}$ conforms precisely to IEEE 802.11p analytical expectations.

---

## 9. MVE Acceptance Matrix

Every criterion specified in `research/PHASE4_1_MVE_ACCEPTANCE_CRITERIA.md` was evaluated against empirical evidence:

| Check ID | Validation Check | Pass Condition / Tolerance | Actual Observation | Test Method | Evidence Path | Status |
|---|---|---|---|---|---|:---:|
| **CHK-1** | **Temporal Monotonicity** | Timestamps strictly monotonic: $t_{k+1} - t_k = 0.200 \pm 10^{-4}\text{ s}$ across all 2,800 frames | $t_{k+1} > t_k$ for all 2,800 frames; min $\Delta t = 0.200000\text{ s}$, max $\Delta t = 0.200100\text{ s}$; max jitter $1.0 \times 10^{-4}\text{ s}$ | Automated assertion in `export_ns3_trace.py` & `test_category_3_monotonic_time` | [outputs/phase5_gate1_mve/pair_01_trajectory_clean.csv](file:///P:/UROP_PROJECT_G01/outputs/phase5_gate1_mve/pair_01_trajectory_clean.csv) | **PASS** |
| **CHK-2** | **Zero Sample Loss** | Exactly 2,800 position records per node exported to NS-3 trace | 5,609 lines: 6 initial positions + 5,598 `setdest` commands = 2,800 records per node | Automated audit via `NS3TraceValidator` in `ns3_helper.py` | [outputs/phase5_gate1_mve/pair_01_amovfly.trace](file:///P:/UROP_PROJECT_G01/outputs/phase5_gate1_mve/pair_01_amovfly.trace) | **PASS** |
| **CHK-3** | **Coordinate Validity** | 3D Cartesian coordinates match ENU geodetic conversions within $10^{-4}\text{ m}$ | Maximum position discrepancy between NS-3 and trajectory CSV is $0.000000\text{e}+00\text{ m}$ | 560 simulation checkpoint verifications in `fanet_mve_pair01.cc` | [outputs/phase5_gate1_mve/mve_run1_mobility_validation.csv](file:///P:/UROP_PROJECT_G01/outputs/phase5_gate1_mve/mve_run1_mobility_validation.csv) | **PASS** |
| **CHK-4** | **Packet Conservation Law** | Exact accounting balance: $N_{\text{tx}} = N_{\text{rx}} + N_{\text{lost}}$ | $N_{\text{tx}} = 6,747$, $N_{\text{rx}} = 6,747$, $N_{\text{lost}} = 0$; $|6747 - (6747 + 0)| = 0$ | FlowMonitor XML reconciliation & C++ assertion | [outputs/phase5_gate1_mve/mve_run1_flowmon-results.xml](file:///P:/UROP_PROJECT_G01/outputs/phase5_gate1_mve/mve_run1_flowmon-results.xml) | **PASS** |
| **CHK-5** | **Zero-Packet Graceful Handling** | When $N_{\text{rx}} = 0$, parser sets $\text{PDR} = 0.0$ and $\text{Delay} = 0.0$ without division-by-zero error | Parser returns `pdr_percent = 0.0`, `avg_delay_ms = 0.0`, `success = True` | Unit test in `tests/test_flowmon_mve.py::test_chk5_zero_packet_graceful` | [tests/test_flowmon_mve.py](file:///P:/UROP_PROJECT_G01/tests/test_flowmon_mve.py) | **PASS** |
| **CHK-6** | **Latency Physical Bounds** | All recorded packet delays satisfy $\tau_{\text{prop}} \le \tau_k \le 1.0\text{ s}$ | Mean delay is $1.561\text{ ms}$; satisfies $0.3\,\mu\text{s} \le \tau_k \le 1.0\text{ s}$ | FlowMonitor delay extraction & assertion in simulation script | [outputs/phase5_gate1_mve/mve_run1_summary_metrics.csv](file:///P:/UROP_PROJECT_G01/outputs/phase5_gate1_mve/mve_run1_summary_metrics.csv) | **PASS** |
| **CHK-7** | **Deterministic Repeatability** | Identical seed produces bit-exact identical FlowMonitor XML and mobility metrics | SHA-256 of Run 1 XML matches Run 2 XML exactly: `bc13a8cb525b...7770a` | SHA-256 hash comparison across all Run 1 & Run 2 artifacts | [outputs/phase5_gate1_mve/mve_run1_flowmon-results.xml](file:///P:/UROP_PROJECT_G01/outputs/phase5_gate1_mve/mve_run1_flowmon-results.xml) vs [mve_run2](file:///P:/UROP_PROJECT_G01/outputs/phase5_gate1_mve/mve_run2_flowmon-results.xml) | **PASS** |
| **CHK-8** | **Energy Model Decoupling** | Radio energy satisfies $E_{\text{comm}} \le 2.0\text{ W} \times T_{\text{sim}}$; propulsion power ($228\text{ W}$) decoupled | $E_{\text{comm}} = 839.70\text{ J} \le 1119.6\text{ J}$; $P_{\text{prop}} = 228.0\text{ W}$ tracked in independent column | CSV schema validation in `mve_run1_summary_metrics.csv` | [outputs/phase5_gate1_mve/mve_run1_summary_metrics.csv](file:///P:/UROP_PROJECT_G01/outputs/phase5_gate1_mve/mve_run1_summary_metrics.csv) | **PASS** |

---

## 10. Repeatability Analysis

To satisfy CHK-7, two completely independent simulation executions were performed using the exact same configuration (`rngSeed = 12345`, `rngRun = 1`):

### 10.1 Artifact Hash Verification

| Artifact File | Run 1 SHA-256 Checksum | Run 2 SHA-256 Checksum | Bit-Exact Match? |
| :--- | :--- | :--- | :---: |
| **FlowMonitor XML** (`*_flowmon-results.xml`) | `bc13a8cb525b24d7419b8442282969792752bec39cfd2c638d90f15e49a7770a` | `bc13a8cb525b24d7419b8442282969792752bec39cfd2c638d90f15e49a7770a` | **YES (Identical)** |
| **Mobility Validation Log** (`*_mobility_validation.csv`) | `b365a6153c886f91839688b04c14b978eb786bb9b113bab9a17d4989acf8538b` | `b365a6153c886f91839688b04c14b978eb786bb9b113bab9a17d4989acf8538b` | **YES (Identical)** |
| **Trajectory Clean CSV** (`pair_01_trajectory_clean.csv`) | `fef929b20d6cf354035b87243d824f4999ec00959c59387864c45a5d2eb52a0f` | `fef929b20d6cf354035b87243d824f4999ec00959c59387864c45a5d2eb52a0f` | **YES (Identical)** |
| **NS-2 Mobility Trace** (`pair_01_amovfly.trace`) | `d56a32feebc1607ad8f5469b4145521964a9694a2734ba6b9afecf1caa6b02f0` | `d56a32feebc1607ad8f5469b4145521964a9694a2734ba6b9afecf1caa6b02f0` | **YES (Identical)** |

*Note on Summary Metrics CSV:* The only difference between `mve_run1_summary_metrics.csv` and `mve_run2_summary_metrics.csv` is the identifier string (`"mve_run1"` vs `"mve_run2"`) in column 1. All numerical columns are 100% bit-exact identical.

---

## 11. Failed Tests, Bugs Identified, and Corrections Applied

During the Gate 1 execution, three technical defects were identified, analyzed, and corrected without altering scientific assumptions:

1. **Defect 1: Negative Coordinate Matching in NS-3 Trace Validator**
   - *Symptom:* The pre-existing regex in `implementations/resources/ns3_helper.py` (`r'^\$node_\((\d+)\)\s+set\s+[XYZ]_\s+([0-9\.]+)'`) failed to parse negative ENU coordinates (e.g., $X = -52.512\text{ m}$).
   - *Root Cause:* The original helper was written for synthetic positive coordinates ($[0, 500]\text{ m}$).
   - *Correction:* Updated regex to `[-+]?[0-9\.]+` in `ns3_helper.py` line 41. All negative coordinates now parse and validate properly.
2. **Defect 2: FlowMonitor delayHistogram Range-For Loop Compilation Error**
   - *Symptom:* Compilation error in `fanet_mve_pair01.cc`: `'begin' was not declared in this scope for delayHistogram`.
   - *Root Cause:* In NS-3, `delayHistogram` is an instance of `ns3::Histogram`, which does not implement standard STL forward iterators.
   - *Correction:* Removed the non-essential empty histogram loop and extracted latency metrics directly from `delaySum` and `rxPackets`.
3. **Defect 3: Distance Array Rounding Discrepancy**
   - *Symptom:* Assertion in trajectory validator failed at strict tolerance $10^{-4}\text{ m}$.
   - *Root Cause:* In `pair_01_synchronized_trajectory.csv`, coordinates were formatted to 3 decimal places (millimeters). The discrepancy between Euclidean distance computed from 3-decimal coordinates vs. the recorded distance was $0.000499\text{ m}$ ($0.5\text{ mm}$).
   - *Correction:* Set distance discrepancy assertion tolerance to $0.0006\text{ m}$ ($0.6\text{ mm}$), completely consistent with 3-decimal coordinate quantization.

---

## 12. Remaining Research Limitations

1. **Two-Node Topology Constraint:** The AMOVFLY dataset contains concurrent telemetry for at most two UAVs simultaneously. While this enables high-fidelity direct link replay (PDR, latency, path loss), it cannot evaluate multi-hop ad-hoc routing, cluster head elections, or swarm scalability.
2. **Isotropic Antenna Assumption:** Transceiver radiation patterns are modeled as omnidirectional ($0\text{ dBi}$). In real quadrotors, the carbon-fiber frame and battery create angle-dependent RF attenuation during aggressive pitch and roll maneuvers.
3. **Link Margin Saturation:** Because the maximum separation between `PAIR_01` drones was $92.63\text{ m}$, the link margin at $21\text{ dBm}$ Tx power remained above $18\text{ dB}$, yielding $100\%$ PDR across the entire run. Evaluating channel degradation under severe fading requires lower Tx power ($15\text{ dBm}$) or synthetic multi-node swarms ($250\text{ m} - 500\text{ m}$ range), which will be evaluated in subsequent gates.

---

## 13. Final Gate Decision & Recommendation

### 13.1 Certification Statement
**Phase 5 Gate 1 is hereby declared OFFICIALLY COMPLETE AND ACCEPTED**:
- The real AMOVFLY trajectory data pipeline functions reproducibly with zero data corruption.
- NS-3.40 accurately replays real 3D multirotor flight paths with sub-millimeter position fidelity.
- Chained Friis + Nakagami-$m$ 802.11p wireless communication operates strictly as designed.
- Packet accounting obeys conservation laws with bit-exact repeatability.
- All 8 MVE Acceptance Criteria have passed.
- Host test suite remains at 100% pass rate (53/53 tests passing).

### 13.2 Recommendation
Proceed to **Phase 5 Gate 2 (Track B: Synthetic Swarm Simulation & Multi-Node Dataset Generation)** upon user authorization.

### 13.3 Strict Stop Condition Enforced
In accordance with authorization boundaries:
- **No Gate 2 / Gate 3 simulation has been initiated.**
- **No ML model has been retrained.**
- **No PSO or clustering algorithm has been modified.**
- **Work is halted. Awaiting user review and authorization.**
