# PHASE 4 — Experimental Design: Tracks, Scenarios, Radio Models & Baselines

**Project:** *"An Efficient QoS-Aware Hybrid PSO–ML Framework for Adaptive Cluster Head Selection in Flying Ad-Hoc Networks (FANETs)"*  
**Document ID:** `PHASE4_EXPERIMENTAL_DESIGN.md`  
**Phase:** 4 — Research, Feasibility & Experimental Design  
**Status:** **RESEARCH & DESIGN ONLY — ZERO CODE MODIFICATIONS**

---

## 1. Executive Summary & Dual-Track Strategy

To achieve scientific rigor, this experimental design establishes two strictly decoupled experimental tracks:
1. **Track A (Real Flight Mobility — AMOVFLY Replay):** Strictly 2 UAVs per test. Validates packet-level wireless behavior driven by real flight maneuvers, high accelerations ($\le 32.4\text{ m/s}^2$), and line-of-sight distance dynamics ($2\text{ m} - 95\text{ m}$). It evaluates point-to-point and peer-to-peer ad-hoc link QoS under physical UAV flight telemetry.
2. **Track B (Large-Scale Synthetic FANET):** Scaled to 20, 30, 50, 100 nodes in a $1000\text{ m} \times 1000\text{ m} \times 300\text{ m}$ 3D airspace. Explicitly designated as `SIMULATED / SYNTHETIC`. Evaluates multi-cluster partitioning, CH election, MAC contention, and network-wide QoS scaling.

### Scientific Integrity Rule:
**Under no circumstances will the two AMOVFLY drones be duplicated, mirrored, or spatially cloned to simulate a 50-node swarm.** Track A and Track B evidence must remain distinct.

---

## 2. Radio & Traffic Model Specifications

Parameter selections are grounded in standard FANET literature (IEEE 802.11a/p) rather than chosen arbitrarily to flatter our proposed scheme.

```
+----------------------------------------------------------------------------------------------------+
|                                    RADIO & TRAFFIC PARAMETER ARCHITECTURE                          |
+----------------------------------------------------------------------------------------------------+

  Layer 1: Physical (PHY) & Wireless Channel
  -----------------------------------------
  - Wireless Standard: IEEE 802.11a (OFDM) in 5.9 GHz ITS / DSRC Band (FANET Dedicated Spectrum)
  - Channel Bandwidth: 10 MHz (robust ad-hoc mode) / 20 MHz (high capacity)
  - Base Transmit Power (P_tx): 21.0 dBm (125.89 mW) [Sensitivity Sweep: 15.0 to 24.0 dBm]
  - Receiver Sensitivity: -85.0 dBm
  - Antenna Model: Isotropic, Unity Gain (0 dBi), Omnidirectional
  - Propagation Loss: Friis Free Space Path Loss Model (A2A clear LOS) combined with
                      Nakagami-m Fading Model (m = 1.0 Rayleigh to m = 3.0 Rician)
  - Propagation Delay: Constant Speed of Light (c = 3.0 x 10^8 m/s)

  Layer 2: Medium Access Control (MAC)
  ------------------------------------
  - MAC Protocol: IEEE 802.11 Ad-Hoc DCF (CSMA/CA with ACK)
  - Data Rate Manager: ConstantRateWifiManager ("OfdmRate6Mbps" basic rate)
  - RTS/CTS Handshake: Disabled (Disabled for low-latency ad-hoc, enabled in sensitivity sweep)

  Layer 3: Network & Transport Layer
  ----------------------------------
  - Network Layer Stack: IPv4 (`10.1.1.0/24`)
  - Ad-Hoc Routing Protocol: AODV (Ad-Hoc On-Demand Distance Vector)
  - Transport Layer: UDP (User Datagram Protocol) - standard for real-time telemetry

  Layer 4: Application & Traffic Model
  -----------------------------------
  - Traffic Generator: OnOffApplication / Constant Bit Rate (CBR)
  - Packet Payload Size: 1024 Bytes (Sensitivity Sweep: 256, 512, 1024 Bytes)
  - Transmission Rate: 100 Kbps per node (Sensitivity Sweep: 50, 100, 200, 500 Kbps)
  - Traffic Flow Direction: Member Nodes -> Elected Cluster Heads (Telemetry Ingestion)
+----------------------------------------------------------------------------------------------------+
```

### Justification of Radio Parameters:
1. **5.9 GHz Carrier Frequency:** Chosen because 5.9 GHz is the internationally allocated band for Intelligent Transportation Systems and UAV-to-everything (V2X/U2X) ad-hoc networking, avoiding severe 2.4 GHz ISM consumer WiFi interference.
2. **21 dBm Transmit Power:** Corresponds to standard off-the-shelf micro-transceiver limits (such as Digi XBee-PRO or Doodle Labs UAV radios) capable of reliable transmission over $150 - 300\text{ m}$.
3. **Nakagami-m Fading:** Multirotor propeller rotation causes periodic signal scattering and shadowing; Nakagami-m with $m \in [1.0, 3.0]$ models this mixed LOS/multipath environment far more accurately than simplistic free-space formulas.

---

## 3. Four Concrete Experimental Scenarios

| Scenario Dimension | Scenario 1: Low-Mobility Area Surveillance | Scenario 2: High-Speed Search & Rescue | Scenario 3: Expanding Perimeter Patrol | Scenario 4: Real AMOVFLY Flight Validation |
|---|---|---|---|---|
| **Track Designation** | **Track B (Synthetic)** | **Track B (Synthetic)** | **Track B (Synthetic)** | **Track A (Real Flight Replay)** |
| **Node Count ($N$)** | $30\text{ UAVs}$ | $50\text{ UAVs}$ | $50\text{ UAVs}$ | **Exactly 2 UAVs** |
| **Operational Area** | $500\text{ m} \times 500\text{ m}$ | $1000\text{ m} \times 1000\text{ m}$ | $1500\text{ m} \times 1500\text{ m}$ | Coordinate span of real flight |
| **Altitude Envelope** | $50\text{ m} - 100\text{ m}$ | $30\text{ m} - 250\text{ m}$ | $50\text{ m} - 300\text{ m}$ | Real Altitude ($1.5\text{ m} - 45.0\text{ m}$) |
| **Speed Range ($v$)** | $2.0 - 8.0\text{ m/s}$ (Hover / Slow) | $15.0 - 35.0\text{ m/s}$ (High Agile)| $10.0 - 25.0\text{ m/s}$ (Accelerating)| Real Speeds ($0.04 - 12.70\text{ m/s}$) |
| **Max Acceleration** | $2.0\text{ m/s}^2$ | $8.0\text{ m/s}^2$ | $5.0\text{ m/s}^2$ | Real Accel ($\le 32.4\text{ m/s}^2$) |
| **Mobility Model** | Gauss-Markov 3D ($\alpha = 0.85$) | Gauss-Markov 3D ($\alpha = 0.60$) | Random Waypoint 3D (Dynamic) | **Real Replay (`PAIR_01` & `PAIR_02`)** |
| **Traffic Load** | $50\text{ Kbps}$ per node | $100\text{ Kbps}$ per node | $150\text{ Kbps}$ per node | $100\text{ Kbps}$ CBR between Pair |
| **Sim Duration ($T_{\text{sim}}$)**| $60.0\text{ s}$ | $60.0\text{ s}$ | $60.0\text{ s}$ | **$559.8\text{ s}$ (`PAIR_01`) / $527.4\text{ s}$ (`PAIR_02`)** |
| **Number of Seeds** | 10 Independent Seeds | 10 Independent Seeds | 10 Independent Seeds | Deterministic Flight Data (10 RNG Seeds for Channel) |
| **Primary Variable** | Low-drift link stability | High-velocity link churn | Boundary disconnection rate | Accelerometer-driven link fading |

---

## 4. Fair Baseline Methods Selection

To eliminate the scientific deficiency of formula-based comparisons, six genuine baseline clustering architectures must be implemented and executed under **100% identical topologies, radio parameters, and random seeds**:

```
+----------------------------------------------------------------------------------------------------+
|                                    BASELINE BENCHMARKING TAXONOMY                                  |
+----------------------------------------------------------------------------------------------------+

  1. Random CH Selection (Baseline 0 - Lower Bound)
     - Randomly elects K nodes as Cluster Heads at each clustering interval.
     - Establishes the absolute lower performance bound; verifies that any clustering strategy is
       better than uncoordinated random assignment.

  2. Highest Energy First (HEC - Energy-Centric Baseline)
     - Elects nodes with the highest residual battery ratio (E_res) as CHs.
     - Common literature standard (analogous to LEACH adaptations for ad-hoc networks).
     - Limitation: Completely ignores 3D spatial velocity and link expiration, causing early link breaks.

  3. Mobility-Based Clustering (MOBIC / Lowest Relative Mobility)
     - Elects nodes that have the lowest average relative speed to their 1-hop neighbors.
     - Well-established peer-reviewed FANET baseline.
     - Limitation: Optimizes for kinematic stability but ignores residual battery and network load.

  4. Standard Heuristic PSO (PSO-Without-ML Baseline)
     - Executes Adaptive PSO using only the 4-factor heuristic fitness (Energy, Distance, Kinematic LET,
       Speed Variance) without any ML prediction inputs.
     - Ablation Role: Directly isolates the value added by the ML QoS predictor.

  5. Pure ML Clustering (ML-Without-PSO Baseline)
     - Evaluates candidate CHs purely using the trained XGBoost/SVR models, electing the Top-K highest
       predicted QoS nodes without particle swarm optimization.
     - Ablation Role: Directly isolates the value added by PSO metaheuristic search.

  6. Proposed Hybrid Adaptive PSO-ML Framework
     - Combines offline XGBoost/SVR QoS predictions with Adaptive PSO and dynamic re-clustering triggers.
+----------------------------------------------------------------------------------------------------+
```

### Rigorous Fairness Conditions:
1. **Identical Trajectory Traces:** All six schemes run on the exact same `.trace` files for each seed.
2. **Identical Channel Noise:** All schemes experience the same pseudo-random channel fading realization (`RngSeedManager`).
3. **Identical Packet Load:** All schemes transmit identical 1024-byte UDP packets at identical rates.
4. **Zero Lookahead Cheating:** No algorithm receives future trajectory coordinates ahead of real time.

---

## 5. Statistical Rigor & Hypothesis Testing Protocol

To ensure publication standards for IEEE/ACM venues:

### 5.1 Sample Size & Replications
- Each synthetic scenario is evaluated across $N_{\text{runs}} = 10$ independent simulation seeds.
- For each metric $X$ (PDR, Delay, Throughput, Energy), report:
  $$\bar{X} \pm t_{\alpha/2, \nu} \cdot \frac{s}{\sqrt{N_{\text{runs}}}}$$
  where $t_{0.025, 9} = 2.262$ provides the **$95\%$ Confidence Interval** under Student's $t$-distribution.

### 5.2 Formal Hypothesis Testing
- **Null Hypothesis ($H_0$):** The proposed Hybrid PSO-ML framework yields no statistically significant difference in mean PDR compared to Baseline $B$:
  $$H_0: \mu_{\text{PDR, Proposed}} - \mu_{\text{PDR}, B} = 0$$
- **Alternative Hypothesis ($H_1$):**
  $$H_1: \mu_{\text{PDR, Proposed}} - \mu_{\text{PDR}, B} > 0$$
- **Statistical Test:** **Paired Student’s t-test** (for normally distributed differences via Shapiro-Wilk test) or **Wilcoxon Signed-Rank Test** (for non-parametric distributions).
- **Significance Level:** $\alpha = 0.01$ ($p < 0.01$ required to reject $H_0$).

### 5.3 Effect Size Quantification
Report **Cohen’s $d$** to quantify practical scientific importance beyond mere $p$-values:
$$d = \frac{\bar{X}_1 - \bar{X}_2}{s_{\text{pooled}}}$$
where $d > 0.8$ denotes a substantial, publication-grade effect size.

---

## 6. Summary & Preservation Statement

- **Design Approved for Implementation in Phase 5:** Tracks A and B, the 4 scenarios, the 802.11a/p radio parameters, and the 6 baseline architectures form the complete specification for simulator-driven execution.
- **Preservation:** No simulation code or benchmark scripts have been modified during Phase 4.
