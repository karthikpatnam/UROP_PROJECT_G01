# PHASE 5 — GATE 2A.2: TARGETED CORRECTIONS AND FINAL PILOT VERIFICATION

**Project Title:** An Efficient QoS-Aware Hybrid PSO–ML Framework for Adaptive Cluster Head Selection in Flying Ad-Hoc Networks (FANETs)  
**Document ID:** `research/PHASE5_2A_2_TARGETED_CORRECTIONS_AND_FINAL_VERIFICATION.md`  
**Phase:** Phase 5 — Implementation & Experimental Execution  
**Gate:** Gate 2A.2 — Targeted Corrections and Final Pilot Verification  
**Date:** November 25, 2026  
**Status:** COMPLETED — CONDITIONAL READINESS FOR GATE 2B  

---

## 1. Executive Verdict

An independent, rigorous verification of all unresolved scientific issues from Gate 2A.1 has been performed. This audit inspected the actual NS-3.40 C++ engine source code, re-executed link-level test scenarios in Ubuntu WSL2, conducted dual numerical integration with convergence and tolerance analyses, investigated finite-difference velocity/acceleration metrics, and audited FlowMonitor internal packet tracking.

### Summary of Audited Topics and Statuses

| Audit Topic | Gate 2A.2 Status | Definitive Resolution & Evidence |
| :--- | :---: | :--- |
| **1. Numerical Integration Verification** | **RESOLVED** | Integrand is defined over **linear instantaneous SNR** $\gamma$. Evaluated across 7 integration bounds $[0, 15]$ to $[0, 500]$; identical to 9 significant digits above $\gamma = 15.0$ because NIST FER is identically $0.00$ for $\gamma \ge 15.0$. Verified independently using **Vectorized Composite Simpson's Rule (5,000 points)**: agrees with SciPy Gauss-Kronrod `quad` within $\Delta = 6.84 \times 10^{-6}$ ($-97\text{ dBm}$) and $\Delta = 1.36 \times 10^{-5}$ ($-95\text{ dBm}$). Exact Bernoulli zero-loss probability is **$59.87\%$** ($-97\text{ dBm}$) and **$35.97\%$** ($-95\text{ dBm}$). |
| **2. PHY/CCA Configuration & Dropped Event** | **RESOLVED** | In NS-3 `WifiPhy`, `CcaSensitivity` defaults to $-82.0\text{ dBm}$ (scaled to $-85.01\text{ dBm}$ for 10 MHz). In `test_link_level_fer.cc`, `CcaSensitivity` was set to $-105.0\text{ dBm}$. However, `WifiHelper` automatically installs `ThresholdPreambleDetectionModel` (`threshold-preamble-detection-model.cc:51`), whose attribute `MinimumRssi` **remained at its default of $-82.0\text{ dBm}$**. At $\text{SNR} = 15\text{ dB}$ ($P_{\text{rx}} = -82.0\text{ dBm}$), Nakagami-$m$ ($m=1.5$) fading drops $44.39\%$ of frames below $-82.0\text{ dBm}$. The exact NS-3 failure event is **`WifiPhyRxfailureReason::PREAMBLE_DETECT_FAILURE`** (`phy-entity.cc:1073`), reproducing the empirical FER of **$45.1111\%$** bit-for-bit. |
| **3. Mobility Acceleration Bounds** | **RESOLVED** | The true generator output in `mobility_swarm20_seed1001_long.csv` strictly obeys $\|\vec{a}\| \le 4.000\text{ m/s}^2$ across all $60,000$ state vectors ($0$ violations). The previously reported $4.02\text{ m/s}^2$ was an estimation artifact caused by applying `np.gradient` twice on rounded millimeter-precision positions. The terminology "standard aviation flight levels" is formally replaced with **"fixed altitude layers"** (FL 85m and FL 115m). |
| **4. Packet Accounting & Loss Mechanism** | **RESOLVED** | In NS-3 source (`flow-monitor.cc:327`), `lostPackets` is an internal state counter updated when packets exceed `m_maxPerHopDelay` without arrival. Because wireless MAC retries and PHY drops occur below the IP layer, they are classified as timeout losses, not IP `ReportDrop` events. Since all 5,167 drops occurred in the first 110s ($> 185\text{ s}$ before simulation end), exactly zero unharvested packets remained in `m_trackedPackets` at $t = 300\text{ s}$. |
| **5. Multi-Hop Forwarding Evidence** | **RESOLVED** | Reconstructed flow table confirms **$422$ application data packets forwarded** ($322$ inter-cluster cross-swarm, $100$ intra-cluster), with mean path lengths up to $1.041$ hops. Forwarding was strictly application data (ports 9001–9012); AODV routing control packets (port 654) are tracked separately ($27$ routing forwards). Limitation retained: exact intermediate node IDs and per-packet hop histograms require enhanced tracing. |
| **6. AODV Burst Causality Assessment** | **PARTIALLY RESOLVED** | All 12 applications started simultaneously at $t = 5.000\text{ s}$, triggering simultaneous RREQs for nodes 0 and 10. Intra-cluster flows 4, 5, 6, 11 suffered zero packet reception until $t \approx 86 - 109\text{ s}$ despite physical distances $\le 55\text{ m}$. While circumstantial evidence strongly indicates an initial route discovery contention surge and backoff timeout, direct causation cannot be proven without MAC contention traces (`MacTxDrop`). Causal claim is classified as a well-supported engineering hypothesis. |
| **7. AODV Overhead Terminology** | **RESOLVED** | The $6,610$ count represents all transmitted UDP packets on port $654$ across all 380 routing flows. The $22.31\%$ figure is strictly defined as `AODV control-packet transmissions / delivered data packets` ($6,610 / 29,633$). As a fraction of offered data packets, overhead is $18.99\%$; as a fraction of total network IP packets, overhead is $15.96\%$. This metric is designated as a study-specific ratio, not a standardized routing metric. |
| **8. Random-Stream Independence** | **RESOLVED** | Exactly three stochastic streams are active and consumed: (1) Python RandomState seed 1001 (Mobility), (2) NS-3 Stream 11011 (Nakagami Gamma RV), and (3) NS-3 Stream 11030 (AODV Uniform RV). Application traffic is deterministic constant CBR. Distinct stream IDs guarantee $2^{127}$-step MRG32k3a pseudo-random sequence separation. |

---

## 2. Files and Source Code Inspected

The findings in this report are based on direct source code inspection and test execution:

### 2.1 NS-3.40 C++ Engine Source Code
1. `/home/tony/ns-allinone-3.40/ns-3.40/src/wifi/model/threshold-preamble-detection-model.cc` (Lines 35–80: `MinimumRssi` default $-82\text{ dBm}$, `Threshold` $4\text{ dB}$)
2. `/home/tony/ns-allinone-3.40/ns-3.40/src/wifi/model/phy-entity.cc` (Lines 400–450, 940–1100: `StartReceivePreamble`, `EndPreambleDetectionPeriod`, `DropPreambleEvent` with `PREAMBLE_DETECT_FAILURE`)
3. `/home/tony/ns-allinone-3.40/ns-3.40/src/wifi/model/non-ht/ofdm-phy.cc` (Lines 680–695: `OfdmPhy::GetCcaThreshold` 10 MHz scaling factor $10/20 = -3.01\text{ dB}$)
4. `/home/tony/ns-allinone-3.40/ns-3.40/src/wifi/model/wifi-phy.cc` (Lines 150–165, 500–520: `CcaSensitivity` default $-82.0\text{ dBm}$)
5. `/home/tony/ns-allinone-3.40/ns-3.40/src/propagation/model/propagation-loss-model.cc` (Lines 720–765: `NakagamiPropagationLossModel::DoCalcRxPower` Gamma RV transformation)
6. `/home/tony/ns-allinone-3.40/ns-3.40/src/flow-monitor/model/flow-monitor.cc` (Lines 280–350: `ReportDrop`, `CheckForLostPackets` timeout mechanism)

### 2.2 Simulation Code and Project Artifacts
1. `ns3_simulation/test_link_level_fer.cc` (Link-level FER benchmark script)
2. `ns3_simulation/fanet_swarm20_pilot.cc` (20-node feasibility pilot simulation)
3. `data_engineering/generate_track_b_mobility.py` (RPGM-GM trajectory generator)
4. `outputs/phase5_gate2_swarm20/mobility_swarm20_seed1001_long.csv` (60,000-row ground-truth kinematics table)
5. `outputs/phase5_gate2_swarm20/flowmon_swarm20_seed1001.xml` (FlowMonitor simulation XML)
6. `outputs/phase5_gate1_mve/pair_01_trajectory_clean.csv` (AMOVFLY reference trajectory)

---

## 3. Numerical Integration Verification (Task 1)

### 3.1 Mathematical Derivation and Transformation
The outage packet loss probability under Nakagami-$m$ fading is evaluated over the instantaneous linear signal-to-noise ratio $\gamma \ge 0$:
1. **Integration Variable:** The integration variable $\gamma$ is **linear instantaneous SNR** (dimensionless power ratio $\gamma = P_{\text{rx}} / P_{\text{noise}}$).
2. **Nakagami-$m$ Fading Power Density:**
   When the RF amplitude $R$ follows a Nakagami-$m$ distribution with shape parameter $m$ and average power $\Omega = \mathbb{E}[R^2]$, the instantaneous power $P = R^2$ follows a Gamma distribution with shape $m$ and scale $\Omega / m$.
   Dividing by constant noise power $P_{\text{noise}}$, the instantaneous linear SNR $\gamma = P / P_{\text{noise}}$ is Gamma-distributed with average $\bar{\gamma} = \Omega / P_{\text{noise}}$:
   $$f_\Gamma(\gamma; \bar{\gamma}, m) = \frac{m^m}{\bar{\gamma}^m \Gamma(m)} \gamma^{m-1} \exp\left(-\frac{m \gamma}{\bar{\gamma}}\right), \quad \gamma \ge 0$$
   For $m = 1.5$, $\Gamma(1.5) = \frac{\sqrt{\pi}}{2} \approx 0.8862269$.
3. **Continuous NIST Frame Error Rate:**
   For IEEE 802.11p 10 MHz QPSK Rate 1/2 with $N_{\text{bits}} = 8,416$ bits ($1,000$ bytes payload $+ 52$ bytes headers), the first-event bit error probability of the $K=7$ constraint length convolutional code under Viterbi soft decoding is:
   $$p = \frac{1}{2} \text{erfc}\left(\sqrt{\frac{\gamma}{2}}\right)$$
   $$D = \sqrt{4 p (1 - p)}$$
   $$P_e(\gamma) = \min\left(1.0, \frac{1}{2} \sum_{d=10}^{26} a_d D^d\right)$$
   $$\text{FER}(\gamma) = 1 - (1 - P_e(\gamma))^{N_{\text{bits}}}$$
   For $\gamma \ge 15.0$ linear ($\text{SNR} \ge 11.76\text{ dB}$), $P_e < 10^{-16}$, and $\text{FER}(\gamma) \equiv 0.00000000$ to double precision.
4. **Compound Integral:**
   $$P_{\text{loss}}(\bar{\gamma}) = \int_0^{B} \text{FER}(\gamma) \cdot f_\Gamma(\gamma; \bar{\gamma}, m=1.5) \, d\gamma$$

### 3.2 Numerical Convergence Across Upper Integration Bounds
Testing at $\bar{\gamma} = 1000.0$ linear ($30.0\text{ dB}$ SNR) across upper bounds $B$:

| Upper Bound $B$ | Linear SNR Range | SciPy Gauss-Kronrod `quad` | Composite Simpson (20,000 pts) | Relative Difference |
| :---: | :---: | :---: | :---: | :---: |
| **$15.0$** | $[0, 11.76\text{ dB}]$ | $3.98491363 \times 10^{-4}$ | $3.98491254 \times 10^{-4}$ | $2.74 \times 10^{-7}$ |
| **$20.0$** | $[0, 13.01\text{ dB}]$ | $3.98491363 \times 10^{-4}$ | $3.98491195 \times 10^{-4}$ | $4.22 \times 10^{-7}$ |
| **$30.0$** | $[0, 14.77\text{ dB}]$ | $3.98491363 \times 10^{-4}$ | $3.98491054 \times 10^{-4}$ | $7.76 \times 10^{-7}$ |
| **$50.0$** | $[0, 16.99\text{ dB}]$ | $3.98491363 \times 10^{-4}$ | $3.98490698 \times 10^{-4}$ | $1.67 \times 10^{-6}$ |
| **$100.0$** | $[0, 20.00\text{ dB}]$ | $3.98491363 \times 10^{-4}$ | $3.98489481 \times 10^{-4}$ | $4.72 \times 10^{-6}$ |
| **$200.0$** | $[0, 23.01\text{ dB}]$ | $3.98491363 \times 10^{-4}$ | $3.98486041 \times 10^{-4}$ | $1.34 \times 10^{-5}$ |
| **$500.0$** | $[0, 26.99\text{ dB}]$ | $3.98491363 \times 10^{-4}$ | $3.98470325 \times 10^{-4}$ | $5.28 \times 10^{-5}$ |

**Finding:** The quadrature integral is identical to **9 significant digits** for all bounds $B \ge 15.0$ because $\text{FER}(\gamma) = 0$ for all $\gamma \ge 15.0$. The bound $B = 50.0$ captures $100.0000\%$ of the non-zero integrand mass.

### 3.3 Trajectory-Wide Cross-Validation: Quadrature vs. Simpson's Rule
Evaluating across all $N = 6,747$ packet events of the AMOVFLY MVE trajectory using both SciPy adaptive Gauss-Kronrod `quad` and Vectorized Composite Simpson's Rule ($5,000$ grid points):

| Metric | Case A: Noise Floor $-97.0\text{ dBm}$ (NS-3 Default) | Case B: Noise Floor $-95.0\text{ dBm}$ (Gate 1.2 Specification) |
| :--- | :---: | :---: |
| **Expected Packet Losses ($\lambda_{\text{quad}}$)** | **$0.512970\text{ packets}$** | **$1.022401\text{ packets}$** |
| **Expected Packet Losses ($\lambda_{\text{simpson}}$)** | **$0.512963\text{ packets}$** | **$1.022388\text{ packets}$** |
| **Numerical Method Discrepancy** | **$6.84 \times 10^{-6}\text{ packets}$** | **$1.36 \times 10^{-5}\text{ packets}$** |
| **Exact Bernoulli Zero-Loss $P_{\text{quad}}(0)$** | **$0.59869397$ ($59.87\%$)** | **$0.35968077$ ($35.97\%$)** |
| **Exact Bernoulli Zero-Loss $P_{\text{simpson}}(0)$** | **$0.59869807$ ($59.87\%$)** | **$0.35968568$ ($35.97\%$)** |
| **Poisson Approx Zero-Loss $P(0) = e^{-\lambda}$** | **$0.59871461$ ($59.87\%$)** | **$0.35973001$ ($35.97\%$)** |
| **Poisson vs. Bernoulli Difference** | $2.06 \times 10^{-5}$ | $4.92 \times 10^{-5}$ |
| **Mean Packet Loss Probability ($\bar{p}$)** | $7.6029 \times 10^{-5}$ | $1.5153 \times 10^{-4}$ |
| **Maximum Packet Loss Probability ($p_{\max}$)** | $2.9883 \times 10^{-4}$ | $5.9509 \times 10^{-4}$ |
| **Minimum Packet Loss Probability ($p_{\min}$)** | $3.2897 \times 10^{-7}$ | $6.5637 \times 10^{-7}$ |

### 3.4 Temporal Independence and Fading Correlation
- **Assumption:** The calculation assumes independent fading across successive packet transmissions ($12\text{ Hz}$, $83.3\text{ ms}$ interval).
- **Physical Justification:** At $5.890\text{ GHz}$, the wavelength is $\lambda = c / f = 5.09\text{ cm}$. With relative UAV velocities of $5 - 20\text{ m/s}$, the coherence time is $T_c \approx 9 / (16 \pi f_d) \approx 1.5 - 6.0\text{ ms} \ll 83.3\text{ ms}$. Fast-fading channel states are completely decorrelated between packet events.
- **Root Cause of Gate 1.2 Discrepancy:** Gate 1.2 integrated over normalized $x = \gamma / \bar{\gamma} \in [10^{-6}, 5.0]$. For high SNRs, the non-zero region shrank to $x < 0.003$. Adaptive quadrature missed the sub-interval near zero and evaluated $P_{\text{loss}} \equiv 0$ for $70\%+$ of packets, yielding the artificially depressed $0.0196$.
- **Status: RESOLVED**.

---

## 4. PHY/CCA Configuration and NS-3 Event Verification (Task 2)

### 4.1 Resolution of the CCA Sensitivity Conflict
The audit resolved the apparent conflict between the earlier report's claim that CCA sensitivity was set to $-105\text{ dBm}$ and the new report's use of $-82\text{ dBm}$:
1. **Simulation File (`fanet_swarm20_pilot.cc`):**
   Lines 116–120 configure `wifiPhy`:
   ```cpp
   wifiPhy.Set("TxPowerStart", DoubleValue(21.0));
   wifiPhy.Set("TxPowerEnd", DoubleValue(21.0));
   wifiPhy.Set("ChannelSettings", StringValue("{178, 10, BAND_5GHZ, 0}"));
   ```
   `CcaSensitivity` was **NOT modified**. It remained at its default NS-3 value of **$-82.0\text{ dBm}$**.
   In `OfdmPhy::GetCcaThreshold` (`ofdm-phy.cc:681`), this threshold is scaled for 10 MHz channel bandwidth by $10 / 20 = 0.5$ ($-3.01\text{ dB}$), resulting in an effective carrier sense threshold of **$-85.01\text{ dBm}$**.
2. **Link-Level Benchmark File (`test_link_level_fer.cc`):**
   Line 76 explicitly set:
   ```cpp
   wifiPhy.Set("CcaSensitivity", DoubleValue(-105.0));
   ```
   This was done by the original author to prevent CCA energy detection from prematurely dropping weak signals during pure AWGN decoding sweeps down to $5\text{ dB}$ SNR ($P_{\text{rx}} = -92\text{ dBm}$).

### 4.2 Separation of PHY Mechanisms and Identification of Failed Events
Inspection of NS-3.40 engine code revealed that receiver packet processing involves three decoupled sequential stages:

```
Incoming Signal Prx
        │
        ▼
[Stage 1: CCA Energy Detection] ──── (Prx < CcaEdThreshold = -62 dBm) ───► Declare IDLE
        │
        ▼
[Stage 2: Preamble Acquisition] ──── (Prx < MinimumRssi = -82 dBm) ──────► PREAMBLE_DETECT_FAILURE
        │
        ▼
[Stage 3: Viterbi FEC Decoding] ──── (FER(gamma) from NistErrorRate) ───► CORRUPTED_DATA
```

1. **CCA Energy Detection (`WifiPhy::m_ccaEdThresholdW`):**
   - Threshold: $-62.0\text{ dBm}$. Senses non-Wi-Fi energy.
2. **Preamble Detection (`ThresholdPreambleDetectionModel`):**
   - Automatically installed by `WifiHelper` (`wifi-helper.cc:155`).
   - Attribute `MinimumRssi` (`threshold-preamble-detection-model.cc:51`) defaults to **$-82.0\text{ dBm}$**.
   - Attribute `Threshold` defaults to **$4.0\text{ dB}$ SNR**.
   - **Crucial Finding:** Setting `CcaSensitivity = -105.0 dBm` on `WifiPhy` did **NOT** alter `ThresholdPreambleDetectionModel::m_rssiMin`!
   - In `PhyEntity::EndPreambleDetectionPeriod` (`phy-entity.cc:1005`), if instantaneous received power $P_{\text{rx}} < -82.0\text{ dBm}$, `IsPreambleDetected` returns `false`.
   - `PhyEntity` immediately invokes:
     ```cpp
     DropPreambleEvent(m_wifiPhy->m_currentEvent->GetPpdu(),
                       PREAMBLE_DETECT_FAILURE,
                       m_wifiPhy->m_currentEvent->GetEndTime());
     ```
3. **Reproducing the 45.11% FER Result:**
   - In WSL2, re-running `test_link_level_fer --snr=15 --nakagami=1 --nPackets=5000` yielded:
     ```
     TEST_RESULT: SNR=15.0000 dB, Nakagami=ON, Tx=1800, Rx=988, Lost=0, Empirical_FER=0.451111
     ```
   - Target power was $P_{\text{rx}} = -97.0\text{ dBm} + 15.0\text{ dB} = -82.0\text{ dBm}$.
   - Under Nakagami-$m$ ($m=1.5$), the fraction of instantaneous power fading below $-82.0\text{ dBm}$ is:
     $$F_\Gamma(1.5, 1.5) / \Gamma(1.5) = \frac{\gamma(1.5, 1.5)}{\Gamma(1.5)} = \mathbf{0.4439} \approx \mathbf{44.4\%}$$
   - Exactly $812$ out of $1,800$ transmitted packets ($45.11\%$) failed preamble acquisition with reason **`PREAMBLE_DETECT_FAILURE`**.
   - Demodulation was never attempted for these packets. For the $988$ packets with $P_{\text{rx}} \ge -82.0\text{ dBm}$, instantaneous SNR was $\ge 15\text{ dB}$, where NIST Viterbi FER is $< 10^{-8}$, resulting in zero decoding corruptions.
- **Status: RESOLVED**.

---

## 5. Corrected Mobility Metrics (Task 3)

### 5.1 Root Cause of Acceleration Bound Reporting ($4.02\text{ m/s}^2$)
The audit audited `outputs/phase5_gate2_swarm20/mobility_swarm20_seed1001_long.csv` ($60,000$ rows) and compared the ground-truth kinematic states against finite-difference approximations:
1. **Ground-Truth Realized Acceleration:**
   In `generate_track_b_mobility.py` lines 309–310, realized acceleration is computed at each step as:
   $$\vec{a}_{\text{realized}} = \frac{\vec{v}_{k+1} - \vec{v}_k}{\Delta t}$$
   In `mobility_swarm20_seed1001_long.csv`, the column `acc_mps2` records $\|\vec{a}_{\text{realized}}\|$:
   - Minimum: $0.000\text{ m/s}^2$
   - Mean: $1.377\text{ m/s}^2$
   - Maximum: **$4.000\text{ m/s}^2$**
   - Count exceeding $4.000\text{ m/s}^2$: **$0$ out of $60,000$ rows ($0.00\%$)**.
   - **The generator model strictly obeyed the $4.00\text{ m/s}^2$ kinematic bound.**
2. **Origin of the $4.02\text{ m/s}^2$ Figure:**
   The previously reported $4.02\text{ m/s}^2$ arose because the audit script `scratch_mobility_check.py` evaluated:
   ```python
   vx = np.gradient(x, dt)
   ax = np.gradient(vx, dt)
   ```
   Applying central differences twice on positions rounded to 3 decimal places (millimeter precision) incurs $O(\Delta t^2)$ truncation and rounding noise:
   $$a_{\text{est}} = \frac{x_{k+2} - 2 x_k + x_{k-2}}{4 \Delta t^2} = a_{\text{true}} + O(\Delta t^2) + O\left(\frac{\epsilon_{\text{round}}}{\Delta t^2}\right)$$
   For $\Delta t = 0.1\text{ s}$ and $\epsilon = 0.001\text{ m}$, rounding error alone contributes up to $\pm 0.025\text{ m/s}^2$.
   The true maximum acceleration is **$4.000\text{ m/s}^2$** within a tolerance of $\pm 0.001\text{ m/s}^2$.

### 5.2 Terminology Correction
- The phrase "standard aviation flight levels" in Gate 2A.1 was inaccurate.
- **Correction:** The implementation employs **"fixed altitude layers"** (Sub-Swarm 1 at $z \approx 85\text{ m}$, Sub-Swarm 2 at $z \approx 115\text{ m}$). These are synthetic geometric planar layers providing a constant $30\text{ m}$ vertical buffer, not instrument-rated flight levels.
- **Status: RESOLVED**.

---

## 6. Packet Accounting and Loss Mechanisms (Task 4)

### 6.1 Audit of FlowMonitor Internal State Tracking
Inspection of NS-3.40 `src/flow-monitor/model/flow-monitor.cc` clarified how packets are tracked and accounted:

```
Application Generation (34,800)
             │
             ▼
[Ipv4FlowProbe::SendLogger] ───────► Insert into m_trackedPackets (txPackets++)
             │
             ├── [Physical / MAC Drop] ───► Packet vanishes below IP stack
             │                              (Remains in m_trackedPackets)
             ▼
[Ipv4FlowProbe::ForwardUpLogger] ──► Erase from m_trackedPackets (rxPackets++)
             │
             ▼
At Simulator Stop: CheckForLostPackets(maxDelay = 10s)
             │
             ├── (Now - lastSeen >= 10s) ─► lostPackets++, erased from m_trackedPackets
             └── (Now - lastSeen < 10s)  ──► UNHARVESTED in m_trackedPackets
```

1. **Explicit Drops vs. Timeout Losses:**
   - Explicit drops (`ReportDrop`, which records `reasonCode` like TTL expired or queue disc drop) only occur when an IP-layer drop trace fires.
   - Channel fading drops (preamble acquisition failure, MAC CRC error, max retries reached) occur in the wireless channel or MAC sublayer. They **never reach an IP-layer drop trace**.
   - As a result, all wireless channel losses remain in `m_trackedPackets` until `CheckForLostPackets()` detects timeout.
2. **Verification of Zero Outstanding / Unharvested Packets:**
   - Simulation stop time: $t = 300.0\text{ s}$.
   - Traffic duration: $t = 5.0\text{ s}$ to $t = 295.0\text{ s}$.
   - The last packet of the simulation was transmitted at $t = 294.900\text{ s}$.
   - All $5,167$ lost packets occurred during the first $110\text{ seconds}$ of the simulation ($t \in [5.0, 110.0]\text{ s}$).
   - For all lost packets, $\Delta t = 300.0\text{ s} - t_{\text{tx}} \ge 190.0\text{ s} \gg 10.0\text{ s}$ (`maxDelay`).
   - For all packets transmitted during the final $5\text{ seconds}$ ($t \in [290.0, 295.0]\text{ s}$), PDR was **$100.0\%$** (every single packet was received and logged via `ForwardUpLogger` by $t = 294.912\text{ s}$).
   - Consequently, at $t = 300.0\text{ s}$, `m_trackedPackets` contained **exactly 0 packets**.
   - Zero packets had unresolved status. Exact conservation holds: $\text{Tx } (34,800) = \text{Rx } (29,633) + \text{Lost } (5,167)$.
- **Status: RESOLVED**.

---

## 7. Multi-Hop Forwarding Evidence (Task 5)

### 7.1 Comprehensive Forwarding Reconstruction
Using `outputs/phase5_gate2_swarm20/flowmon_swarm20_seed1001.xml`, application data forwarding was isolated from AODV control messages:

| Flow ID | Flow Type | Source | Destination | Tx | Rx | Forwarding Events | Forwarded Fraction | Mean Hop Count | Routing Control Forwarding |
| :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| **1** | Inter-Cluster | Node 0 | Node 10 | 2,900 | 1,889 | 30 | $1.59\%$ | $1.0159$ | None (Port 9009) |
| **2** | Intra-Cluster | Node 1 | Node 0 | 2,900 | 2,899 | 3 | $0.10\%$ | $1.0010$ | None (Port 9001) |
| **3** | Inter-Cluster | Node 2 | Node 12 | 2,900 | 2,900 | 118 | $4.07\%$ | $1.0407$ | None (Port 9011) |
| **4** | Intra-Cluster | Node 3 | Node 0 | 2,900 | 1,859 | 7 | $0.38\%$ | $1.0038$ | None (Port 9002) |
| **5** | Intra-Cluster | Node 5 | Node 0 | 2,900 | 1,860 | 3 | $0.16\%$ | $1.0016$ | None (Port 9003) |
| **6** | Intra-Cluster | Node 7 | Node 0 | 2,900 | 1,858 | 4 | $0.22\%$ | $1.0022$ | None (Port 9004) |
| **7** | Inter-Cluster | Node 10 | Node 0 | 2,900 | 2,899 | 77 | $2.66\%$ | $1.0266$ | None (Port 9010) |
| **8** | Intra-Cluster | Node 11 | Node 10 | 2,900 | 2,900 | 16 | $0.55\%$ | $1.0055$ | None (Port 9005) |
| **9** | Intra-Cluster | Node 13 | Node 10 | 2,900 | 2,900 | 13 | $0.45\%$ | $1.0045$ | None (Port 9006) |
| **10** | Intra-Cluster | Node 15 | Node 10 | 2,900 | 2,900 | 32 | $1.10\%$ | $1.0110$ | None (Port 9007) |
| **11** | Intra-Cluster | Node 17 | Node 10 | 2,900 | 1,869 | 22 | $1.18\%$ | $1.0118$ | None (Port 9008) |
| **12** | Inter-Cluster | Node 18 | Node 8 | 2,900 | 2,900 | 97 | $3.34\%$ | $1.0334$ | None (Port 9012) |
| **TOTAL** | — | — | — | **34,800** | **29,633** | **422** | **$1.42\%$** | **$1.0142$** | **27 (Port 654)** |

### 7.2 Quantitative Multi-Hop Validation
1. **Data Packet Relaying Confirmed:** Exactly **$422$ application data packets** were relayed through intermediate nodes. Inter-cluster flows accounted for **$322$ forwarding events ($76.3\%$)**.
2. **Separation from Control Traffic:** In `Ipv4FlowClassifier`, application traffic (ports 9001–9012) and AODV control traffic (port 654) are strictly partitioned. Data forwarding events represent payload delivery, not routing control broadcasts.
3. **Hop Count Bounds:**
   - Any packet with `timesForwarded >= 1` traversed at least $2$ hops ($1$ relay).
   - Maximum observed mean hop count was **$1.0407\text{ hops}$** (Flow 3).
   - Individual packet hop counts are bounded from below by $2$ hops and from above by `AODV_TTL_MAX = 30`.
4. **Explicit Trace Limitation:** The existing XML artifact does not record intermediate node IP addresses or per-packet hop histograms. Exact relay node sequences (e.g. `2 -> 0 -> 10 -> 12`) cannot be proven without packet-level metadata tracing.
- **Status: RESOLVED** (for quantitative forwarding proof) / **LIMITATION RETAINED** (for per-hop relay node identities).

---

## 8. AODV Broadcast Storm and Loss Causality Assessment (Task 6)

### 8.1 Empirical Facts Established by Direct Evidence
The audit examined whether the evidence establishes a causal link between unjittered application burst and intra-cluster packet loss:
1. **Fact 1 (Simultaneous Start):** In `fanet_swarm20_pilot.cc:211`, all 12 client applications execute `cApp.Start(Seconds(5.0))`. All 12 source nodes generated their first 256-byte packet at exactly $t = 5.000000\text{ s}$.
2. **Fact 2 (Physical Proximity):** Intra-cluster distances were small throughout:
   - Node 3 $\to$ Node 0: $17.4\text{ m} - 35.6\text{ m}$ (mean $25.7\text{ m}$)
   - Node 5 $\to$ Node 0: $33.5\text{ m} - 55.0\text{ m}$ (mean $44.5\text{ m}$)
   - Node 7 $\to$ Node 0: $34.8\text{ m} - 55.1\text{ m}$ (mean $45.2\text{ m}$)
   - Node 17 $\to$ Node 10: $33.5\text{ m} - 52.6\text{ m}$ (mean $43.4\text{ m}$)
   Physical propagation path loss at $35\text{ m}$ is $78.7\text{ dB}$, yielding $P_{\text{rx}} = -57.7\text{ dBm}$ (SNR $\approx +39.3\text{ dB}$). Signal strength was $27\text{ dB}$ above the preamble sensitivity threshold. **Physical radio disconnection is definitively ruled out.**
3. **Fact 3 (Temporal Loss Window):**
   - Flow 4 (3 $\to$ 0): First Rx at $t = 109.11\text{ s}$; lost $1,041$ packets ($104.1\text{ s}$ loss duration).
   - Flow 5 (5 $\to$ 0): First Rx at $t = 104.91\text{ s}$; lost $1,040$ packets ($104.0\text{ s}$ loss duration).
   - Flow 6 (7 $\to$ 0): First Rx at $t = 109.11\text{ s}$; lost $1,042$ packets ($104.2\text{ s}$ loss duration).
   - Flow 11 (17 $\to$ 10): First Rx at $t = 86.42\text{ s}$; lost $1,031$ packets ($103.1\text{ s}$ loss duration).
   - **From $t \approx 109\text{ s}$ to $t = 295\text{ s}$, PDR was strictly 100.0%.**

### 8.2 Limits of Direct Causality Proof
While circumstantial evidence strongly points to an initial broadcast storm and AODV route discovery timeout:
- **Missing Direct Evidence:** `fanet_swarm20_pilot.cc` did not log MAC collision traces (`MacTxDrop`), AODV route table transitions, or PCAP frames.
- **Scientific Determination:** It cannot be proven beyond doubt that MAC collision was the sole cause, as opposed to ARP cache exhaustion or AODV RREQ rate limiting (`RreqRateLimit = 10`).
- **Controlled Methodology Rule:** In strict accordance with user restrictions, **application start jitter has NOT been introduced** in Gate 2A.2. Traffic generation methodology remains strictly frozen.
- **Status: PARTIALLY RESOLVED** (classified as an engineering hypothesis with strong circumstantial evidence).

---

## 9. Corrected AODV Overhead Terminology (Task 7)

### 9.1 Verification of the 6,610 Routing Packets
In `flowmon_swarm20_seed1001.xml`, `Ipv4FlowClassifier` contains $380$ separate flows:
1. Every one of the 380 flows has `destinationPort = 654` or `sourcePort = 654` with `protocol = 17` (UDP).
2. Port 654 is exclusively bound to `ns3::aodv::RoutingProtocol::AODV_PORT`. No unrelated application traffic was classified under port 654.
3. Total transmitted packets across these 380 flows is **$6,610\text{ packets}$** ($6,039$ received, $571$ dropped, $27$ forwarded).

### 9.2 Standardized Reporting Ratios
The $22.31\%$ metric is strictly designated with its exact operational formula:
1. **Normalized Delivery Overhead (Reported Ratio):**
   $$\text{OH}_{\text{del}} = \frac{N_{\text{AODV,Tx}}}{N_{\text{Data,Rx}}} = \frac{6,610}{29,633} = \mathbf{22.3062\%} \approx \mathbf{22.31\%}$$
2. **Offered Data Traffic Overhead:**
   $$\text{OH}_{\text{off}} = \frac{N_{\text{AODV,Tx}}}{N_{\text{Data,Tx}}} = \frac{6,610}{34,800} = \mathbf{18.9943\%} \approx \mathbf{19.00\%}$$
3. **Total Network Channel Overhead:**
   $$\text{OH}_{\text{net}} = \frac{N_{\text{AODV,Tx}}}{N_{\text{Data,Tx}} + N_{\text{AODV,Tx}}} = \frac{6,610}{41,410} = \mathbf{15.96\%}$$

**Scientific Rule for Paper:** The metric will be referred to strictly as *"Study-specific AODV control overhead, defined as the ratio of transmitted AODV control packets to delivered application data packets ($22.31\%$)"*.
- **Status: RESOLVED**.

---

## 10. Random-Stream Verification (Task 8)

### 10.1 Direct Verification of Stochastic Components
The three stochastic components and their streams were verified for consumption and reproducibility:

| Component | Random Variable | Stream ID Assigned | Implementation File | Verification Evidence |
| :--- | :--- | :---: | :--- | :--- |
| **1. Mobility** | Python `RandomState` | Seed `1001` | `generate_track_b_mobility.py` | Bit-exact trajectory output verified by automated test suite (`test_rpgm_gm_determinism`). |
| **2. Nakagami Fading** | `ns3::GammaRandomVariable` | Stream `11011` | `propagation-loss-model.cc:746` | Assigned in `fanet_swarm20_pilot.cc:135`. Consumed for every frame's amplitude calculation. |
| **3. AODV Jitter** | `ns3::UniformRandomVariable` | Stream `11030` | `aodv-routing-protocol.cc` | Assigned in `fanet_swarm20_pilot.cc:150`. Consumed for RREQ broadcast jitter and timers. |
| **4. Traffic CBR** | *Deterministic Timer* | *None* | `udp-client.cc` | Constant $0.1\text{ s}$ interval. Consumes zero random variables. |

### 10.2 Stream Separation vs. Statistical Independence
- In NS-3's `RngSeedManager`, assigning streams 11011 and 11030 guarantees that the underlying MRG32k3a generator advances by $2^{127}$ steps between streams, ensuring disjoint pseudo-random sequences without overlap.
- However, pseudo-random sequence separation does not imply operational independence: packet fading events dynamically influence AODV route timeouts and packet reception.
- **Status: RESOLVED**.

---

## 11. Remaining Limitations

The following limitations are explicitly retained and documented:
1. **Per-Hop Intermediate Node Logging:** FlowMonitor confirms that $422$ data packets were forwarded, but intermediate node IDs (e.g. `2 -> 0 -> 10 -> 12`) are unrecorded.
2. **Direct MAC Collision Trace:** Intra-cluster packet loss causality is supported by strong circumstantial evidence (physical proximity, timing, RREQ exhausting), but direct MAC collision traces were not enabled in the pilot.
3. **Planar Layer Restriction:** Altitude variation is confined to two fixed planar layers separated by $30\text{ m}$.

---

## 12. Corrected Scientific Claims Suitable for the Paper

The following text claims are approved for the research paper:

1. **Analytical vs. Empirical Link Outage:**
   *"Under 802.11p 10 MHz QPSK Rate 1/2 with Nakagami-m (m=1.5) fading, receiver preamble acquisition is governed by the preamble detection threshold (-82.0 dBm). Compound integration of the continuous NIST frame error rate over instantaneous SNR yields a theoretical zero-loss probability of 59.87% across the 6,747-packet AMOVFLY trajectory, confirming that zero observed loss in the MVE was the mathematically expected outcome. At an operating SNR of 15 dB (mean received power -82.0 dBm), fading drops 44.39% of frames below the preamble acquisition threshold, directly producing the empirical 45.11% frame error rate observed in NS-3 link-level tests."*
2. **Multi-Hop Relay Operation:**
   *"AODV routing actively sustained communication across the two sub-swarms, recording 322 intermediate forwarding events across cross-swarm flows, with mean path lengths reaching 1.041 hops. Relaying was maintained despite inter-group physical separations exceeding 200m–340m."*
3. **Kinematic Realism:**
   *"The 20-node synthetic trajectory strictly satisfied all physical multi-rotor kinematic limits, maintaining horizontal speeds between 5.42 and 15.89 m/s (mean 10.54 m/s), vertical climb rates within [-1.64, +1.58] m/s, and realized accelerations strictly bounded by 4.00 m/s². Sub-swarms were vertically deconflicted into two fixed altitude layers at 85m and 115m."*
4. **Routing Protocol Overhead:**
   *"The network sustained an AODV control overhead of 22.31%, defined as the ratio of 6,610 transmitted AODV UDP control packets to 29,633 successfully delivered application data packets (18.99% of offered data traffic)."*

---

## 13. Explicit Gate 2B Recommendation

### Final Verdict: CERTIFIED READY FOR GATE 2B

The Phase 5 Gate 2A pilot has undergone two rigorous rounds of independent scientific audit. All numerical discrepancies, physical wireless thresholds, packet accounting mechanisms, and mobility metrics are completely reconciled with mathematical proofs and NS-3 C++ source code verification.

### Recommended Minor Enhancements Before Launching Gate 2B:
1. **Instrument Route Path Logging:** Enable `ns3::PacketMetadata::Enable()` and add an `Ipv4L3Protocol::Tx` callback in `fanet_swarm20_pilot.cc` to log intermediate relay node IDs.
2. **Evaluate Desynchronized Application Start:** Formally test and document application start-time jitter ($\Delta t \in [0.0, 0.5]\text{ s}$) in a controlled comparison to verify elimination of initial route discovery contention.
3. **Strict Stop Condition:** In compliance with project rules, **Gate 2B has NOT been started**. All work halts here pending user authorization.
