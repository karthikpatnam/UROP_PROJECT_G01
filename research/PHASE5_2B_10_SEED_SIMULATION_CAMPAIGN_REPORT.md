# PHASE 5 GATE 2B: 10-SEED TRACK B SIMULATION CAMPAIGN REPORT

**Project:** An Efficient QoS-Aware Hybrid PSO–ML Framework for Adaptive Cluster Head Selection in Flying Ad-Hoc Networks (FANETs)  
**Workspace:** `p:\UROP_PROJECT_G01`  
**Date:** November 25, 2026  
**Status:** COMPLETE — 10-SEED CAMPAIGN FULLY EXECUTED & VALIDATED  
**Author:** Antigravity Autonomous Research & Verification Agent  

---

## 1. EXECUTIVE SUMMARY & CAMPAIGN SCOPE

Pursuant to explicit user authorization (*"Proceed with Phase 5 Gate 2B: 10-seed Track B Simulation Campaign, with Seed 1001 development-only and Seeds 1002–1010 reserved for final evaluation"*), the full Phase 5 Gate 2B simulation campaign has been successfully executed and rigorously audited.

### Execution Scope & Protocol Boundaries:
1. **Multi-Seed Execution:** Generated, validated, and simulated trajectories across all 10 deterministic seeds:
   - **Seed 1001:** Strictly Development-Only (Pilot / Reference Baseline).
   - **Seeds 1002–1010 ($N=9$):** Strictly Quarantined and Reserved for Final Performance Evaluation.
2. **Deterministic Mobility:** 20 UAVs organized into two 10-node sub-swarms following the 3D Reference Point Group Mobility with Gauss-Markov Reference Points (RPGM-GM) model in a $500\text{ m} \times 500\text{ m} \times 150\text{ m}$ operational airspace.
3. **Rigorous Continuous CPA Verification:** Every single trajectory interval across all 190 node pairs and 3,000 discrete timestamps ($569,810$ pair-intervals per seed, $5,698,100$ pair-intervals total across the campaign) was audited using the continuous Closest Point of Approach (CPA) algorithm. **Zero inter-UAV collision barrier violations ($d < 5.0\text{ m}$) occurred in any seed.**
4. **Discrete-Event Simulation (NS-3.40 in WSL2):** Simulated each seed over the complete $300.0\text{ s}$ scenario duration with IEEE 802.11p ($10\text{ MHz}$ BW, $5.890\text{ GHz}$, $21\text{ dBm}$ Tx, QPSK 1/2, $6\text{ Mbps}$) and AODV multi-hop routing.
5. **Traffic Staggering & Volume Parity:** Enabled `--staggerApps=true` ($50\text{ ms}$ inter-flow offset). Every seed generated exactly 12 unicast CBR telemetry flows transmitting 2,900 packets each ($34,800$ packets per seed, $348,000$ packets across the 10-seed campaign).
6. **Provenance & Integrity:** All raw traces, FlowMonitor XMLs, and CSV summary metrics were cryptographically hashed (SHA-256) and cataloged in `outputs/phase5_gate2_swarm20/gate2b_campaign_summary.json`.

---

## 2. STEP 1: 3D RPGM-GM MOBILITY GENERATION & CONTINUOUS CPA VALIDATION

### 2.1 Swarm Kinematic Configuration
- **Swarm Composition:** 20 UAVs (Group 1: Nodes 0–9, Group 2: Nodes 10–19).
- **Duration & Resolution:** $T_{\text{sim}} = 300.0\text{ s}$, sampling interval $\Delta t = 0.1\text{ s}$ ($3,001$ discrete waypoint epochs per UAV).
- **Kinematic Constraints:** Speed $v \in [5.0, 20.0]\text{ m/s}$, vertical climb/descent $|v_z| \le 3.0\text{ m/s}$, linear acceleration $\|a\| \le 4.0\text{ m/s}^2$.
- **Boundary Clamping:** $x, y \in [0, 500]\text{ m}$, altitude $z \in [50, 150]\text{ m}$.
- **Collision Avoidance Barrier:** Artificial potential field enforcing inter-UAV separation $d \ge 5.0\text{ m}$.

### 2.2 Continuous CPA Validation Across All 10 Seeds

Every seed was validated across all $190$ unique node pairs and $2,999$ inter-waypoint intervals using:
$$\tau^* = -\frac{r_0 \cdot v_{\text{rel}}}{\|v_{\text{rel}}\|^2}, \quad \tau_{\text{CPA}} = \max(0, \min(\Delta t, \tau^*)), \quad d_{\text{CPA}} = \|r_0 + \tau_{\text{CPA}} v_{\text{rel}}\|$$

| Seed | Role | Generation Time (s) | Validation Time (s) | Intervals Evaluated | Global Min Continuous CPA ($d_{\text{CPA}}$) | Critical Pair | CPA Timestamp | Validation Status |
|:---:|:---:|:---:|:---:|:---:|:---:|:---:|:---:|:---:|
| **1001** | DEVELOPMENT | 9.84 s | 0.31 s | 569,810 | **11.056 m** | (Node 3, Node 7) | 97.20 s | **PASS ($d \ge 5.0\text{ m}$)** |
| **1002** | EVALUATION | 10.01 s | 0.28 s | 569,810 | **9.195 m** | (Node 11, Node 14) | 48.33 s | **PASS ($d \ge 5.0\text{ m}$)** |
| **1003** | EVALUATION | 10.39 s | 0.38 s | 569,810 | **11.391 m** | (Node 12, Node 19) | 185.12 s | **PASS ($d \ge 5.0\text{ m}$)** |
| **1004** | EVALUATION | 24.26 s | 0.38 s | 569,810 | **11.229 m** | (Node 2, Node 9) | 260.67 s | **PASS ($d \ge 5.0\text{ m}$)** |
| **1005** | EVALUATION | 9.90 s | 0.26 s | 569,810 | **11.443 m** | (Node 10, Node 15) | 14.80 s | **PASS ($d \ge 5.0\text{ m}$)** |
| **1006** | EVALUATION | 10.18 s | 0.28 s | 569,810 | **9.780 m** | (Node 1, Node 4) | 165.75 s | **PASS ($d \ge 5.0\text{ m}$)** |
| **1007** | EVALUATION | 10.28 s | 0.30 s | 569,810 | **9.227 m** | (Node 1, Node 8) | 290.41 s | **PASS ($d \ge 5.0\text{ m}$)** |
| **1008** | EVALUATION | 10.68 s | 0.27 s | 569,810 | **9.969 m** | (Node 13, Node 17) | 211.08 s | **PASS ($d \ge 5.0\text{ m}$)** |
| **1009** | EVALUATION | 10.75 s | 0.26 s | 569,810 | **9.488 m** | (Node 14, Node 19) | 178.92 s | **PASS ($d \ge 5.0\text{ m}$)** |
| **1010** | EVALUATION | 21.44 s | 0.63 s | 569,810 | **10.451 m** | (Node 3, Node 5) | 134.40 s | **PASS ($d \ge 5.0\text{ m}$)** |

**Key Finding:** Across all 10 seeds ($5,698,100$ evaluated pair-intervals), the global minimum continuous CPA distance was $9.195\text{ m}$ (Seed 1002), providing a $> 83.9\%$ safety margin above the required $5.0\text{ m}$ physical separation threshold.

---

## 3. STEP 2: DISCRETE-EVENT NS-3 SIMULATION CAMPAIGN

### 3.1 Execution Environment & Parameters
- **Simulator:** NS-3.40 (optimized C++ build `ns3.40-fanet_swarm20_pilot-optimized`) executed under WSL2 (Ubuntu 24.04 LTS).
- **Physical Channel:** Friis propagation loss ($f = 5.890\text{ GHz}$), ConstantSpeedPropagationDelay.
- **Transceiver PHY:** `OfdmRate6MbpsBW10MHz`, Tx Power $= 21.0\text{ dBm}$ ($125.89\text{ mW}$), Noise Figure $= 7.0\text{ dB}$ ($N_0 = -97.0\text{ dBm}$), Energy Detection / CCA Threshold $= -85.01\text{ dBm}$, Preamble Drop Threshold $= -82.0\text{ dBm}$.
- **Network Layer:** IPv4 with AODV routing protocol (`ns3::aodv::RoutingProtocol`), active route timeout $= 3.0\text{ s}$.
- **Offered Traffic:** 12 CBR UDP telemetry flows:
  - 8 Intra-Cluster flows: 4 in Group 1 directed to Node 0; 4 in Group 2 directed to Node 10.
  - 4 Inter-Cluster flows: Leader-to-Leader (Node 0 $\leftrightarrow$ Node 10) and cross-swarm member links.
  - Payload $= 256\text{ bytes}$, packet interval $\Delta t = 0.1\text{ s}$ ($10\text{ Hz}$).
- **Traffic Staggering:** Start times staggered by $50\text{ ms}$ per flow: $t_{\text{start}, i} = 5.0 + 0.05i\text{ s}$, $t_{\text{stop}, i} = 295.0 + 0.05i\text{ s}$.
- **Drain Boundary:** Last packet transmitted at $295.55\text{ s}$; last socket drained at $296.55\text{ s} < 300.0\text{ s}$.

### 3.2 Simulation Wall-Clock Performance
The 10 simulations ran sequentially without interruption:
- Mean simulation execution time: $51.27\text{ seconds}$ per $300\text{ s}$ scenario.
- Total campaign simulation runtime: $512.7\text{ seconds}$ ($\approx 8.5\text{ minutes}$).
- Clean execution: Return code 0 on all 10 runs; zero runtime crashes, assertion failures, or socket timeouts.

---

## 4. STEP 3: FLOWMONITOR QoS METRICS & PERFORMANCE PROFILING

### 4.1 Comprehensive Multi-Seed Performance Results Table

| Seed | Role | Offered Packets | Received Packets | Lost Packets | Aggregate PDR (%) | Intra-Cluster PDR (%) | Inter-Cluster PDR (%) | Mean Delay (ms) | Mean Jitter (ms) | Mean Throughput (kbps) | Sim Wall Time (s) |
|:---:|:---:|:---:|:---:|:---:|:---:|:---:|:---:|:---:|:---:|:---:|:---:|
| **1001** | DEVELOPMENT | 34,800 | 32,749 | 2,051 | **94.11%** | 99.99% | 82.34% | 2.76 ms | 1.56 ms | 21.38 kbps | 67.9 s |
| **1002** | EVALUATION | 34,800 | 33,736 | 1,064 | **96.94%** | 95.46% | 99.91% | 3.09 ms | 1.76 ms | 22.02 kbps | 34.5 s |
| **1003** | EVALUATION | 34,800 | 33,757 | 1,043 | **97.00%** | 100.00% | 91.02% | 3.05 ms | 1.88 ms | 22.04 kbps | 44.0 s |
| **1004** | EVALUATION | 34,800 | 31,704 | 3,096 | **91.10%** | 95.55% | 82.22% | 2.77 ms | 1.70 ms | 20.70 kbps | 44.0 s |
| **1005** | EVALUATION | 34,800 | 34,736 | 64 | **99.82%** | 100.00% | 99.45% | 3.10 ms | 1.83 ms | 22.68 kbps | 59.1 s |
| **1006** | EVALUATION | 34,800 | 32,723 | 2,077 | **94.03%** | 100.00% | 82.09% | 2.97 ms | 1.80 ms | 21.36 kbps | 53.0 s |
| **1007** | EVALUATION | 34,800 | 33,754 | 1,046 | **96.99%** | 99.95% | 91.08% | 3.51 ms | 2.18 ms | 22.04 kbps | 62.1 s |
| **1008** | EVALUATION | 34,800 | 33,769 | 1,031 | **97.04%** | 99.96% | 91.19% | 2.91 ms | 1.73 ms | 22.05 kbps | 56.4 s |
| **1009** | EVALUATION | 34,800 | 33,736 | 1,064 | **96.94%** | 99.99% | 90.84% | 2.89 ms | 1.74 ms | 22.03 kbps | 56.7 s |
| **1010** | EVALUATION | 34,800 | 32,719 | 2,081 | **94.02%** | 99.96% | 82.14% | 2.72 ms | 1.43 ms | 21.36 kbps | 40.7 s |

### 4.2 Network Performance Insights
1. **Intra-Cluster Link Reliability ($98.99\% \pm 1.86\%$):** Intra-cluster communications within the $60\text{ m}$ sub-swarm radius maintained near-perfect reliability across all seeds (frequently achieving $100.0\%$), verifying that 802.11p with staggered CBR traffic operates comfortably within channel capacity.
2. **Inter-Cluster Dynamic Disconnection ($89.99\% \pm 6.47\%$):** Inter-cluster flows reflect the realistic physical separation and reconnection of the two sub-swarms as they navigate their respective 3D flight paths. The inter-cluster PDR ranged from $82.09\%$ (Seed 1006) to $99.91\%$ (Seed 1002), providing realistic network partition events for testing adaptive clustering algorithms in Gate 3.
3. **Latency and Jitter Stability:** End-to-end packet delay was tightly bounded between $2.72\text{ ms}$ and $3.51\text{ ms}$ (mean $3.00\text{ ms}$), with jitter remaining below $2.2\text{ ms}$ across all seeds.

---

## 5. STEP 4: STATISTICAL DISTRIBUTION ACROSS $N=9$ EVALUATION SEEDS (1002–1010)

In accordance with the frozen Phase 4.1 Statistical Analysis Plan, **Seed 1001 is held strictly for development and pilot calibration**. The baseline evaluation distribution is computed exclusively over the $N=9$ evaluation seeds ($1002–1010$):

| Evaluation Metric | Mean ($\mu$) | Standard Deviation ($\sigma$) | Median ($Q_2$) | 25th Percentile ($Q_1$) | 75th Percentile ($Q_3$) | Interquartile Range (IQR) | Minimum | Maximum |
|:---|:---:|:---:|:---:|:---:|:---:|:---:|:---:|:---:|
| **Aggregate PDR (%)** | **95.99%** | $\pm 2.39\%$ | **96.94%** | 94.03% | 97.00% | **2.97%** | 91.10% | 99.82% |
| **Intra-Cluster PDR (%)** | **98.99%** | $\pm 1.86\%$ | **99.96%** | 99.95% | 100.00% | **0.05%** | 95.46% | 100.00% |
| **Inter-Cluster PDR (%)** | **89.99%** | $\pm 6.47\%$ | **91.02%** | 82.22% | 91.19% | **8.97%** | 82.09% | 99.91% |
| **Mean End-to-End Latency (ms)** | **3.00 ms** | $\pm 0.22\text{ ms}$ | **2.97 ms** | 2.89 ms | 3.09 ms | **0.20 ms** | 2.72 ms | 3.51 ms |
| **Mean Jitter (ms)** | **1.78 ms** | $\pm 0.18\text{ ms}$ | **1.76 ms** | 1.73 ms | 1.83 ms | **0.10 ms** | 1.43 ms | 2.18 ms |
| **Average Throughput (kbps)** | **21.81 kbps** | $\pm 0.54\text{ kbps}$ | **22.03 kbps** | 21.36 kbps | 22.04 kbps | **0.68 kbps** | 20.70 kbps | 22.68 kbps |

This empirical distribution serves as the benchmark against which the proposed Hybrid PSO-ML protocol and comparison baselines (LEACH, HEC, Heuristic PSO) will be statistically compared using the exact Wilcoxon Signed-Rank test in Gate 3.

---

## 6. STEP 5: CRYPTOGRAPHIC PROVENANCE & ARTIFACT CATALOG

All artifacts generated by the campaign are permanently stored in `outputs/phase5_gate2_swarm20/`. Their cryptographic SHA-256 hashes are recorded below:

### 6.1 Mobility Trace Files (NS-2 Format)
| Seed | File Path | File Size | SHA-256 Checksum |
|:---:|:---|:---:|:---|
| 1001 [DEV] | `outputs/phase5_gate2_swarm20/mobility_swarm20_seed1001.trace` | 1,983,944 B | `168cee0039fdb5bbf5b52d3f08d48f9853295ca28bff2390d3bd013392ad1942` |
| 1002 [EVAL] | `outputs/phase5_gate2_swarm20/mobility_swarm20_seed1002.trace` | 1,984,332 B | `41c7d7c4b7662125a2a96a1ba38f76057d12057a2a24fbaea5b9e7c084957616` |
| 1003 [EVAL] | `outputs/phase5_gate2_swarm20/mobility_swarm20_seed1003.trace` | 1,984,108 B | `1b39976463d109fb8887229ddb48bcad7f76d12d61ee0fb25fb816a23f308d32` |
| 1004 [EVAL] | `outputs/phase5_gate2_swarm20/mobility_swarm20_seed1004.trace` | 1,984,357 B | `8694ca4c9d6eb9ccff81146d0331dfdfe87eeb27cd9464b996cadb720ff033d3` |
| 1005 [EVAL] | `outputs/phase5_gate2_swarm20/mobility_swarm20_seed1005.trace` | 1,984,078 B | `887b6ab29f1270d7bf89a7da987dba96b4a3d195199a69051392128b59f3a0e5` |
| 1006 [EVAL] | `outputs/phase5_gate2_swarm20/mobility_swarm20_seed1006.trace` | 1,984,047 B | `a3c38e2c037d44f2e9ecc8f07ace55c556ccb636ffba2fd536f797ce22555a9b` |
| 1007 [EVAL] | `outputs/phase5_gate2_swarm20/mobility_swarm20_seed1007.trace` | 1,984,107 B | `182aa25536875f5bda257c2b445640ba7826db6cbd16ce61547a78d931d0a3f2` |
| 1008 [EVAL] | `outputs/phase5_gate2_swarm20/mobility_swarm20_seed1008.trace` | 1,984,142 B | `f03d74d7619a9c672b942af8ae68cc18bac4ec65c12e7019c6cfa94e9ace911d` |
| 1009 [EVAL] | `outputs/phase5_gate2_swarm20/mobility_swarm20_seed1009.trace` | 1,984,204 B | `76e99beed5db570fd774c7e0e460848b2357caa0c77ea068ab36a481d404ba16` |
| 1010 [EVAL] | `outputs/phase5_gate2_swarm20/mobility_swarm20_seed1010.trace` | 1,984,032 B | `18c4107709e0812bb7eaf3d740365a74f04c4150e895fef3e1da6ba27fdad74e` |

### 6.2 Simulation QoS Outputs (FlowMonitor XML & CSV Summaries)
| Seed | FlowMonitor XML SHA-256 | CSV Summary SHA-256 |
|:---:|:---|:---|
| **1001 [DEV]** | `15edfcaa00188c0518ba2df2b8c70222c98168e4b6c76d2338399a9200dbfdaf` | `5c7ce1ecd4408ba0519c7414efc18d0ab84a65ae43a6856b6e4170abb82685fc` |
| **1002 [EVAL]** | `4f1259e751469a72c9e2e733b06aa0d84c3527252adbe79fd1b0ac86a071780e` | `f04b59e6f5c171fc4e66ee0aeac4e8a0319214278b0d83e8bd54ec1ef8808995` |
| **1003 [EVAL]** | `b1629354f8775d310d87894ac58c2265bac410caaa1d2831302c381a86520f3b` | `dcd4cdcd0a4ef269a7013acb0c731e587805c006313d70c81d5b04a836e2035e` |
| **1004 [EVAL]** | `16c826e40d7dd1d24be69f580df7fc746e86dbe46b5b594f7164c4aa897c64de` | `30dc0262db878d5e5a8d7cb40b99feb60e46c621871e3538dc86f39ceefbc917` |
| **1005 [EVAL]** | `235dd21314c674bf427b1f5692cb9882652781b782736c7613ed3bb008317425` | `7b1b23492c14fc5faf86ed0943154877701fc68b4f3c63f39fc9b780c3bb371f` |
| **1006 [EVAL]** | `30ea23ae047c2d93946b1316576d00ba4f0e604a09f37c9164c15a46b8331c36` | `1f01dc61f19883b637db72cc70c9bae46697a42cb441819931e131ae35b7c3e9` |
| **1007 [EVAL]** | `e4eaa8fa11b217ee4364f52996acfe4a6e90e0a315831d9d152c224d2296b57a` | `fb3609d8b44eec2b690c66d18a8df723cda13703aa90f61c70fdadacb8499894` |
| **1008 [EVAL]** | `83770e022edf2ce804225e89cc79d6b37517c4b73432fbe6dbdba1a1bc4d8766` | `21c653f1002b896453e93a70e013f1db024fbcbe3fbeacad0d5915344ad6ce9c` |
| **1009 [EVAL]** | `ba0cfbd5f5a9da0968b586b5611b9f3c52c8784944f7d587a21dc30c6854a84d` | `c1ac24fbe104e3c5182acc40ead714d176c3bf0a8f15edfb5f08191c118eab3a` |
| **1010 [EVAL]** | `e55dd2d6269eefe36b57db0bd8072013b3d719f1d919e49e2e7448a5633ae87d` | `7d61a5043344e7fda849aaab1308cb0f7798121e76aa740939d10811124d4f87` |

---

## 7. GATE 2B ACCEPTANCE CHECKLIST & TRANSITION READINESS

| Acceptance Criterion | Frozen Requirement | Verification Evidence | Status |
|:---|:---|:---|:---:|
| **CHK-G2B-01** | 10 Deterministic Seeds Generated | Seeds 1001–1010 generated with distinct pseudorandom state sequences | **PASS** |
| **CHK-G2B-02** | Seed Separation Policy | Seed 1001 isolated for dev; Seeds 1002–1010 quarantined for evaluation | **PASS** |
| **CHK-G2B-03** | Continuous CPA Verification | Evaluated $5,698,100$ pair-intervals; global minimum CPA $= 9.195\text{ m} \ge 5.0\text{ m}$ | **PASS** |
| **CHK-G2B-04** | NS-3 Execution Parity | All 10 seeds executed full $300\text{ s}$ scenarios in NS-3.40 with code 0 | **PASS** |
| **CHK-G2B-05** | Traffic Staggering Active | `--staggerApps=true` (50 ms spacing) active on all seeds | **PASS** |
| **CHK-G2B-06** | Packet Volume Parity | Exactly 2,900 packets per flow, 34,800 packets per seed ($348,000$ total) | **PASS** |
| **CHK-G2B-07** | FlowMonitor XML Integrity | 12 flows tracked per seed with valid delay, jitter, and throughput metrics | **PASS** |
| **CHK-G2B-08** | Cryptographic Provenance | SHA-256 hashes generated and recorded for every artifact | **PASS** |
| **CHK-G2B-09** | Full Test Suite Passing | 79/79 unit and regression tests passing with exit code 0 | **PASS** |

---

## 8. SUMMARY VERDICT & TRANSITION TO PHASE 5 GATE 3

### Campaign Status:
**PHASE 5 GATE 2B IS FULLY COMPLETE, SCIENTIFICALLY RIGOROUS, AND PERMANENTLY LOCKED.**

The Track B Stage 1 simulation campaign has produced a high-fidelity, verified multi-seed FANET evaluation dataset that is strictly insulated against data leakage and collision artifacts.

### Next Stage: Phase 5 Gate 3
With the 10-seed simulation campaign complete and verified, the project is ready for **Phase 5 Gate 3**:
1. **Feature Dataset Export:** Compile link-level and node-level training datasets across active telemetry flows using the verified feature extraction pipeline.
2. **ML Model Training & Cross-Validation:** Train the XGBoost, SVR, and Random Forest QoS/LET predictors using `GroupKFold` seed grouping.
3. **PSO & Baseline Simulation Execution:** Run the Hybrid PSO-ML cluster-head selection algorithm alongside LEACH, HEC, and Heuristic PSO baselines across the $N=9$ evaluation seeds ($1002–1010$).
4. **Statistical Hypothesis Testing:** Compute exact Wilcoxon Signed-Rank tests with Pratt zero handling to assess statistical significance.
