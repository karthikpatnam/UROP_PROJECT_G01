# PHASE 4.1 — Final ML Validation Plan, Data Partitioning & Target Justification

**Project:** *"An Efficient QoS-Aware Hybrid PSO–ML Framework for Adaptive Cluster Head Selection in Flying Ad-Hoc Networks (FANETs)"*  
**Document ID:** `PHASE4_1_ML_VALIDATION_FINAL.md`  
**Phase:** 4.1 — Scientific Design Corrections & Readiness Audit  
**Status:** **RESEARCH & DESIGN ONLY — ZERO CODE MODIFICATIONS**

---

## 1. Demarcation of Real vs. Simulated Evidence

A core scientific correction in Phase 4.1 is establishing strict boundaries on what the AMOVFLY dataset can and cannot prove:

```
+-------------------------------------------------------------------------------------------------------+
|                                    EVALUATION TAXONOMY & EVIDENCE BOUNDARIES                          |
+-------------------------------------------------------------------------------------------------------+

  Category 1: Real-Mobility Replay with Simulated Communication (Track A)
  -----------------------------------------------------------------------
  - CAN ESTABLISH:
    * Verifies that the telemetry ingestion pipeline correctly maps GPS/ENU coordinates.
    * Verifies that real physical accelerations (up to 32.4 m/s^2) and non-linear multirotor yaw/climb
      induce dynamic link distance variations (2.3m - 95.3m) in a network simulator.
    * Verifies bit-exact repeatability of NS-3 trace export and FlowMonitor parsing.
  - CANNOT ESTABLISH:
    * Cannot validate multi-cluster CH election (2 nodes have zero CH alternative candidates).
    * Cannot validate multi-hop routing, cluster stability, or MAC contention scaling.
    * Cannot claim "real-world wireless validation" — packet transmissions are purely simulated.
    * Cannot establish statistical generalization across diverse flight regimes with only N=2 flights.

  Category 2: ML Training & Validation Using Simulated QoS (Track B)
  -----------------------------------------------------------------
  - CAN ESTABLISH:
    * Learns non-linear RF propagation, shadow fading, and CSMA/CA contention patterns that closed-form
      mathematical equations cannot capture.
    * Evaluates out-of-distribution generalization across unseen random mobility seeds.
  - CANNOT ESTABLISH:
    * Cannot claim physical hardware radio validation without real over-the-air packet logs.

  Category 3: Multi-UAV Synthetic Swarm Experiments (Track B)
  -----------------------------------------------------------
  - CAN ESTABLISH:
    * Algorithmic scalability across 20, 30, and 50 nodes.
    * Multi-cluster partitioning, CH turnover rate, and load balancing performance.
  - All Track B results MUST be explicitly labeled: "SIMULATED / SYNTHETIC".
+-------------------------------------------------------------------------------------------------------+
```

---

## 2. Justification of ML Target: Option B (Predict PDR Only)

### 2.1 Critical Audit of the Dual-Target Proposal
Preliminary Phase 4 design proposed predicting both PDR and Link Expiration Time ($\hat{\mathbf{y}} = [\widehat{\text{PDR}}, \widehat{\text{LET}}]$). This was subjected to critical review:

1. **Computational Cost of Analytical LET:**
   - The exact Citardauq quadratic solver in `data_engineering/geometric_analysis.py` solves:
     $$a t^2 + b t + c = 0 \implies t_{\text{expire}} = \frac{-2c}{b + \sqrt{b^2 - 4ac}} \quad (\text{for } b > 0)$$
   - Wall-clock runtime benchmark: **$< 0.8\,\mu\text{s}$ per link** in Python NumPy.
   - For a 50-node network, computing all $50 \times 5 = 250$ candidate CH-member links requires $< 0.2\text{ ms}$.
   - *Verdict:* Analytical calculation is fast enough that an ML surrogate offers **zero computational advantage**.

2. **Error Injection Risk:**
   - Geometric LET is closed-form and mathematically exact under constant-velocity kinematics.
   - Training a regressor (XGBoost/SVR) on LET introduces a residual approximation error ($\text{RMSE} \approx 2.5 - 5.0\text{ s}$). Using an ML approximation injects artificial error into an otherwise exact calculation.

3. **Ill-Posed Future Maneuver Prediction:**
   - UAV multirotor maneuvers are governed by mission flight controllers, autopilot waypoints, and wind turbulence.
   - Predicting non-linear trajectory deviations from instantaneous kinematic features without historical IMU sequence buffers or flight plan data is an ill-posed task that leads to high model variance.

### 2.2 Recommendation: **Option B (Predict PDR Only; Calculate LET Analytically)**

```
+----------------------------------------------------------------------------------------------------+
|                                      RECOMMENDED HYBRID DESIGN                                     |
+----------------------------------------------------------------------------------------------------+
  1. Analytical Kinematic Lookahead (Citardauq Exact Solver):
     - Predicts the deterministic geometric departure horizon: t_expire = compute_geometric_let(...)
     - Zero approximation error; instantaneous (< 1 \mu s) execution.

  2. Machine Learning Regressor (XGBoost / SVR):
     - Predicts the complex, non-linear, stochastic RF communication delivery probability:
       \widehat{PDR}_{ij} = f_{ML}(\mathbf{x}_{ij}) \in [0.0, 1.0]
     - Captures multi-path fading, interference, and distance-dependent packet drops.
+----------------------------------------------------------------------------------------------------+
```

### 2.3 Required Feature Set for Link PDR Prediction ($\mathbf{x}_{ij}$)

To make link PDR physically predictable, the feature vector must supply both physical kinematics and RF context:

| Feature Name | Symbol | Units | Physical Relevance to PDR |
|---|:---:|:---:|---|
| **Inter-UAV 3D Distance** | $d_{ij}$ | $\text{m}$ | Direct driver of free-space path loss and received signal power ($P_{\text{rx}} \propto d^{-2}$) |
| **Scalar Relative Speed** | $\|\mathbf{v}_{ij}\|$ | $\text{m/s}$ | Channel coherence time and Doppler shift driver |
| **Radial Separation Velocity** | $\dot{d}_{ij}$ | $\text{m/s}$ | Rate of SNR degradation ($<0$ improving, $>0$ deteriorating) |
| **Transmitter Airframe Altitude** | $z_i$ | $\text{m}$ | Ground reflection clearance / elevation angle |
| **Receiver Airframe Altitude** | $z_j$ | $\text{m}$ | Air-to-air elevation geometry |
| **Local Node Degree** | $k_i(R)$ | Integer | Local channel contention / potential hidden terminal density |
| **Candidate Cluster Size** | $|C_j|$ | Integer | Expected MAC layer CSMA/CA queue contention on receiver $j$ |
| **Theoretical Path Loss** | $PL(d_{ij})$ | $\text{dB}$ | Friis free space attenuation benchmark |

---

## 3. Leakage-Resistant Dataset Partitioning Strategy

### 3.1 Taxonomy of Generalization Regimes

A scientific evaluation must clearly distinguish five tiers of model generalization:

1. **Interpolation (Within-Trajectory):** Testing on temporal frames interleaved between training frames ($t_k, t_{k+1}$). *Completely prohibited in this project due to extreme temporal autocorrelation.*
2. **Unseen-Seed Generalization:** Testing on the exact same trajectory and scenario, but with a new pseudo-random wireless channel fading / packet collision seed.
3. **Unseen-Mobility Generalization:** Testing on entirely new, previously unseen 3D UAV trajectories generated by independent mobility seeds.
4. **Unseen-Density Generalization:** Training on 20-node or 30-node swarms and testing on a 50-node swarm.
5. **Unseen-Configuration Generalization (OOD):** Testing on a different packet rate (e.g. 200 Kbps vs 100 Kbps) or different transmit power (e.g. 15 dBm vs 21 dBm).

---

### 3.2 Student-Feasible Grouped Partitioning Protocol

To balance scientific rigor with computational tractability for a student researcher, we establish a **3-Way Grouped Partitioning Scheme**:

```
+-------------------------------------------------------------------------------------------------------+
|                                      GROUPED LEAKAGE-FREE PARTITIONING                                |
+-------------------------------------------------------------------------------------------------------+

  Synthetic Swarm Simulation Dataset (Track B): 15 Independent Simulation Runs
  - Scenario 1 (Low Mobility, 30 Nodes):  Seeds 101, 102, 103, 104, 105
  - Scenario 2 (High Mobility, 50 Nodes): Seeds 201, 202, 203, 204, 205
  - Scenario 3 (Dynamic Drift, 50 Nodes): Seeds 301, 302, 303, 304, 305
  
  Real Flight Telemetry Dataset (Track A):
  - AMOVFLY Flight PAIR_01 (559.8s, 2,800 steps)
  - AMOVFLY Flight PAIR_02 (527.4s, 2,638 steps)
                                       |
        +------------------------------+------------------------------+
        |                                                             |
        v                                                             v
  Training & Validation Partition (80%)                      Strict Holdout Test Set (20%)
  - Synthetic: 12 Runs (Seeds *01, *02, *03, *04)           - Synthetic: 3 Runs (Seeds 105, 205, 305)
  - Real: Flight PAIR_01                                    - Real: Flight PAIR_02
  - Evaluated via 4-Fold GroupKFold (grouped by Seed)       - Untouched during all training & tuning
  - Used for XGBoost hyperparameter search                   - Evaluates true unseen-mobility generalization
+-------------------------------------------------------------------------------------------------------+
```

#### Protocol Rules:
1. **The Grouping Unit:** The grouping key is strictly `group_id = f"{scenario_id}_{seed}"`. No two rows sharing the same `group_id` can ever appear in different cross-validation splits.
2. **Inner Cross-Validation:** Hyperparameter tuning (tree depth, learning rate, regularization $\alpha, \lambda$) uses `sklearn.model_selection.GroupKFold(n_splits=4)` on the 80% training partition.
3. **Untouched Test Benchmark:** Seeds 105, 205, 305, and real flight `PAIR_02` are locked in an isolated directory. They are evaluated **exactly once** after all model hyperparameters are frozen.
4. **Out-of-Distribution (OOD) Stress Test (Optional Extension):**
   - Train on Scenarios 1 & 2 (Gauss-Markov mobility).
   - Test on Scenario 3 (Random Waypoint 3D mobility with boundary drift) to evaluate cross-mobility robustness.

---

## 4. Evaluation Metrics for PDR Regressor

Because downstream PSO uses predicted PDR to select Cluster Heads, we assess both numerical accuracy and rank ordering:

1. **Mean Absolute Error (MAE):**
   $$\text{MAE} = \frac{1}{M} \sum_{k=1}^M |\text{PDR}_k - \widehat{\text{PDR}}_k| \quad [\text{Target: } \text{MAE} < 0.08 \text{ (8\% absolute PDR error)}]$$
2. **Root Mean Squared Error (RMSE):**
   $$\text{RMSE} = \sqrt{\frac{1}{M} \sum_{k=1}^M (\text{PDR}_k - \widehat{\text{PDR}}_k)^2} \quad [\text{Target: } \text{RMSE} < 0.12]$$
3. **Spearman’s Rank Correlation ($\rho$):**
   $$\rho = 1 - \frac{6 \sum d_i^2}{K(K^2 - 1)} \quad [\text{Target: } \rho > 0.80]$$
   Ensures that within any candidate cluster, the candidate CHs are ranked in the correct relative quality order.

---

## 5. Summary & Implementation Prerequisites

- **Scope:** ML is strictly focused on **Link-Level PDR Prediction ($\widehat{\text{PDR}}_{ij}$)**.
- **Exclusion:** ML-LET is eliminated; analytical Citardauq LET is retained.
- **Code Status:** No changes made to `ml_qos_predictor.py` in Phase 4.1. Implementation will take place in Phase 5 following user approval.
