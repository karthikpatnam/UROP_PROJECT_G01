# PHASE 5 — GATE 2A.4: FINAL EXPERIMENTAL DESIGN CONSISTENCY AUDIT

**Project Title:** An Efficient QoS-Aware Hybrid PSO–ML Framework for Adaptive Cluster Head Selection in Flying Ad-Hoc Networks (FANETs)  
**Document ID:** `research/PHASE5_2A_4_FINAL_CONSISTENCY_AUDIT.md`  
**Phase:** Phase 5 — Implementation & Experimental Execution  
**Gate:** Gate 2A.4 — Final Experimental Design Consistency Audit & Technical Corrections  
**Date:** November 25, 2026  
**Status:** AUDIT COMPLETE — CONDITIONAL RECOMMENDATION FOR GATE 2B  

---

## 1. Executive Verdict

This audit provides a definitive, source-code-backed reconciliation of all physical, numerical, and software architectural specifications for Track B (20-Node Swarm) prior to authorizing multi-seed dataset generation.

Following review of `research/PHASE5_2A_3_EXPERIMENTAL_DESIGN_FREEZE.md`, this investigation independently audited the simulation source code (`ns3_simulation/fanet_swarm20_pilot.cc`), NS-3.40 C++ engine models (`wifi-phy.cc`, `ofdm-phy.cc`, `threshold-preamble-detection-model.cc`), trajectory generator (`data_engineering/generate_track_b_mobility.py`), and historical pilot outputs (`outputs/phase5_gate2_swarm20/`).

### Key Audit Findings & Resolutions:
1. **Traffic Arithmetic Reconciled:** 
   - A superficial contradiction between "200 ms interval / 5 packets per second" and "2,850 packets per flow" was traced to an error in the previous session summary, which conflated the $5.0\text{ Hz}$ ($200\text{ ms}$) mobility update rate with the packet generation rate.
   - The actual NS-3 implementation (`fanet_swarm20_pilot.cc:63`) specifies `packetInterval = 0.1` ($100\text{ ms}$, $10\text{ Hz}$) and `packetSize = 256` bytes payload.
   - Over the full $290.0\text{ s}$ transmission duration ($t \in [5.0, 295.0)\text{ s}$), each flow transmits exactly **2,900 packets** ($34,800$ total offered packets across 12 flows).
   - In the steady-state measurement window ($t \in [10.0, 295.0]\text{ s}$, duration $285.0\text{ s}$), each flow transmits exactly **2,850 packets** ($34,200$ total packets across 12 flows). This arithmetic is exact, verified, and consistent with output artifacts.
2. **Radio Configuration Reconciled Against Phase 4.1:**
   - The $9.0\text{ dB}$ Noise Figure ($-95.0\text{ dBm}$ noise floor) cited in Gate 1.2 documentation was never implemented in C++. The production simulation runs with the NS-3 default **`RxNoiseFigure = 7.0 dB`** (`wifi-phy.cc:195`), yielding a thermal noise floor of **$-97.0\text{ dBm}$** over 10 MHz.
   - The reported **$-85.01\text{ dBm}$** threshold is the exact bandwidth-scaled value computed by `OfdmPhy::GetCcaThreshold` (`ofdm-phy.cc:681`) for physical carrier sensing over 10 MHz channels, active at runtime.
   - The frame drop boundary is governed by `ThresholdPreambleDetectionModel` (`MinimumRssi = -82.0 dBm`), which operates without bandwidth scaling.
   - The production radio configuration is frozen on the validated 7.0 dB NS-3 default to maintain experimental continuity with Pilot Seed 1001.
3. **Deterministic Staggering & Contention Realism:**
   - The claim that $50\text{ ms}$ staggering "eliminates MAC collisions" has been corrected. Staggering desynchronizes application transmission bursts, substantially mitigating initial channel access contention under CSMA/CA, but **cannot guarantee non-overlapping AODV route discovery**, as multi-hop RREQ/RREP propagation and route resolution durations frequently exceed $50\text{ ms}$.
   - The original synchronized configuration ($t_{\text{start}} = 5.0\text{ s}$ for all flows) is preserved as a baseline diagnostic reference.
4. **Random-Stream Epistemology Corrected:**
   - Distinct stream IDs guarantee reproducible, non-overlapping pseudo-random sequences within NS-3's MRG32k3a generator. They do **not** empirically prove statistical independence between random variables, which remains a foundational modeling assumption.
5. **Output Inventory Consolidated:**
   - The inflated "13 output files" claim in Gate 2A.3 has been reconciled to **9 distinct, necessary, and well-defined artifacts** per seed, eliminating redundant metric-splitting while formalizing complete schemas and checksum verification.
6. **Statistical Power & Sample Size Limitations Acknowledged:**
   - A single development seed ($N=1$) cannot support an empirical power calculation. 
   - For $N=10$, the experiment is adequately powered ($1-\beta \ge 0.80$) only for large effect sizes (Cohen's $d \ge 0.90$). The protocol relies on paired Wilcoxon signed-rank tests, Benjamini-Hochberg FDR correction, and strict separation between Development Seed 1001 and Evaluation Seeds 1002–1010.

---

## 2. Source Files and Line References Inspected

The following primary source code files and artifacts were audited:

| File Path | Component / Layer | Relevant Lines | Inspected Parameters / Mechanisms |
| :--- | :--- | :--- | :--- |
| `ns3_simulation/fanet_swarm20_pilot.cc` | NS-3 Simulation Script | Lines 58–70 | Seed, simulation time, warm-up, packet size (256 B), packet interval (0.1 s) |
| | | Lines 84–87 | Global PRNG seed configuration (`RngSeedManager::SetSeed/SetRun`) |
| | | Lines 105–113 | Friis free-space path loss and Nakagami-$m$ fading configuration |
| | | Lines 116–131 | 802.11p PHY/MAC attributes, Tx power (21 dBm), Channel 178, 6 Mbps QPSK |
| | | Lines 134–136 | Fading random stream assignment (`streamBase + 1`) |
| | | Lines 140–151 | AODV routing configuration and random stream assignment (`streamBase + 20`) |
| | | Lines 160–186 | 12 Unicast flow definitions (8 intra-cluster, 4 inter-cluster) |
| | | Lines 187–214 | Application start/stop scheduling, `maxPacketsPerFlow` calculation |
| | | Lines 220–234 | FlowMonitor installation and XML serialization |
| `data_engineering/generate_track_b_mobility.py` | RPGM-GM Trajectory Generator | Lines 30–45, 72–73 | RandomState initialization (`np.random.RandomState(seed)`) |
| | | Lines 220–250 | Fixed altitude layer assignments ($85\text{ m}, 115\text{ m}$) |
| | | Lines 310–335 | Velocity vector clamping and acceleration bounding ($\le 4.0\text{ m/s}^2$) |
| | | Lines 340–365 | Potential field repulsive collision barrier ($d_{\text{safe}} \ge 5.0\text{ m}$) |
| `/src/wifi/model/wifi-phy.cc` (NS-3.40) | NS-3 PHY Core Engine | Lines 135–144 | `RxSensitivity` attribute default (`-101.0 dBm`) |
| | | Lines 146–162 | `CcaEdThreshold` (`-62.0 dBm`) and `CcaSensitivity` (`-82.0 dBm`) defaults |
| | | Lines 185–198 | `RxNoiseFigure` attribute default (`DoubleValue(7)`) |
| `/src/wifi/model/non-ht/ofdm-phy.cc` (NS-3.40) | NS-3 OFDM PHY Layer | Lines 675–685 | `OfdmPhy::GetCcaThreshold` bandwidth scaling formula ($10/20 \to -85.01\text{ dBm}$) |
| `/src/wifi/model/threshold-preamble-detection-model.cc` | NS-3 Preamble Detection | Lines 45–55 | `MinimumRssi` (`-82.0 dBm`) and `Threshold` ($4.0\text{ dB}$ SNR) attributes |
| | | Lines 64–82 | `IsPreambleDetected` decision logic |
| `research/PHASE4_1_RADIO_CONFIGURATION_FINAL.md` | Authoritative Spec | Table 2.1 | Primary baseline PHY/MAC specifications |
| `outputs/phase5_gate2_swarm20/metrics_summary_seed1001.csv` | Pilot Seed 1001 Output | Lines 1–13 | Empirical flow accounting (2,900 Tx packets per flow across all 12 flows) |
| `outputs/phase5_gate2_swarm20/flowmon_swarm20_seed1001.xml` | Raw FlowMonitor DB | XML FlowStats | Total packet accounting: $34,800\text{ Tx} = 29,633\text{ Rx} + 5,167\text{ Lost}$ |

---

## 3. Traffic Arithmetic Reconciliation

### 3.1 Source-Code Traffic Parameter Specification
Direct inspection of `ns3_simulation/fanet_swarm20_pilot.cc` establishes the exact parameters configured for all 12 telemetry flows:

- **Packet Payload Size:** Exactly **$256\text{ bytes}$** (`packetSize = 256`, line 62).
  - With IPv4 ($20\text{ bytes}$) and UDP ($8\text{ bytes}$) headers, the total IP datagram size is **$284\text{ bytes}$** ($2,272\text{ bits}$).
  - With IEEE 802.11 MAC header ($24\text{ bytes}$) and FCS ($4\text{ bytes}$), the total MAC frame size is **$312\text{ bytes}$** ($2,496\text{ bits}$).
- **Packet Generation Interval:** Exactly **$0.1\text{ seconds}$** ($100\text{ ms}$, transmission frequency $10.0\text{ Hz}$) (`packetInterval = 0.1`, line 63).
- **Application Start Time:** $t_{\text{start}} = 5.0\text{ seconds}$ (`activeStartTime = warmUp = 5.0`, line 187).
- **Application Stop Time:** $t_{\text{stop}} = 295.0\text{ seconds}$ (`activeStopTime = simTime - warmDown = 300.0 - 5.0 = 295.0`, line 188).
- **Symmetry Across Flows:** All 12 flows (8 intra-cluster, 4 inter-cluster) execute the identical loop in lines 194–214 and receive identical traffic attributes.

### 3.2 Inclusive vs. Exclusive Boundary Analysis in NS-3 `UdpClient`
In NS-3 `UdpClient` (`src/applications/model/udp-client.cc`):
1. `UdpClient::StartApplication()` executes at $t_{\text{start}} = 5.0\text{ s}$ and immediately schedules the first transmission via `Simulator::Schedule(Seconds(0.0), &UdpClient::Send, this)`.
2. Each invocation of `Send()` transmits one packet, increments `m_sent`, and schedules the next event at $t + \text{Interval}$ provided $m_{\text{sent}} < \text{MaxPackets}$.
3. For `maxPacketsPerFlow = 2900`:
   - Packet 1: $t = 5.000\text{ s}$
   - Packet 2: $t = 5.100\text{ s}$
   - ...
   - Packet 2,900: $t = 5.000 + 2899 \times 0.100 = \mathbf{294.900\text{ s}}$.
4. At $t = 295.000\text{ s}$, `m_sent` equals `maxPacketsPerFlow` ($2900 == 2900$). Furthermore, `cApp.Stop(Seconds(295.0))` cancels any pending events.
5. Therefore, the stop boundary at $t = 295.0\text{ s}$ is **exclusive** of any additional transmission at $295.0\text{ s}$. Exactly 2,900 packets are injected into the IP stack per flow.

### 3.3 Resolution of the Contradiction: 200 ms / 5 pkts/s vs. 2,850 pkts/flow
The prompt noted a contradiction between:
- "200 ms interval / 5 packets per second"
- "2,850 packets per flow"

#### Mathematical Proof:
1. If the transmission interval were $200\text{ ms}$ ($5\text{ pkts/s}$):
   - Over $285\text{ s}$: $285.0 \times 5 = 1,425\text{ packets per flow}$.
   - Over $290\text{ s}$: $290.0 \times 5 = 1,450\text{ packets per flow}$.
   Neither value equals 2,850 or 2,900.
2. If the transmission interval is $100\text{ ms}$ ($10\text{ pkts/s}$), as specified in `fanet_swarm20_pilot.cc:63`:
   - Over the full active duration ($t \in [5.0, 295.0)\text{ s}$, $\Delta t = 290.0\text{ s}$):
     $$N_{\text{total}} = 290.0\text{ s} \times 10.0\text{ pkts/s} = \mathbf{2,900\text{ packets per flow}}$$
   - Across 12 flows: $12 \times 2,900 = \mathbf{34,800\text{ total packets}}$.
   - Over the steady-state measurement window ($t \in [10.0, 295.0]\text{ s}$, $\Delta t = 285.0\text{ s}$):
     $$N_{\text{meas}} = 285.0\text{ s} \times 10.0\text{ pkts/s} = \mathbf{2,850\text{ packets per flow}}$$
   - Across 12 flows: $12 \times 2,850 = \mathbf{34,200\text{ total packets}}$.
   - Over the initial startup window ($t \in [5.0, 10.0)\text{ s}$, $\Delta t = 5.0\text{ s}$):
     $$N_{\text{boot}} = 5.0\text{ s} \times 10.0\text{ pkts/s} = 50\text{ packets per flow} \quad (600\text{ total packets across 12 flows})$$
   - Total check: $2,850 + 50 = 2,900$ pkts/flow; $34,200 + 600 = 34,800$ total.

#### Empirical Verification:
In `outputs/phase5_gate2_swarm20/metrics_summary_seed1001.csv`, every flow records `tx_packets = 2900`.  
In `flowmon_swarm20_seed1001.xml`, sum of all `txPackets` is exactly $34,800$.

#### Origin of the Contradiction:
The phrase "200 ms unjittered period / 5 pkts/s" originated as an erratum in the previous session summary, which accidentally conflated the **$5.0\text{ Hz}$ ($200\text{ ms}$) mobility update rate** (`PHASE4_1_RADIO_CONFIGURATION_FINAL.md:50`) with the **$10.0\text{ Hz}$ ($100\text{ ms}$) application packet interval** (`fanet_swarm20_pilot.cc:63`). The simulation source code and output data are completely consistent at **$100\text{ ms}$ interval ($10\text{ pkts/s}$)**.

---

## 4. Phase 4.1 versus NS-3 Radio Configuration Comparison

### 4.1 Parameter-by-Parameter Reconciliation Matrix

| Parameter | Phase 4.1 Authoritative Spec | Gate 1.2 Documentation | Actual NS-3.40 Source Default | Production C++ Code (`fanet_swarm20_pilot.cc`) | Effective Runtime Value | Reconciled Status |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: |
| **Wireless Standard** | `WIFI_STANDARD_80211p` | IEEE 802.11p (WAVE) | N/A | `wifi.SetStandard(WIFI_STANDARD_80211p)` (L126) | 802.11p OCB Mode | **ALIGNED** |
| **Channel Bandwidth** | $10\text{ MHz}$ | $10\text{ MHz}$ | N/A | `ChannelSettings "{178, 10, BAND_5GHZ, 0}"` (L120) | $10\text{ MHz}$ | **ALIGNED** |
| **Center Frequency** | $5.890\text{ GHz}$ (Ch 178) | $5.890\text{ GHz}$ | N/A | `FriisPropagationLossModel "Frequency", 5.890e9` (L106) | $5.890\text{ GHz}$ | **ALIGNED** |
| **PHY Modulation / Rate** | `OfdmRate6MbpsBW10MHz` | QPSK Rate 1/2 (6 Mbps) | N/A | `ConstantRateWifiManager "OfdmRate6MbpsBW10MHz"` (L128) | QPSK 1/2, 6 Mbps | **ALIGNED** |
| **Transmit Power ($P_{\text{tx}}$)**| $+21.0\text{ dBm}$ | $+21.0\text{ dBm}$ | $16.02\text{ dBm}$ | `wifiPhy.Set("TxPowerStart/End", 21.0)` (L118-119) | $+21.0\text{ dBm}$ ($125.89\text{ mW}$) | **ALIGNED** |
| **Antenna Gain** | $0.0\text{ dBi}$ (Isotropic) | $0.0\text{ dBi}$ | $0.0\text{ dB}$ | Default `WifiPhy` isotropic | $0.0\text{ dBi}$ | **ALIGNED** |
| **Path Loss Model** | Friis Free-Space ($n=2.0$) | Friis ($47.83 + 20\log d$) | N/A | `AddPropagationLoss("ns3::FriisPropagationLossModel")` | Friis Loss ($5.890\text{ GHz}$) | **ALIGNED** |
| **Fast Fading Model** | Nakagami-$m$ ($m=1.5$) | Nakagami-$m$ ($m=1.5$) | N/A | `AddPropagationLoss("ns3::Nakagami...", m0=m1=m2=1.5)` | Nakagami-$m$ ($m=1.5$) | **ALIGNED** |
| **Receiver Noise Figure** | *Unspecified (NS-3 Default)* | $9.0\text{ dB}$ (Doc claim) | **$7.0\text{ dB}$** (`wifi-phy.cc:195`) | *Unset (uses NS-3 default)* | **$7.0\text{ dB}$** | **DISCREPANCY RESOLVED** |
| **Thermal Noise Floor** | *$-104.0\text{ dBm}$ (Thermal)* | $-95.0\text{ dBm}$ (with 9 dB NF)| $-97.0\text{ dBm}$ (with 7 dB NF) | *Unset (calculated from NF)* | **$-97.0\text{ dBm}$** | **DISCREPANCY RESOLVED** |
| **CCA Sensitivity (20 MHz)** | *Unspecified* | *Unspecified* | **$-82.0\text{ dBm}$** (`wifi-phy.cc:160`) | *Unset (uses NS-3 default)* | $-82.0\text{ dBm}$ | **ALIGNED** |
| **CCA Threshold (10 MHz)** | *Unspecified* | *Unspecified* | **$-85.01\text{ dBm}$** (`ofdm-phy.cc:681`)| Scaled dynamically in `OfdmPhy` | **$-85.01\text{ dBm}$** | **CONFIRMED ACTIVE** |
| **Preamble Min RSSI** | *Unspecified* | *Unspecified* | **$-82.0\text{ dBm}$** (`threshold-preamble...`)| *Unset (uses NS-3 default)* | **$-82.0\text{ dBm}$** | **CONFIRMED ACTIVE** |
| **Preamble SNR Threshold**| *Unspecified* | *Unspecified* | **$+4.0\text{ dB}$** (`threshold-preamble...`) | *Unset (uses NS-3 default)* | $+4.0\text{ dB}$ | **CONFIRMED ACTIVE** |
| **FEC Decoding Model** | `NistErrorRateModel` | `NistErrorRateModel` | `NistErrorRateModel` | NS-3 default 802.11p error model | NIST Viterbi Table | **ALIGNED** |

### 4.2 Investigation of the 9 dB / -95 dBm vs. 7 dB / -97 dBm Discrepancy
1. **Origin of 9.0 dB Specification:**
   - In `research/PHASE5_1_2_TECHNICAL_CORRECTIONS_AND_TRACK_B_DESIGN.md:377`, the design document stated:
     `Noise Figure | ns3::YansWifiPhy::NoiseFigure | 9.0 dB (Thermal noise floor = -95.0 dBm)`
   - This value was copied from vehicular DSRC literature (e.g. IEEE 802.11p road-side unit hardware specifications) as a target design parameter.
2. **Implementation Reality in NS-3.40:**
   - Inspection of `fanet_swarm20_pilot.cc` (lines 116–131) reveals that `wifiPhy.Set("RxNoiseFigure", ...)` was **never called**.
   - Inspection of `/home/tony/ns-allinone-3.40/ns-3.40/src/wifi/model/wifi-phy.cc` (line 195) confirms the exact attribute name is `RxNoiseFigure` (not `NoiseFigure`), and its hard-coded default value is `DoubleValue(7)` ($7.0\text{ dB}$).
   - Therefore, the 20-node pilot simulation executed at runtime with **`RxNoiseFigure = 7.0 dB`**.
3. **Physical & Link Margin Impact:**
   - For a $10\text{ MHz}$ channel at standard temperature $T_0 = 290\text{ K}$:
     $$P_{\text{thermal}} = k T_0 B = -174.0\text{ dBm/Hz} + 10 \log_{10}(10^7\text{ Hz}) = -104.0\text{ dBm}$$
   - Under $7.0\text{ dB}$ NF: $\text{Noise Floor} = -104.0 + 7.0 = \mathbf{-97.0\text{ dBm}}$.
   - Under $9.0\text{ dB}$ NF: $\text{Noise Floor} = -104.0 + 9.0 = \mathbf{-95.0\text{ dBm}}$.
   - At a distance of $d = 100\text{ m}$ (Friis path loss $= 87.83\text{ dB}$, $P_{\text{rx}} = 21.0 - 87.83 = -66.83\text{ dBm}$):
     - Under $-97.0\text{ dBm}$ noise floor, mean SNR $= +30.17\text{ dB}$.
     - Under $-95.0\text{ dBm}$ noise floor, mean SNR $= +28.17\text{ dB}$.
   - At extreme range ($d = 200\text{ m}$, Friis path loss $= 93.85\text{ dB}$, $P_{\text{rx}} = -72.85\text{ dBm}$):
     - Both noise floors remain well above the Viterbi decoding limit ($+7.0\text{ dB}$ SNR, $P_{\text{rx}} \ge -90.0\text{ dBm}$).
4. **Resolution Decision:**
   - The simulation will **retain the NS-3 default of 7.0 dB NF (effective noise floor -97.0 dBm)**.
   - Scientifically, $7.0\text{ dB}$ is physically realistic for modern COTS direct-conversion transceivers (e.g. Microhard, Digi XBee-PRO, Doodle Labs).
   - Retaining $7.0\text{ dB}$ preserves exact scientific continuity with Pilot Seed 1001, avoiding an artificial 2 dB link-budget recalibration across seeds.

### 4.3 Clarification of the -85.01 dBm Threshold and Preamble Detection
1. **Meaning of -85.01 dBm:**
   - In `src/wifi/model/non-ht/ofdm-phy.cc` lines 675–684:
     ```cpp
     if (ppdu && ppdu->GetTxVector().GetChannelWidth() < 20)
     {
         uint16_t bw = GetRxChannelWidth(ppdu->GetTxVector());
         double thresholdW = DbmToW(m_wifiPhy->GetCcaSensitivityThreshold()) * (bw / 20.0);
         return WToDbm(thresholdW);
     }
     ```
   - When `CcaSensitivity` is at its default $-82.0\text{ dBm}$ (referenced to $20\text{ MHz}$), NS-3 scales the threshold by $10\text{ MHz} / 20\text{ MHz} = 0.5$:
     $$\text{Threshold}_{\text{scaled}} = -82.0\text{ dBm} + 10 \log_{10}(0.5) = -82.0 - 3.0103 = \mathbf{-85.0103\text{ dBm}}$$
   - This value is **actively used** by NS-3's physical carrier sense engine (`OfdmPhy::GetCcaThreshold`) to determine whether the medium is busy during CCA.
2. **Distinction from Preamble Detection:**
   - `ThresholdPreambleDetectionModel` operates on incoming Wi-Fi preambles (`threshold-preamble-detection-model.cc:64`).
   - It checks whether $P_{\text{rx}} \ge \text{MinimumRssi}$ ($-82.0\text{ dBm}$) AND $\text{SNR} \ge \text{Threshold}$ ($+4.0\text{ dB}$).
   - Unlike `OfdmPhy::GetCcaThreshold`, `ThresholdPreambleDetectionModel` **does not scale `MinimumRssi` by channel width**.
   - Consequently, in NS-3.40:
     - Carrier Sense declares channel busy at $\mathbf{-85.01\text{ dBm}}$.
     - Frame preamble acquisition requires $\mathbf{-82.00\text{ dBm}}$.
     - Frames arriving between $-85.01\text{ dBm}$ and $-82.00\text{ dBm}$ cause CCA busy state but fail preamble detection (`WifiPhyRxfailureReason::PREAMBLE_DETECT_FAILURE`).
   - This exact physical mechanism was verified bit-for-bit in Gate 2A.2 link-level regression tests.

---

## 5. Traffic Staggering Implementation and Protocol Limitations

### 5.1 Proposed Staggering Formula and Flow Indexing
The proposed Option B desynchronization schedules the 12 flows deterministically:

$$t_{\text{start}, i} = 5.000\text{ s} + i \times 0.050\text{ s}, \quad i \in \{0, 1, \dots, 11\}$$

| Flow Index ($i$) | Flow ID | Type | Source Node | Destination Node | Dest Port | $t_{\text{start}}$ (s) | $t_{\text{stop}}$ (s) | Active Duration (s) | Offered Packets |
| :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| 0 | 1 | Intra-Cluster | Node 1 | Node 0 | 9001 | 5.000 | 295.000 | 290.000 | 2,900 |
| 1 | 2 | Intra-Cluster | Node 3 | Node 0 | 9002 | 5.050 | 295.050 | 290.000 | 2,900 |
| 2 | 3 | Intra-Cluster | Node 5 | Node 0 | 9003 | 5.100 | 295.100 | 290.000 | 2,900 |
| 3 | 4 | Intra-Cluster | Node 7 | Node 0 | 9004 | 5.150 | 295.150 | 290.000 | 2,900 |
| 4 | 5 | Intra-Cluster | Node 11 | Node 10 | 9005 | 5.200 | 295.200 | 290.000 | 2,900 |
| 5 | 6 | Intra-Cluster | Node 13 | Node 10 | 9006 | 5.250 | 295.250 | 290.000 | 2,900 |
| 6 | 7 | Intra-Cluster | Node 15 | Node 10 | 9007 | 5.300 | 295.300 | 290.000 | 2,900 |
| 7 | 8 | Intra-Cluster | Node 17 | Node 10 | 9008 | 5.350 | 295.350 | 290.000 | 2,900 |
| 8 | 9 | Inter-Cluster | Node 0 | Node 10 | 9009 | 5.400 | 295.400 | 290.000 | 2,900 |
| 9 | 10 | Inter-Cluster | Node 10 | Node 0 | 9010 | 5.450 | 295.450 | 290.000 | 2,900 |
| 10 | 11 | Inter-Cluster | Node 2 | Node 12 | 9011 | 5.500 | 295.500 | 290.000 | 2,900 |
| 11 | 12 | Inter-Cluster | Node 18 | Node 8 | 9012 | 5.550 | 295.550 | 290.000 | 2,900 |

### 5.2 Preservation of Total Offered Traffic Symmetry
To prevent later flows from offering fewer packets when stopped at a single hard deadline:
- Both start and stop times are staggered by the exact same offset: $t_{\text{stop}, i} = t_{\text{start}, i} + 290.0\text{ s}$.
- Each flow maintains an identical active transmission duration of exactly **$290.000\text{ seconds}$** and injects exactly **2,900 packets**.
- Within the frozen steady-state evaluation window ($t \in [10.0, 295.0]\text{ s}$, duration $285.0\text{ s}$), all 12 flows are active simultaneously and offer exactly **2,850 packets** each ($34,200$ packets total).

### 5.3 Technical Refutation of "MAC Collision Elimination"
Gate 2A.3 claimed that $50\text{ ms}$ staggering "eliminates MAC collisions" and "ensures non-overlapping AODV route discovery." This claim is technically inaccurate and is formally corrected:

1. **AODV Route Discovery Latency:**
   - In reactive routing (RFC 3561), an initial RREQ propagates via broadcast flood. Intermediate forwarding introduces CSMA/CA contention, random MAC backoff, and queuing delay.
   - For multi-hop paths (e.g. Node 2 $\to$ Node 12 across sub-swarms), the round-trip discovery time ($T_{\text{RREQ}} + T_{\text{RREP}}$) routinely ranges from $30\text{ ms}$ to $> 150\text{ ms}$.
   - If Flow 8 starts at $t = 5.40\text{ s}$ and Flow 9 starts at $t = 5.45\text{ s}$, Flow 8's RREQ flood may still be active on the wireless medium when Flow 9 initiates discovery.
2. **Technically Accurate Statement:**
   *Deterministic staggering ($50\text{ ms}$ offsets) desynchronizes application-layer transmission triggers, mitigating simultaneous channel access surges under 802.11 DCF backoff at network startup. However, it does NOT guarantee non-overlapping AODV route discovery or eliminate MAC contention, as multi-hop control frame propagation and route resolution durations frequently exceed 50 ms.*
3. **Preservation of Synchronized Reference:**
   - The synchronized start configuration ($t_{\text{start}} = 5.0\text{ s}$ for all flows) will be retained via a boolean runtime flag (`--staggerApps=true|false`), allowing rigorous quantification of the contention penalty.
4. **Required Route Contention Instrumentation:**
   - To scientifically observe route discovery and channel contention, Gate 2B must enable:
     - `aodv::RoutingProtocol::Tx` / `Rx` packet trace callback (counts RREQ, RREP, RERR).
     - `WifiMac::MacTxDrop` trace callback (counts MAC-layer packet drops due to retry exhaustion).
     - `WifiPhy::PhyRxDrop` trace callback (records physical frame drops by reason).

---

## 6. Random-Stream Mapping and Epistemological Verification

### 6.1 Concrete Stream Mapping for Seeds 1001–1010

Each master seed $S \in \{1001, 1002, \dots, 1010\}$ maps deterministically to dedicated streams:

| Master Seed ($S$) | Trajectory Generator Seed (`np.random.RandomState`) | NS-3 Global RngSeed / Run | Channel Fading Stream (`streamBase + 1`) | AODV Jitter Stream (`streamBase + 20`) | Application Traffic Stream |
| :---: | :---: | :---: | :---: | :---: | :---: |
| **1001** (Dev) | $1001$ | $1001$ / Run $1$ | $11011$ | $11030$ | *None (Deterministic)* |
| **1002** (Eval) | $1002$ | $1002$ / Run $1$ | $11021$ | $11040$ | *None (Deterministic)* |
| **1003** (Eval) | $1003$ | $1003$ / Run $1$ | $11031$ | $11050$ | *None (Deterministic)* |
| **1004** (Eval) | $1004$ | $1004$ / Run $1$ | $11041$ | $11060$ | *None (Deterministic)* |
| **1005** (Eval) | $1005$ | $1005$ / Run $1$ | $11051$ | $11070$ | *None (Deterministic)* |
| **1006** (Eval) | $1006$ | $1006$ / Run $1$ | $11061$ | $11080$ | *None (Deterministic)* |
| **1007** (Eval) | $1007$ | $1007$ / Run $1$ | $11071$ | $11090$ | *None (Deterministic)* |
| **1008** (Eval) | $1008$ | $1008$ / Run $1$ | $11081$ | $11100$ | *None (Deterministic)* |
| **1009** (Eval) | $1009$ | $1009$ / Run $1$ | $11091$ | $11110$ | *None (Deterministic)* |
| **1010** (Eval) | $1010$ | $1010$ / Run $1$ | $11101$ | $11120$ | *None (Deterministic)* |

### 6.2 Conceptual Distinction: Assignment vs. Separation vs. Independence
To avoid pseudo-scientific over-claiming, the random-stream architecture is formally classified:

1. **Reproducible Stream Assignment:**
   - Passing fixed integer seeds to Python's `RandomState` and NS-3's `RngSeedManager` guarantees bit-for-bit repeatability across identical hardware architectures.
2. **Separation of Random Streams:**
   - In NS-3's `MRG32k3a` PRNG (period $P \approx 3.1 \times 10^{57}$), stream offsets advance the generator state by $2^{76}$ or $2^{127}$ steps.
   - Because a $300\text{ s}$ FANET simulation consumes fewer than $10^7$ random numbers, stream separation guarantees that the channel fading model and AODV routing logic draw from non-overlapping subsequences.
3. **Statistical Independence:**
   - Stream separation does **not** prove empirical statistical independence in an information-theoretic sense.
   - Cross-seed and inter-component independence remains a mathematical modeling assumption grounded in the spectral properties of MRG32k3a and Mersenne Twister, not an empirical fact established by software code.

---

## 7. Complete and Consolidated Output Inventory

Gate 2A.3 claimed "13 mandatory outputs," but inflated the list by artificially splitting single tables into multiple CSV files. The output architecture is consolidated into **exactly 9 standardized, non-redundant artifacts** per seed:

| Artifact ID | Exact Filename | Scientific Purpose | Important Schema Fields | Nature of Data | Generation Method | Integrity Verification |
| :---: | :--- | :--- | :--- | :---: | :--- | :--- |
| **A1** | `mobility_swarm20_seedXXXX.csv` | Wide-format trajectory for spatial playback | `time_s`, `node_k_x`, `node_k_y`, `node_k_z`, `node_k_speed` ($k \in [0, 19]$) | Direct Simulation Input | `generate_track_b_mobility.py` at 10 Hz | Monotonic time check; 61 columns; 3,000 rows |
| **A2** | `mobility_swarm20_seedXXXX_long.csv` | Long-format ground-truth kinematics | `time_s`, `node_id`, `x`, `y`, `z`, `v_x`, `v_y`, `v_z`, `speed`, `a_x`, `a_y`, `a_z`, `acc_mps2` | Direct Simulation Input | `generate_track_b_mobility.py` ($60,000$ rows) | Kinematic assertion suite: $\|a\| \le 4.0\text{ m/s}^2$, $d \ge 5.0\text{ m}$ |
| **A3** | `mobility_swarm20_seedXXXX.trace` | NS-2 formatted trajectory for NS-3 playback | `$node_(k) set X_`, `$node_(k) set Y_`, `$ns_ at t "$node_(k) setdest..."` | Direct Simulation Input | Formatted by `generate_track_b_mobility.py` | `Ns2MobilityHelper` parser validation |
| **A4** | `flowmon_swarm20_seedXXXX.xml` | Authoritative raw FlowMonitor XML database | Full flow database: `FlowStats`, `Ipv4FlowClassifier`, delay/jitter histograms, drop codes | Direct Simulation Measurement | Serialized by NS-3 `FlowMonitor::SerializeToXmlFile` | XML schema validation; non-empty flow tags |
| **A5** | `metrics_summary_seedXXXX.csv` | Standardized per-flow QoS summary table | `flow_id`, `flow_type`, `src_node`, `dst_node`, `src_ip`, `dst_ip`, `tx_packets`, `rx_packets`, `lost_packets`, `pdr_pct`, `mean_delay_ms`, `mean_jitter_ms`, `throughput_kbps`, `goodput_kbps` | Derived Metric Table | Extracted from `flowmon_swarm20_seedXXXX.xml` via Python | Exact conservation: $\text{Tx} = \text{Rx} + \text{Lost}$; 12 data rows |
| **A6** | `flow_audit_summary_seedXXXX.json` | Detailed telemetry and protocol audit log | Per-flow loss reason breakdown, time-series drop windows, aggregate PDR, active duration | Derived Analytical Metric | Post-processing analyzer (`ns3_helper.py`) | JSON schema check; matching summary totals |
| **A7** | `aodv_routing_summary_seedXXXX.csv` | AODV routing protocol performance & overhead | `node_id`, `rreq_sent`, `rreq_rcvd`, `rrep_sent`, `rrep_rcvd`, `rerr_sent`, `aodv_overhead_ratio` | Direct Simulation Measurement | Extracted from NS-3 AODV protocol trace sources | Non-negative integer counters; 20 node rows |
| **A8** | `config_manifest_seedXXXX.json` | Provenance and execution metadata record | `seed`, `git_commit`, `ns3_version`, `radio_standard`, `channel_freq`, `tx_power_dbm`, `streams`, `timestamp` | Direct Metadata | Written by simulation runner script | JSON validation; git working tree status check |
| **A9** | `checksums_seedXXXX.sha256` | Cryptographic integrity manifest | SHA-256 hashes of artifacts A1 through A8 | Integrity Manifest | Computed via `sha256sum` immediately upon run completion | Cryptographic re-hashing verification |

---

## 8. Statistical Design Justification and Methodological Limitations

### 8.1 Primary and Secondary Outcome Definitions
In strict compliance with `research/PHASE4_1_STATISTICAL_ANALYSIS_PLAN.md`:
- **Primary Outcomes (Hypothesis Testing):**
  1. **Packet Delivery Ratio (PDR, %):** Ratio of delivered telemetry packets to offered packets within the measurement window $[10, 295]\text{ s}$.
  2. **Cluster Head Lifetime / Stability ($T_{\text{CH}}$, s):** Continuous time duration a UAV acts as cluster head without re-clustering.
  3. **Routing Control Overhead Ratio ($R_{\text{OH}}$):** Ratio of transmitted AODV control packets to delivered telemetry data packets.
- **Secondary Outcomes (Characterization & Trade-Offs):**
  1. Mean and 95th Percentile End-to-End Latency ($D_{\text{e2e}}$, ms).
  2. Mean Packet Delay Jitter ($J$, ms).
  3. Transceiver Energy Consumption per Delivered Megabit ($E_{\text{norm}}$, J/Mb).

### 8.2 Independent Statistical Unit
- The **complete simulation run (one seed, $300\text{ s}$ flight)** is the sole independent statistical unit ($N=10$).
- Individual packets, 1-second time slices, and individual flows within a run are mutually correlated and must **never** be treated as independent degrees of freedom.

### 8.3 Paired Comparison Structure
All baseline algorithms (Static CH, Random CH, PSO-only, ML-only, and Hybrid PSO-ML) are evaluated against the **exact same 10 physical scenarios** (identical mobility trajectories, fading sequences, and traffic timing). This enforces a strictly paired experimental design:

$$\Delta_{i} = Y_{\text{Hybrid}, i} - Y_{\text{Baseline}, i}, \quad i \in \{1, 2, \dots, 10\}$$

Paired testing eliminates between-scenario trajectory variance, substantially increasing statistical efficiency.

### 8.4 Methodological Honesty: Statistical Power Limitations of $N=10$
The available pilot data ($N=1$, Seed 1001) cannot support a credible a priori statistical power calculation:
- With sample size $N=1$, sample variance is mathematically undefined ($s^2 = \text{undefined}$, $\text{df} = 0$).
- Any numerical variance or effect size estimated from Seed 1001 would be ungrounded fabrication.
- For a two-tailed paired $t$-test with $N=10$ ($\alpha = 0.05$, $\text{df} = 9$):
  - At $80\%$ statistical power ($1-\beta = 0.80$), the minimum detectable effect size is **Cohen's $d \ge 0.90$** (a very large effect).
  - For medium effect sizes ($d \approx 0.50$), statistical power is only **$\approx 29\%$** (high risk of Type II error).
- **Defensible Methodological Strategy:**
  1. Primary performance claims will report **point estimates with 95% Confidence Intervals** (Student's $t$ and non-parametric bootstrap) to emphasize effect size and estimation precision over binary $p$-value thresholding.
  2. Primary hypothesis test: **Two-tailed Wilcoxon signed-rank test** on paired differences, which does not require normality assumptions.
  3. Secondary hypothesis test: **Paired Student's $t$-test** (conditioned on Shapiro-Wilk normality confirmation).
  4. Multiple comparisons: False Discovery Rate (FDR) controlled via the **Benjamini-Hochberg procedure at $q = 0.05$** across the 4 baseline comparisons.
  5. **Final Test-Set Protection:** Seed 1001 is designated strictly as the Development Seed. Seeds 1002–1010 are held out strictly for final evaluation. No algorithm hyperparameter, clustering threshold, or ML weight may be tuned using Seeds 1002–1010.
  6. **Treatment of Failed Runs:** If a simulation run crashes or aborts, it must be diagnosed and rerun with the identical seed. Arbitrary replacement of outlier seeds is strictly prohibited.

---

## 9. Final Acceptance Matrix

| Req ID | Requirement Area | Frozen Specification | Source-Code / Artifact Evidence | Acceptance Status | Outstanding Action for Gate 2B |
| :---: | :--- | :--- | :--- | :---: | :--- |
| **REQ-01** | Wireless Standard | IEEE 802.11p OCB Mode, Ch 178, $5.890\text{ GHz}$, $10\text{ MHz}$ BW | `fanet_swarm20_pilot.cc:120,126` | **PASS** | None. Frozen. |
| **REQ-02** | PHY Modulation & Rate | `OfdmRate6MbpsBW10MHz` (QPSK 1/2, 6 Mbps) | `fanet_swarm20_pilot.cc:128` | **PASS** | None. Frozen. |
| **REQ-03** | Transmit Power & Antenna | $P_{\text{tx}} = +21.0\text{ dBm}$ ($125.89\text{ mW}$), Isotropic ($0\text{ dBi}$) | `fanet_swarm20_pilot.cc:118-119` | **PASS** | None. Frozen. |
| **REQ-04** | Propagation & Fading | Friis Free Space ($n=2.0$) + Nakagami-$m$ ($m=1.5$) | `fanet_swarm20_pilot.cc:106,110` | **PASS** | None. Frozen. |
| **REQ-05** | Receiver Noise Figure | Default $7.0\text{ dB}$ NF (effective noise floor $-97.0\text{ dBm}$) | `wifi-phy.cc:195` (NS-3 default) | **PASS** | Reconciled with Gate 1.2 doc. |
| **REQ-06** | Carrier Sense & Preamble | CCA $-85.01\text{ dBm}$ (scaled); Preamble $-82.0\text{ dBm}$ (unscaled) | `ofdm-phy.cc:681`, `threshold-preamble...:51` | **PASS** | Mechanistically verified. |
| **REQ-07** | Swarm Spatial Topology | 20 UAVs, 2 sub-swarms, fixed altitude layers ($85\text{ m}, 115\text{ m}$) | `generate_track_b_mobility.py:230` | **PASS** | None. Frozen. |
| **REQ-08** | Kinematic Bounds | $v \in [5, 20]\text{ m/s}$, $|v_z| \le 3\text{ m/s}$, $\|a\| \le 4.0\text{ m/s}^2$, $d \ge 5\text{ m}$ | `mobility_swarm20_seed1001_long.csv` | **PASS** | Verified across $60,000$ points. |
| **REQ-09** | Traffic Arithmetic | $256\text{ B}$ payload, $100\text{ ms}$ interval ($10\text{ pkts/s}$), 2,900 pkts/flow | `fanet_swarm20_pilot.cc:62-63`, `metrics_summary...`| **PASS** | Reconciled summary erratum. |
| **REQ-10** | Traffic Staggering | Deterministic $50\text{ ms}$ staggering ($t_{\text{start}} \in [5.00, 5.55]\text{ s}$) | Section 5 implementation spec | **CONDITIONAL** | Implement Option B in C++ source. |
| **REQ-11** | Route Contention Trace | AODV control and MAC/PHY drop tracing enabled | Section 5.3 specification | **CONDITIONAL** | Install trace sinks in C++ source. |
| **REQ-12** | Measurement Window | Active window $[10.0, 295.0]\text{ s}$ ($285.0\text{ s}$, 2,850 pkts/flow) | Section 3.3 specification | **PASS** | Enforce in post-processing. |
| **REQ-13** | Output Architecture | Consolidated 9-artifact inventory with SHA-256 manifest | Section 7 specification | **PASS** | Formalized in runner script. |
| **REQ-14** | Random Stream Mapping | Disjoint stream base $1000 + S \times 10$ across Seeds 1001–1010 | `fanet_swarm20_pilot.cc:134,150` | **PASS** | Formally documented. |
| **REQ-15** | Statistical Analysis Plan | $N=10$ paired block design, Wilcoxon + FDR, power limits stated | Section 8 specification | **PASS** | Fully pre-registered. |
| **REQ-16** | Code Quality & Tests | Automated pytest regression suite passing | `tests/` test suite | **PASS** | 58/58 tests passing. |

---

## 10. Explicit Gate 2B Authorization Recommendation

### Final Verdict: CONDITIONAL RECOMMENDATION FOR GATE 2B AUTHORIZATION

The scientific and technical design for Track B Stage 1 is fully reconciled, verified against NS-3.40 C++ source code, and mathematically consistent. 

The transition to **Phase 5 Gate 2B (10-Seed Dataset Generation Campaign)** is recommended subject to completing the following pre-flight code updates in `ns3_simulation/fanet_swarm20_pilot.cc`:
1. **Implement Option B Traffic Staggering:** Update `clientApp.Start` and `clientApp.Stop` to stagger flow start times across $t \in [5.00, 5.55]\text{ s}$ ($50\text{ ms}$ increments) with symmetrical stop times across $t \in [295.00, 295.55]\text{ s}$ to preserve exact offered packet parity ($2,900$ packets per flow).
2. **Preserve Synchronized Baseline Flag:** Add a `--staggerApps=true|false` command-line argument so the synchronized baseline can be executed as a diagnostic comparator.
3. **Add Route Contention & Drop Tracing:** Connect callbacks for `WifiMac::MacTxDrop`, `WifiPhy::PhyRxDrop`, and AODV packet counts to populate artifact `aodv_routing_summary_seedXXXX.csv`.
4. **Execution Freeze Maintained:** In accordance with strict instructions, **no 10-seed simulation campaign has been launched**.

**Awaiting user review and explicit authorization to proceed to Gate 2B.**
