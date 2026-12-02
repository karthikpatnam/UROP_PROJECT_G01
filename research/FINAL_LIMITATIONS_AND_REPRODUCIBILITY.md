# Final Limitations, Reproducibility Manifest & Audit Report

**Project:** *An Efficient QoS-Aware Hybrid PSO–ML Framework for Adaptive Cluster Head Selection in Flying Ad-Hoc Networks (FANETs)*  
**Document ID:** `FINAL_LIMITATIONS_AND_REPRODUCIBILITY.md`  
**Phase:** Gate 6 / Final Deliverable  
**Timestamp:** 2026-11-25T18:20:00Z  
**Status:** COMPLETE & INDEPENDENTLY REPRODUCIBLE  

---

## 1. Complete Reproducibility Manifest

### 1.1 Compute Environment & Software Dependencies

The experimental pipeline was built and validated on the following host environment:

- **Host Operating System:** Windows 11 Enterprise (Build 26100.3194, AMD64).
- **Python Runtime:** Python 3.14.0 (Windows 64-bit).
- **Core Python Packages:**
  - `xgboost` == 3.4.1
  - `scikit-learn` == 1.6.1
  - `scipy` == 1.15.2
  - `numpy` == 2.2.3
  - `pandas` == 2.2.3
  - `matplotlib` == 3.11.1
  - `pytest` == 9.2.0
- **Network Simulation Subsystem (WSL2):**
  - Distribution: Ubuntu 24.04 LTS on WSL2 (`wsl -d Ubuntu -u tony`).
  - Simulator: **NS-3.40** (Network Simulator 3, released October 2023).
  - NS-3 Installation Path: `/home/tony/ns-allinone-3.40/ns-3.40/`.
  - Build System: CMake 3.28.3 + Ninja 1.11.1 + GCC 13.2.0.
  - C++ Simulation Model: `ns3_simulation/fanet_swarm20_pilot.cc` installed into NS-3 `scratch/fanet_swarm20_pilot.cc`.

---

### 1.2 Seed Partitioning & Provenance Integrity

| Seed ID | Allocation Role | Permitted Scope | Status | SHA-256 Checksum (Wide Mobility CSV) |
|:---:|:---:|:---:|:---:|---|
| **1001** | DEVELOPMENT | Initial development seed (Gate 2B) | Unblinded | `adc72ee6d4a19a579243d7c12d58c1032c371d697e39966e0990d59a2824f9a7` |
| **1011** | DEVELOPMENT | Expansion development seed (Gate 2B.2) | Unblinded | `b01f1b3e0acdce7a50ce6bd965cc9eae26e98a274ee4f82fe26c9db61834da35` |
| **1012** | DEVELOPMENT | Expansion development seed (Gate 2B.2; Censored tail) | Unblinded | `f3c0be334bfdf10bf660b0b48179951f883d594ab8a7d3534435255431859066` |
| **1013** | DEVELOPMENT | Expansion development seed (Gate 2B.2) | Unblinded | `d96aa3f8201bd5a38bcbd3f0050afe0d22b95bcdb8708c6ca12e9148d4798c28` |
| **1014** | DEVELOPMENT | Expansion development seed (Gate 2B.2) | Unblinded | `260759ae31c571188eb4e8325de362111357db1d26e1d8efccf9cd2c7d179294` |
| **1002** | FINAL EVALUATION | Quarantined until final benchmark (Gate 6) | Evaluated | `f7574b6c31bfad770fe4736f56262451f2244454b56834b9cfcf45ba22b404d0` |
| **1003** | FINAL EVALUATION | Quarantined until final benchmark (Gate 6) | Evaluated | `ee66f283d7a8d5fbe543eb30438cf74da8dff7ec288dd4cf8c67a3ff954ee428` |
| **1004** | FINAL EVALUATION | Quarantined until final benchmark (Gate 6) | Evaluated | `be605cb49f33c3755b682e88a087a329d89ee527ec56209ec1a7eecab27eec12` |
| **1005** | FINAL EVALUATION | Quarantined until final benchmark (Gate 6) | Evaluated | `7e2b1ea738bcab6c4297127e70ea5317730e623ec6a4ec8c35341ce99498ef01` |
| **1006** | FINAL EVALUATION | Quarantined until final benchmark (Gate 6) | Evaluated | `612ba831ec876aa9670f90e540b616b245084918e95079a4892c2b74052f537d` |
| **1007** | FINAL EVALUATION | Quarantined until final benchmark (Gate 6) | Evaluated | `801fbbe1aa0b4f87770ea00a5d2b781e4b85c14173ea7ef1c0e0b3d87db141ba` |
| **1008** | FINAL EVALUATION | Quarantined until final benchmark (Gate 6) | Evaluated | `933fef772b7b51bc5e90d796ec11ffcc08b3ba8bf0f9c3ff2639fb86b51c142b` |
| **1009** | FINAL EVALUATION | Quarantined until final benchmark (Gate 6) | Evaluated | `c2a6fdf457b98a0029b9f783aa55490bf9e32d1f4ba3fbfeefb097b66ec0609b` |
| **1010** | FINAL EVALUATION | Quarantined until final benchmark (Gate 6) | Evaluated | `52ea2b7d27e99990e72c842886f4a3e2a0f8bfd94b0d06ae6c90558b0908b982` |

---

## 2. End-to-End Execution & Reproduction Steps

To reproduce all results, models, and figures from scratch, run the following automated commands:

```powershell
# 1. Run the entire automated test suite (89 verified unit & regression tests)
python -m pytest tests/ -v

# 2. Extract development dataset and train the XGBoost PDR model under 3-fold GroupKFold
python scripts/train_ml_qos_predictor.py

# 3. Execute the 6-algorithm benchmark evaluation across the 9 quarantined evaluation seeds
python scripts/run_clustering_benchmarks.py

# 4. Compute exact Wilcoxon signed-rank statistics and generate all 6 publication figures
python scripts/generate_final_analysis_and_plots.py
```

---

## 3. Explicit Scientific & Experimental Limitations

To maintain uncompromising scientific rigor, this section details the physical, mathematical, and environmental limitations of the presented findings:

### 3.1 Simulated vs. Real Wireless Communications
- **AMOVFLY Telemetry Replay (Track A):**
  The AMOVFLY real flight dataset contains real multirotor IMU, GPS, and motor electrical telemetry for $N=2$ quadrotors. While this confirms that real physical accelerations (up to $32.4\text{ m/s}^2$) induce continuous distance variations, **the AMOVFLY dataset contains zero wireless communication packets**.
- **NS-3 Simulation (Track B):**
  All packet transmission, CSMA/CA MAC backoff, Nakagami-m fading, and AODV multi-hop routing events were executed inside the NS-3 discrete-event simulator over synthetic 20-node RPGM-GM swarms. While NS-3 implements standard IEEE 802.11p OCB PHY/MAC models, **these results must not be claimed as physical over-the-air hardware validation**.

---

### 3.2 Dual-Tier Censoring & Right-Censored Data in Seed 1012
- In Seed 1012, Flow 9 experienced 50 in-flight packets between $t = 290.4\text{ s}$ and $295.4\text{ s}$ due to topological link detachment ($d > 300\text{ m}$) combined with NS-3's hardcoded 10.0-second `MaxPerHopDelay`.
- **Policy Enforcement:** All retrospective and prospective evaluation windows were strictly constrained to $t \in [10.0, 290.0]\text{ s}$, and the 6 affected prospective target windows were masked as `np.nan`.
- **Limitation:** While this eliminates training gradient bias, it restricts model evaluation to topological configurations where all offered packets have completed their routing discovery within the observation horizon.

---

### 3.3 Energy Domain Demarcation
- **Aircraft Propulsion vs. Wireless Transceiver:**
  In multirotor FANETs, quadrotor motors consume $\sim 200 - 300\text{ W}$ of electrical power, whereas IEEE 802.11p wireless transceivers consume $\sim 100\text{ mW} - 2\text{ W}$ (a three-order-of-magnitude difference).
- **Model Scope:**
  The energy metric evaluated in this study ($\sim 291 - 294\text{ Joules}$) is an **analytical radio transceiver energy proxy** modeling transmission airtime, reception decoding, and CH forwarding overhead. It does **not** model mechanical battery drain from aerodynamic drag, payload lift, or climb maneuvers.

---

### 3.4 Constant Cluster Head Count ($K=4$)
- The current implementation optimizes cluster head selection for a fixed target count ($K=4$ in a 20-node network).
- In highly dispersed flight formations, topological partitions can emerge if $K$ is insufficient to span the geographical footprint.
- **Limitation:** Although the hard feasibility gate identifies coverage violations ($\text{Fitness} = -\infty$), dynamic autonomous adjustment of $K$ (e.g., dynamically incrementing $K \leftarrow K+1$ when partitions occur) is reserved for future research.

---

### 3.5 Computational Complexity of Metaheuristic Swarm Search
- **Execution Overhead:**
  - Greedy heuristic baselines (HEC, Pure ML) execute in $< 0.1\text{ ms}$ ($\mathcal{O}(N \log N)$).
  - Proposed Hybrid PSO-ML requires $\sim 150\text{ ms}$ for $P=30$ particles across $I=50$ iterations.
- **Real-Time Viability:**
  Because the clustering decision epoch in this project is $\Delta t_{\text{epoch}} = 5.0\text{ seconds}$, a computation latency of $150\text{ ms}$ consumes only **$3.0\%$ of the available epoch window**, leaving ample CPU headroom for flight control and routing tasks. However, in extreme micro-second re-clustering regimes, the metaheuristic overhead must be weighed against greedy inference.
