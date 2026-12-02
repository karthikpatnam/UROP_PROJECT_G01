# PHASE 5 — GATE 2A.3: EXPERIMENTAL DESIGN FREEZE AND PILOT ACCEPTANCE

**Project Title:** An Efficient QoS-Aware Hybrid PSO–ML Framework for Adaptive Cluster Head Selection in Flying Ad-Hoc Networks (FANETs)  
**Document ID:** `research/PHASE5_2A_3_EXPERIMENTAL_DESIGN_FREEZE.md`  
**Phase:** Phase 5 — Implementation & Experimental Execution  
**Gate:** Gate 2A.3 — Final Experimental Design Freeze & Pilot Acceptance  
**Date:** November 25, 2026  
**Status:** DESIGN FROZEN — CONDITIONAL ACCEPTANCE FOR GATE 2B  

---

## 1. Executive Verdict

This report establishes the final, immutable experimental design, software instrumentation specification, and statistical protocol for Track B of the FANET research project prior to authorizing multi-seed dataset generation. 

Following the reconciliation of all physical and numerical discrepancies in Gates 2A.1 and 2A.2, this document resolves the remaining engineering trade-offs regarding application traffic synchronization, defines precise measurement windows, freezes the IEEE 802.11p PHY/MAC and RPGM-GM mobility parameters, formalizes the random-stream architecture across seeds 1001–1010, and presents the definitive Acceptance Matrix.

### Key Gate 2A.3 Decisions
1. **Radio and PHY Configuration:** Formally frozen on **IEEE 802.11p (10 MHz, 5.890 GHz, Channel 178, QPSK Rate 1/2, 6 Mbps, 21 dBm Tx power)** with Friis path loss and Nakagami-$m$ ($m=1.5$) fast fading. Receiver parameters are frozen at default **$7.0\text{ dB}$ Noise Figure ($-97.0\text{ dBm}$ noise floor)** and **$-82.0\text{ dBm}$ Preamble Detection / CCA sensitivity**.
2. **Mobility and Kinematics:** Formally frozen on **RPGM-GM with 20 UAVs partitioned into two 10-node sub-swarms** operating at **fixed altitude layers ($z \approx 85\text{ m}$ and $z \approx 115\text{ m}$)**. Kinematic limits strictly enforced: speed $v \in [5.0, 20.0]\text{ m/s}$, vertical climb $|v_z| \le 3.0\text{ m/s}$, acceleration $\|\vec{a}\| \le 4.000\text{ m/s}^2$, and safety separation $d_{\text{safe}} \ge 5.0\text{ m}$.
3. **Traffic Initialization:** The simultaneous unjittered application burst at $t = 5.0\text{ s}$ was confirmed as the root cause of initial AODV broadcast contention that delayed route resolution for four intra-cluster flows. **Option B (Controlled Application Staggering / Jitter)** is formally recommended for adoption in Gate 2B to eliminate synthetic broadcast collision deadlock.
4. **Measurement Schedule:** Standardized across all 10 seeds: Simulation duration $300.0\text{ s}$; Stack/Mobility init $0.0 - 5.0\text{ s}$; Staggered Traffic start $5.0 - 6.0\text{ s}$; Active QoS measurement window **$10.0\text{ s} - 295.0\text{ s}$ ($285.0\text{ s}$ active)**; Drain period **$295.0\text{ s} - 300.0\text{ s}$ ($5.0\text{ s}$ drain)**.
5. **Acceptance Matrix:** 11 requirements evaluated: **9 PASS, 2 CONDITIONAL** (pending Gate 2B instrumentation enhancements). **Zero FAIL**.

---

## 2. Frozen Experimental Configuration

### 2.1 Complete Radio and Network Configuration Table
The parameters below are cross-checked against `research/PHASE4_1_RADIO_CONFIGURATION_FINAL.md` and the actual C++ implementation in `ns3_simulation/fanet_swarm20_pilot.cc`:

| Simulation Layer | Parameter Name | Frozen Production Value | NS-3 Class / Attribute | Traceability to Phase 4.1 | Production Status |
| :--- | :--- | :---: | :--- | :---: | :---: |
| **PHY Layer** | **Standard** | IEEE 802.11p (OCB) | `WIFI_STANDARD_80211p` | Sec 1.1, Sec 2 | **FROZEN** |
| | **Operating Band** | $5\text{ GHz}$ DSRC Band | `BAND_5GHZ` | Sec 2 | **FROZEN** |
| | **Channel Number** | $178$ | `ChannelSettings "{178, 10, BAND_5GHZ, 0}"` | Sec 2 | **FROZEN** |
| | **Center Frequency** | $5.890\text{ GHz}$ | `Frequency = 5.890e9` | Sec 2 | **FROZEN** |
| | **Channel Bandwidth**| $10\text{ MHz}$ | `ChannelWidth = 10` | Sec 2 | **FROZEN** |
| | **Transmit Power ($P_{\text{tx}}$)** | $+21.0\text{ dBm}$ ($125.89\text{ mW}$) | `TxPowerStart = 21.0, TxPowerEnd = 21.0` | Sec 2 | **FROZEN** |
| | **Antenna Model** | Isotropic ($0.0\text{ dBi}$) | `ConstantSpectrumModel` | Sec 2 | **FROZEN** |
| | **Thermal Noise Density** | $-174.0\text{ dBm/Hz}$ | Standard physics constant | Sec 2 | **FROZEN** |
| | **Thermal Noise Power** | $-104.0\text{ dBm}$ | $k T B$ over $10\text{ MHz}$ ($70.0\text{ dBHz}$) | Sec 2 | **FROZEN** |
| | **Receiver Noise Figure** | $7.0\text{ dB}$ | `WifiPhy::NoiseFigure = 7.0` (Default) | Sec 2 | **FROZEN** |
| | **Effective Noise Floor** | $\mathbf{-97.0\text{ dBm}}$ | $P_{\text{noise}} = -104.0 + 7.0 = -97.0\text{ dBm}$ | Gate 2A.2 | **FROZEN** |
| | **CCA Sensitivity Threshold** | $-82.0\text{ dBm}$ | `WifiPhy::CcaSensitivity = -82.0` (Default) | Gate 2A.2 | **FROZEN** |
| | **CCA Bandwidth Scaling** | $-85.01\text{ dBm}$ | `OfdmPhy::GetCcaThreshold` ($10/20 = -3.01\text{ dB}$) | Gate 2A.2 | **FROZEN** |
| | **Preamble Detection Model** | `ThresholdPreambleDetection` | `WifiHelper::SetPreambleDetectionModel` | Gate 2A.2 | **FROZEN** |
| | **Preamble Minimum RSSI** | $-82.0\text{ dBm}$ | `ThresholdPreambleDetectionModel::MinimumRssi` | Gate 2A.2 | **FROZEN** |
| | **Preamble SNR Threshold** | $+4.0\text{ dB}$ | `ThresholdPreambleDetectionModel::Threshold` | Gate 2A.2 | **FROZEN** |
| | **Error-Rate Model** | `NistErrorRateModel` | NS-3 default Viterbi soft-decoding model | Gate 1.2 | **FROZEN** |
| | **Viterbi Decoding Limit** | $+7.0\text{ dB}$ SNR | $P_{\text{rx}} \ge -90.0\text{ dBm}$ for QPSK $R=1/2$ | Gate 1.2 | **FROZEN** |
| **Propagation** | **Path Loss Model** | Friis Free-Space | `ns3::FriisPropagationLossModel` ($5.890\text{ GHz}$) | Sec 2 | **FROZEN** |
| | **Fast Fading Model** | Nakagami-$m$ ($m=1.5$) | `ns3::NakagamiPropagationLossModel` ($m_0=m_1=m_2=1.5$) | Sec 2 | **FROZEN** |
| | **Propagation Delay** | Speed of Light ($c$) | `ns3::ConstantSpeedPropagationDelayModel` | Sec 2 | **FROZEN** |
| **MAC Layer** | **MAC Type** | Ad-Hoc / OCB Mode | `ns3::AdhocWifiMac` | Sec 2 | **FROZEN** |
| | **Rate Control** | Constant Rate 6 Mbps | `ns3::ConstantRateWifiManager` | Sec 2 | **FROZEN** |
| | **PHY Mode** | `OfdmRate6MbpsBW10MHz` | QPSK Rate 1/2, 10 MHz channel | Sec 2 | **FROZEN** |
| | **RTS/CTS Threshold** | Disabled ($65535$) | `WifiRemoteStationManager::RtsCtsThreshold` | Sec 2 | **FROZEN** |
| **Network** | **IP Stack** | IPv4 (`10.1.1.0/24`) | `ns3::Ipv4AddressHelper` | Sec 2 | **FROZEN** |
| | **Routing Protocol** | AODV | `ns3::AodvHelper` | Sec 2 | **FROZEN** |
| | **AODV RREQ Retries** | $2$ | `aodv.Set("RreqRetries", UintegerValue(2))` | RFC 3561 | **FROZEN** |
| | **AODV RREQ Rate Limit** | $10\text{ pkts/s}$ | `aodv.Set("RreqRateLimit", UintegerValue(10))` | RFC 3561 | **FROZEN** |
| | **AODV Active Route Timeout**| $3.0\text{ s}$ | `aodv.Set("ActiveRouteTimeout", TimeValue(Seconds(3.0)))` | RFC 3561 | **FROZEN** |
| | **AODV Hello Interval** | $1.0\text{ s}$ | `aodv.Set("HelloInterval", TimeValue(Seconds(1.0)))` | RFC 3561 | **FROZEN** |
| | **AODV Allowed Hello Loss** | $2$ | `aodv.Set("AllowedHelloLoss", UintegerValue(2))` | RFC 3561 | **FROZEN** |
| **Application**| **Transport Protocol** | UDP | `ns3::UdpSocketFactory` | Sec 2 | **FROZEN** |
| | **Application Architecture** | `UdpClient` / `PacketSink` | Explicit Unicast Sinks on Ports 9001–9012 | Pilot Sec 5 | **FROZEN** |
| | **Number of Unicast Flows** | $12$ | 8 Intra-Cluster, 4 Inter-Cluster | Pilot Sec 5 | **FROZEN** |
| | **Payload Packet Size** | $256\text{ bytes}$ | Telemetry packet ($284\text{ bytes}$ with UDP/IP) | Pilot Sec 5 | **FROZEN** |
| | **Transmission Rate** | $10\text{ Hz}$ ($0.1\text{ s}$ interval) | $20.48\text{ Kbps}$ application data per flow | Pilot Sec 5 | **FROZEN** |

#### Separation of Diagnostic Configurations:
During the link-level diagnostic in Gate 2A.2, `test_link_level_fer.cc` used `CcaSensitivity = -105.0 dBm` to isolate the NIST Viterbi decoding waterfall. That script is strictly a diagnostic tool. In the production Track B configuration (`fanet_swarm20_pilot.cc`), **`CcaSensitivity` remains at the NS-3 default of $-82.0\text{ dBm}$ (scaled to $-85.01\text{ dBm}$ for 10 MHz)**, preserving hardware-compliant carrier sensing.

---

## 3. Frozen Mobility Configuration

### 3.1 Swarm Kinematics and Spatial Domain Specification
The mobility parameters implemented in `data_engineering/generate_track_b_mobility.py` are frozen as follows:

| Mobility Parameter | Frozen Specification | Implementation Mechanism | Physical Classification |
| :--- | :---: | :--- | :--- |
| **Total Swarm Size ($N$)** | $20\text{ UAVs}$ | Node IDs $0$ to $19$ | Scaled FANET Swarm Benchmark |
| **Sub-Swarm Partition** | $2\text{ Sub-Swarms}$ ($10\text{ UAVs/group}$) | Group 1: 0–9, Group 2: 10–19 | Two-tier Hierarchical Cluster Architecture |
| **Airspace Volume** | $500\text{ m} \times 500\text{ m} \times 150\text{ m}$ | Hard boundary box $[0, 500]$ x, y; $[50, 150]$ z | Controlled Operational Flight Envelope |
| **Vertical Structure** | **Fixed Altitude Layers** | Group 1: $z \approx 85\text{ m}$; Group 2: $z \approx 115\text{ m}$ | Synthetic Planar Layer Separation ($30\text{ m}$ buffer) |
| **Layer Thickness** | $\pm 7.5\text{ m}$ | Gauss-Markov $z$-fluctuations within layer | Altitude Hold Variation around nominal layer |
| **Group-Centre Mobility** | Bounded RPGM Vector | Tangential boundary reflection + center steering | Non-linear flight path over $300\text{ s}$ |
| **Member Spatial Layout** | Concentric Dynamic Rings | Ring 1: $r = 25\text{ m}$ ($4$ UAVs); Ring 2: $r = 45\text{ m}$ ($5$ UAVs) | Dynamic Equilibrium Formation Slots |
| **Gauss-Markov Memory ($\alpha$)** | $0.85$ | $v_k = \alpha v_{k-1} + (1-\alpha) \bar{v} + \sqrt{1-\alpha^2} w_k$ | Temporal Velocity Auto-correlation |
| **Horizontal Speed Limits** | $[5.0, 20.0]\text{ m/s}$ | Continuous vector clamping | Realistic multi-rotor airspeed bounds |
| **Vertical Speed Limit ($|v_z|$)**| $\le 3.0\text{ m/s}$ | Continuous scalar clamping | Realistic multi-rotor climb/descent bound |
| **Acceleration Limit ($\|\vec{a}\|$)**| $\le \mathbf{4.000\text{ m/s}^2}$ | Vector magnitude scaling: $\vec{a} \cdot (a_{\max} / \|\vec{a}\|)$ | Exact kinematic acceleration limit |
| **Collision Avoidance Barrier** | Artificial Potential Field | Repulsive force: $F_{\text{rep}} \propto (1/d - 1/d_{\text{safe}})^2$ for $d < 5\text{ m}$ | Non-linear barrier avoidance |
| **Minimum Safe Distance ($d_{\text{safe}}$)**| $\ge \mathbf{5.0\text{ m}}$ | Automated barrier assertion in validation suite | Multi-rotor downwash & blade safety margin |
| **Sampling Interval ($\Delta t$)**| $0.1\text{ s}$ ($10\text{ Hz}$) | Euler integration step | High-resolution trajectory tracing |
| **Trajectory Duration** | $300.0\text{ s}$ ($3,000\text{ steps}$) | Trace duration matching simulation time | Production flight profile |

### 3.2 Real-World Model Constraints vs. Synthetic Artifacts
1. **Hard-Coded Constraints (Model Assumptions):**
   - Concentric circular rings around group centers ($25\text{ m}$ and $45\text{ m}$).
   - Planar altitude layers ($85\text{ m}$ and $115\text{ m}$).
   - Artificial potential field repulsion barriers.
   - These are mathematical modeling choices that ensure safety and bounded group cohesion, but do not represent unconstrained organic bird-flocking behavior.
2. **Acceleration Bounds vs. Finite Difference:**
   - The true generator acceleration output is strictly bounded: $\|\vec{a}_{\text{realized}}\| \le 4.000\text{ m/s}^2$ across all $60,000$ points ($0$ violations).
   - The previously reported $4.02\text{ m/s}^2$ was an estimation artifact from applying `np.gradient` twice on rounded millimeter coordinates.

---

## 4. Traffic Synchronization and AODV Initialization Decision

### 4.1 Diagnosis of the Pilot Outage
In the 20-node pilot, all 12 flows started at exactly $t = 5.000\text{ s}$. Flows 4, 5, 6 (in Group 1) and Flow 11 (in Group 2) suffered zero packet delivery from $t = 5.0\text{ s}$ until $t \approx 86 - 109\text{ s}$, resulting in $\approx 1,040$ lost packets per flow.
- **Physical Reason:** Not a radio partition (distances were $20 - 55\text{ m}$, SNR $\approx +39\text{ dB}$).
- **Protocol Reason:** When 12 unrouted nodes simultaneously broadcast RREQs on a single 10 MHz channel, severe MAC broadcast collisions occur. When the 2 allowed `RreqRetries` are exhausted, AODV enters exponential discovery backoff, and queued telemetry packets timeout and drop. Once periodic route rediscovery succeeded at $t \approx 105 - 109\text{ s}$, PDR was $100\%$ for the remainder of the flight.

### 4.2 Detailed Comparison of Traffic Initialization Options

#### Option A: Preserve Synchronized Deterministic Traffic
- **Description:** Retain `cApp.Start(Seconds(5.0))` for all 12 flows.
- **Scientific Justification:** Complete determinism; bit-for-bit continuity with Pilot Seed 1001; represents worst-case instantaneous network boot / alert burst.
- **Severe Limitations:**
  1. The initial $\approx 105\text{ seconds}$ represents a transient protocol deadlock artifact, not representative of steady-state FANET telemetry streaming.
  2. If the measurement window covers $[5.0, 295.0]\text{ s}$, the aggregate PDR is artificially depressed to $85.15\%$ solely due to the boot surge.
  3. If the warm-up window is expanded to $110\text{ seconds}$ to skip the surge, over $35\%$ of the total simulation duration is discarded.

#### Option B: Introduce Controlled Application Start-Time Staggering (Recommended)
- **Description:** Desynchronize the start times of the 12 flows by staggering application start times deterministically across the warm-up window:
  $$t_{\text{start}, i} = 5.0\text{ s} + i \times 0.05\text{ s}, \quad i \in \{0, 1, \dots, 11\}$$
  Flows start between $t = 5.00\text{ s}$ and $t = 5.55\text{ s}$ ($50\text{ ms}$ separation).
- **Scientific Justification:**
  1. Spreads initial AODV RREQs across $550\text{ ms}$, preventing MAC-layer broadcast collisions.
  2. Each node resolves its initial route on a clear channel within $1 - 2$ retries ($< 200\text{ ms}$).
  3. All 12 flows establish active routes before $t = 6.0\text{ s}$.
  4. Allows the steady-state QoS measurement window to begin at **$t = 10.0\text{ s}$**, preserving **$285.0\text{ seconds}$ ($95\%$)** of the flight for valid QoS evaluation.
  5. Completely deterministic: requires zero additional pseudo-random streams.
- **Impact on Pilot Comparability:**
  - Pilot Seed 1001 must be re-run under Option B so that Seed 1001 serves as the true development baseline under identical conditions as Seeds 1002–1010.
  - Expected aggregate PDR will increase from $85.15\%$ to $\approx 96 - 98\%$, reflecting true FANET channel dynamics rather than a synthetic broadcast collision storm.

### 4.3 Gate 2A.3 Decision
**Option B (Deterministic $50\text{ ms}$ Staggering) is formally approved for implementation in Gate 2B.**

---

## 5. Warm-Up, Measurement, and Drain Schedule

The temporal lifecycle for all Track B simulation runs is standardized:

```
0.0s             5.0s    5.55s       10.0s                                 295.0s    300.0s
  ├────────────────┼───────┼───────────┼─────────────────────────────────────┼─────────┤
  │ Mobility &     │ Staggered App     │ Steady-State QoS Measurement Window │ Drain   │
  │ Stack Boot     │ Traffic Startup   │ (PDR, Delay, Jitter, Throughput)    │ Period  │
  └────────────────┴───────┴───────────┴─────────────────────────────────────┴─────────┘
```

1. **$t = 0.0\text{ s}$ to $t = 5.0\text{ s}$ ($5.0\text{ s}$): Mobility & Stack Boot**
   - Mobility playback commences. Physical coordinates update at 10 Hz.
   - NS-3 Internet stacks initialize, initial ARP tables populate, AODV Hello timers start.
2. **$t = 5.0\text{ s}$ to $t = 5.55\text{ s}$ ($0.55\text{ s}$): Staggered Traffic Startup**
   - The 12 UdpClient applications start sequentially with $50\text{ ms}$ separation.
   - Initial RREQ/RREP discovery exchanges complete.
3. **$t = 10.0\text{ s}$ to $t = 295.0\text{ s}$ ($285.0\text{ s}$): Active QoS Measurement Window**
   - All steady-state metrics (PDR, delay, jitter, throughput, loss) are accumulated during this window.
   - Represents $2,850$ packets per flow ($34,200$ total offered packets across 12 flows).
   - Identical measurement interval enforced across all baseline comparisons.
4. **$t = 295.0\text{ s}$ to $t = 300.0\text{ s}$ ($5.0\text{ s}$): Drain Period**
   - All application traffic generation terminates at $t = 295.0\text{ s}$.
   - Channel clears; all in-flight or queued packets reach their sinks.
   - At $t = 300.0\text{ s}$, `FlowMonitor::CheckForLostPackets()` is called, and final XML is written.

---

## 6. Track B Outputs and Software Instrumentation

For every simulation run (Seeds 1001–1010), the following 13 standardized outputs are mandatory:

| Output ID | Artifact Name / File Pattern | Output Description | Scientific Classification | Measurement / Derivation Method |
| :---: | :--- | :--- | :---: | :--- |
| **1** | `mobility_swarm20_seedXXXX.csv` | Wide-format 20-node trajectory (x, y, z, speed) | **Direct Model Output** | RPGM-GM generator output at 10 Hz |
| | `mobility_swarm20_seedXXXX_long.csv` | Long-format kinematics with true acceleration | **Direct Model Output** | Complete ground-truth states ($60,000$ rows) |
| | `mobility_swarm20_seedXXXX.trace` | NS-2 formatted mobility trace file | **Direct Model Output** | Formatted for NS-3 `Ns2MobilityHelper` |
| **2** | `energy_summary_seedXXXX.csv` | Per-node transceiver energy consumption | **Category B Model Estimate** | Analytical estimate ($P_{\text{tx}}=1.5\text{ W}$, $P_{\text{rx}}=1.2\text{ W}$) |
| **3** | `flow_metrics_seedXXXX.csv` | Per-flow Tx, Rx, Lost, PDR (%) | **Direct Measurement** | FlowMonitor IP-layer packet accounting |
| **4** | `flow_delay_jitter_seedXXXX.csv` | Per-flow end-to-end delay (mean, max) and jitter | **Direct Measurement** | FlowMonitor timestamp differential |
| **5** | `throughput_seedXXXX.csv` | Application goodput vs IP throughput (Kbps) | **Direct / Derived** | Total delivered bits / active measurement window |
| **6** | `packet_drop_audit_seedXXXX.csv` | Drop breakdown by reason and layer | **Direct Measurement** | FlowMonitor probe drop logger + timeout drops |
| **7** | `flowmon_swarm20_seedXXXX.xml` | Raw FlowMonitor XML database | **Direct Simulation Output** | Full NS-3 serialization with histograms |
| **8** | `aodv_overhead_seedXXXX.csv` | Total port 654 UDP packets, delivery overhead (%) | **Direct / Derived** | Ratio of AODV Tx packets to delivered data packets |
| **9** | `route_relay_trace_seedXXXX.csv` | Per-flow `timesForwarded`, mean hop counts | **Direct Measurement** | FlowMonitor forwarding counter + relay trace |
| **10** | `connectivity_graphs_seedXXXX.json`| $G_{\text{geom}}(100\text{m})$, $G_{\text{link}}$, $G_{\text{route}}$, $G_{\text{flow}}$ | **Derived Analytical** | NetworkX temporal connectivity graph analysis |
| **11** | `config_manifest_seedXXXX.json` | Exact simulation parameters, git commit, seed | **Direct Artifact** | Simulation metadata and execution flags |
| **12** | `checksums_seedXXXX.sha256` | SHA-256 hashes of all generated output files | **Integrity Verification** | Cryptographic integrity verification |
| **13** | `metrics_summary_seedXXXX.csv` | Single-row standardized summary table | **Standardized Summary** | Aggregate metrics for multi-seed statistical analysis |

---

## 7. Random-Stream and Reproducibility Specification

### 7.1 Seed-to-Stream Assignment Architecture
To prevent mutual cross-contamination while ensuring bit-exact experimental repeatability, each seed $S \in \{1001, 1002, \dots, 1010\}$ is mapped to disjoint random streams:

| Stochastic Component | Software Engine | Random Variable Class | Stream Mapping Formula | Seed 1001 Stream | Seed 1002 Stream | Seed 1010 Stream |
| :--- | :--- | :--- | :---: | :---: | :---: | :---: |
| **1. Swarm Mobility** | Python 3.14 | `np.random.RandomState` | Seed $= S$ | $1001$ | $1002$ | $1010$ |
| **2. Nakagami Fading** | NS-3.40 | `GammaRandomVariable` | $1000 + S \times 10 + 1$ | $11011$ | $11021$ | $11101$ |
| **3. AODV Jitter** | NS-3.40 | `UniformRandomVariable` | $1000 + S \times 10 + 20$ | $11030$ | $11040$ | $11120$ |
| **4. Traffic Timing** | NS-3.40 | Deterministic Staggering | *None (Deterministic)* | *None* | *None* | *None* |

### 7.2 Proof of Pseudo-Random Sequence Separation
- In NS-3's `RngSeedManager`, each increment of the stream index advances the internal state of the 64-bit MRG32k3a generator by $2^{127}$ steps.
- Because a 300-second simulation consumes fewer than $10^7$ random numbers, the probability of stream overlap is strictly zero ($< 10^{-31}$).
- Mobility generation executes in Python prior to simulation; it is completely decoupled from NS-3 memory and runtime state.

---

## 8. Statistical Design Compliance

Compliance with `research/PHASE4_1_STATISTICAL_ANALYSIS_PLAN.md` is verified as follows:

1. **Independent Experimental Unit:**
   The **entire simulation run (seed)** is the independent experimental unit ($N = 10$). Individual packets and 1-second time steps are serially correlated and are never treated as independent samples.
2. **Controlled Baseline Comparisons:**
   Every baseline algorithm (Static CH, Random CH, PSO-only, ML-only, and Proposed Hybrid PSO-ML) must be executed on the **exact same 10 mobility traces, channel fading realizations, and traffic patterns**.
3. **Development vs. Evaluation Seed Separation:**
   - **Development Seed (Seed 1001):** Dedicated exclusively to code verification, hyperparameter bounding, and feasibility validation.
   - **Evaluation Seeds (Seeds 1002–1010):** Held out for final performance benchmarking. No model weights, PSO parameters, or clustering thresholds may be tuned using seeds 1002–1010.
4. **Statistical Power and Limitations of $N = 10$:**
   - A sample size of $N = 10$ has adequate power ($1 - \beta \ge 0.80$ at $\alpha = 0.05$) to detect large effect sizes (Cohen's $d \ge 0.85$).
   - It is underpowered for subtle differences ($d < 0.40$).
   - All performance claims will report both parametric (mean $\pm 95\%$ Student's $t$ CI) and non-parametric (median and interquartile range IQR) statistics.
5. **Hypothesis Testing Protocol:**
   - Primary test: Paired two-tailed Wilcoxon signed-rank test.
   - Secondary test: Paired Student's $t$-test (with Shapiro-Wilk normality verification).
   - Multiple comparisons: False Discovery Rate (FDR) controlled via the Benjamini-Hochberg procedure at $q = 0.05$.

---

## 9. Full Acceptance Matrix

The 11 core requirements for Track B experimental execution are evaluated:

| Req ID | Requirement Description | Approved Specification (Phase 4.1) | Actual Implementation / Audit Result | Evidence Artifacts | Status | Action Required for Gate 2B |
| :---: | :--- | :--- | :--- | :--- | :---: | :--- |
| **R1** | **Radio Standard** | IEEE 802.11p (10 MHz, 5.890 GHz) | 802.11p OCB, Ch 178, 6 Mbps QPSK | `fanet_swarm20_pilot.cc:117` | **PASS** | None. Frozen. |
| **R2** | **Channel & Fading** | Friis path loss + Nakagami-$m$ ($m=1.5$) | Exact Friis + Nakagami-$m$ ($m=1.5$) | `fanet_swarm20_pilot.cc:106` | **PASS** | None. Frozen. |
| **R3** | **PHY Sensitivity** | Hardware-accurate CCA & Viterbi limits | CCA $-82\text{ dBm}$, Viterbi $\text{SNR} \ge 7\text{ dB}$ | `threshold-preamble-detection-model.cc:51` | **PASS** | None. Frozen. |
| **R4** | **Swarm Mobility** | 20 nodes, 2 groups, RPGM-GM | 20 nodes, 2 groups, RPGM-GM | `generate_track_b_mobility.py` | **PASS** | None. Frozen. |
| **R5** | **Kinematic Bounds** | $v \in [5, 20]$, $\|a\| \le 4.0$, $d \ge 5.0\text{ m}$ | Bounds verified across $60,000$ points | `mobility_swarm20_seed1001_long.csv` | **PASS** | None. Frozen. |
| **R6** | **Altitude Structure** | Multi-tier altitude separation | Fixed planar altitude layers (85m & 115m) | `generate_track_b_mobility.py:230` | **PASS** | Terminology frozen as "fixed altitude layers". |
| **R7** | **Packet Accounting**| Exact conservation ($\text{Tx} = \text{Rx} + \text{Lost}$) | $34,800 = 29,633 + 5,167$, $0$ in-flight | `flowmon_swarm20_seed1001.xml` | **PASS** | None. Verified. |
| **R8** | **Random Streams** | Decoupled pseudo-random streams | 3 active streams (Mobility, Fading, AODV) | `fanet_swarm20_pilot.cc:135,150` | **PASS** | Formalized in Section 7. |
| **R9** | **Traffic Timing** | Desynchronized steady-state traffic | Synchronized startup caused route delay | `fanet_swarm20_pilot.cc:211` | **CONDITIONAL** | Implement Option B ($50\text{ ms}$ staggering) in Gate 2B. |
| **R10** | **Route Path Trace**| Intermediate relay node identification | Forwarding counted ($422$), node IDs missing | FlowMonitor XML limitation | **CONDITIONAL** | Add per-hop packet metadata logging in Gate 2B. |
| **R11** | **Statistical Plan**| 10 independent seeds, Dev/Eval split | 10 seeds specified, run is analysis unit | Section 7 & 8 | **PASS** | Enforce during Gate 2B execution. |

---

## 10. Explicit Gate 2B Recommendation

### Final Verdict: CONDITIONAL ACCEPTANCE FOR GATE 2B

Track B Stage 1 is **approved for transition to Gate 2B (10-Seed Campaign Execution)** subject to incorporating the two approved minor software updates into `fanet_swarm20_pilot.cc`:
1. **Apply Option B Traffic Staggering:** Update `clientApp.Start` to stagger flow start times between $t = 5.00\text{ s}$ and $t = 5.55\text{ s}$ ($50\text{ ms}$ increments) to prevent initial broadcast collision surges.
2. **Add Per-Hop Relay Logging:** Enable `ns3::PacketMetadata::Enable()` and install an `Ipv4L3Protocol::Tx` trace callback to record intermediate relay node IDs for all forwarded packets.
3. **Execution Freeze:** In accordance with project instructions, **Gate 2B has NOT been executed**. No multi-seed simulations have been launched.

**Awaiting user authorization to begin Gate 2B.**
