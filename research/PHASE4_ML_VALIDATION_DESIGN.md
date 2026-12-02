# PHASE 4 — Machine Learning Problem Formulation & Data Leakage Prevention Design

**Project:** *"An Efficient QoS-Aware Hybrid PSO–ML Framework for Adaptive Cluster Head Selection in Flying Ad-Hoc Networks (FANETs)"*  
**Document ID:** `PHASE4_ML_VALIDATION_DESIGN.md`  
**Phase:** 4 — Research, Feasibility & Experimental Design  
**Status:** **RESEARCH & DESIGN ONLY — ZERO CODE MODIFICATIONS**

---

## 1. Audit of the Existing ML Pipeline

The existing codebase contains an offline machine learning regression module in [`implementations/ml_qos_predictor.py`](file:///p:/UROP_PROJECT_G01/implementations/ml_qos_predictor.py). An audit reveals three fundamental scientific limitations:

### 1.1 Synthetic Ground-Truth Invalidation
- **Current Mechanism:** `generate_synthetic_training_data` generates 3,000 synthetic rows using uniform random sampling (`np.random.uniform`) and labels them with hand-crafted mathematical formulas:
  $$\text{target\_qos} = 0.25 E + 0.20 \text{Deg} + 0.20 \text{SNR} + 0.20 \text{LET} - 0.15 v_{\text{rel}} + \mathcal{N}(0, 0.02)$$
  $$\text{target\_let} = \text{LET}_{\text{kinematic}} \times (1.0 - 0.3 v_{\text{rel\_penalty}}) + \mathcal{N}(0, 1.5)$$
- **Audit Verdict:** The model is not learning physical wireless network dynamics or radio propagation; it is merely fitting a linear regression with noise to a pre-defined synthetic equation. Its high reported performance ($R^2 > 0.95$) is a trivial artifact of this synthetic self-consistency.

### 1.2 Feature Dimension Ambiguity
- The current 10D feature vector in `inputs/feature_extraction.py`:
  $$\mathbf{x} = [\text{Norm\_X}, \text{Norm\_Y}, \text{Norm\_Z}, \text{Speed}, E_{\text{ratio}}, \text{Degree}, \text{SNR}, v_{\text{rel}}, \text{Hist\_PDR}, \text{LET}]$$
  conflates node-level physical properties (position, speed, energy) with link-level aggregations (average SNR, relative speed to all neighbors) and historical packet statistics (`Hist_PDR` initialized arbitrarily to 0.95).

### 1.3 Absence of Validation Rigor
- The existing code performs random train-test splitting across independently drawn synthetic rows. In a dynamic FANET, consecutive temporal frames of a moving UAV are strongly autocorrelated. Random row splitting leads to catastrophic **data leakage**.

---

## 2. Refined Machine Learning Problem Formulation

In a QoS-aware FANET clustering framework, what should the ML models predict, at what granularity, and how should features be structured?

```
+-------------------------------------------------------------------------------------------------------+
|                                    HIERARCHICAL ML PREDICTION ARCHITECTURE                            |
+-------------------------------------------------------------------------------------------------------+

  Input Feature Space (Derived from Real/Simulated Kinematics + Topology)
  +----------------------------------------------------------------------------------------------------+
  | Node Level: Speed, Altitude, Residual Energy, Velocity Variance, Local Node Degree                |
  | Link Level: Inter-UAV Distance d_ij, Radial Velocity \dot{d}_ij, Geometric LET t_expire, Path Loss |
  | Cluster Level: Spatial Dispersion, Candidate Cluster Radius, Member Density                        |
  +----------------------------------------------------------------------------------------------------+
                                      |
                                      v
  Dual-Head Machine Learning Predictor (XGBoost + SVR Ensemble)
  +----------------------------------------------------------------------------------------------------+
  | Head 1: Link Reliability Regressor       | Head 2: Latency & Stability Regressor                    |
  | Target: Expected Packet Delivery Ratio   | Target: Expected End-to-End Delay / Link Lifetime        |
  | Output: \hat{PDR} \in [0.0, 1.0]         | Output: \hat{\tau} \in [0.0, \infty)                     |
  +----------------------------------------------------------------------------------------------------+
                                      |
                                      v
  Downstream Consumer: Adaptive PSO Cluster Head Selection Engine
  - Evaluates candidate CH subsets using physical QoS predictions instead of arbitrary formulas.
  - Balances predicted delivery reliability against latency and battery exhaustion.
+-------------------------------------------------------------------------------------------------------+
```

### 2.1 Prediction Targets: Decoupled Multi-Target Formulation
Rather than compressing all metrics into an arbitrary scalar "QoS score", the ML subsystem must predict two physically interpretable, orthogonal targets:

1. **Target 1: Expected Packet Delivery Ratio ($\widehat{\text{PDR}}_{ij} \in [0.0, 1.0]$)**
   - *Physical Meaning:* The probability that a cluster member $i$ can successfully transmit its telemetry/data packet to cluster head $j$ under current mobility and interference conditions.
   - *Model Type:* Gradient Boosted Trees (`xgboost.XGBRegressor` with logistic/squared error loss bounded to $[0, 1]$).
2. **Target 2: Expected Link Lifetime / Expiration Horizon ($\widehat{\text{LET}}_{ij} \in [0.0, 100.0\text{ s}]$)**
   - *Physical Meaning:* The expected duration until link breakage occurs, accounting for non-linear flight maneuvers beyond first-order kinematic extrapolation.
   - *Model Type:* Support Vector Regression (`sklearn.svm.SVR` with RBF kernel) or XGBoost.

---

### 2.2 Hierarchical Feature Architecture & Schema Migration

To support realistic simulation-derived datasets, the 10D feature vector must be restructured into a clearly scoped, hierarchical schema:

| Feature Level | Feature Name | Notation | Units / Range | Source | Physical Relevance |
|---|---|:---:|:---:|:---:|---|
| **Node-Level** | **Airframe Speed** | $s_i = \|\mathbf{v}_i\|$ | $\text{m/s}$ $[0, 50]$ | Telemetry / Ingestion | Kinetic stability of the node |
| | **Altitude (Z)** | $z_i$ | $\text{m}$ $[10, 300]$ | Telemetry / Ingestion | Air-to-ground / air-to-air clearance |
| | **Residual Energy Ratio**| $E_{\text{res}, i}$ | $[0.0, 1.0]$ | Telemetry / Model | Remaining flight endurance |
| | **Velocity Variance** | $\sigma_{v, i}^2$ | $(\text{m/s})^2$ | Rolling window ($2\text{ s}$) | Predictability of flight trajectory |
| | **Local Node Degree** | $k_i(R)$ | Integer $\ge 0$ | Topology ($d \le R$) | Candidate cluster capacity / centrality |
| **Link-Level (Pairwise)**| **3D Distance** | $d_{ij} = \|\mathbf{r}_i - \mathbf{r}_j\|$| $\text{m}$ $[0, 500]$ | Geometric Analysis | Free-space path loss driver |
| | **Relative Speed** | $v_{\text{rel}} = \|\mathbf{v}_i - \mathbf{v}_j\|$ | $\text{m/s}$ $[0, 60]$ | Geometric Analysis | Rate of coordinate divergence |
| | **Radial Velocity** | $\dot{d}_{ij} = \frac{\mathbf{r}_{ij} \cdot \mathbf{v}_{ij}}{\|\mathbf{r}_{ij}\|}$ | $\text{m/s}$ $[-\infty, +\infty]$ | Geometric Analysis | Approaching ($<0$) vs diverging ($>0$) |
| | **Geometric LET** | $t_{\text{expire}}$ | $\text{s}$ $[0, \infty)$ | Citardauq Quadratic Solver| First-order kinematic departure horizon |
| | **Estimated Path Loss** | $PL(d_{ij})$ | $\text{dB}$ $[40, 110]$ | Friis / Log-Distance | Theoretical channel attenuation |
| **Cluster-Level (Candidate)**| **Intra-Cluster Dispersion** | $\bar{d}_{\text{intra}}$ | $\text{m}$ $[0, R]$ | Topology Matrix | Average distance from CH to members |
| | **Candidate Cluster Size**| $|C_j|$ | Integer $[1, N]$ | Cluster Formation | Potential MAC channel contention load |

---

## 3. Data Leakage Analysis & Prevention Strategy

In spatio-temporal network data, standard random shuffling is scientifically invalid.

### 3.1 Taxonomy of Potential Leakage in FANET ML

1. **Temporal Autocorrelation Leakage (Consecutive Frame Leakage):**
   - *Risk:* Sampling frequency is $5\text{ Hz}$ ($\Delta t = 0.2\text{ s}$). If frame $t = 10.0\text{ s}$ is placed in the training set and frame $t = 10.2\text{ s}$ in the test set, the model memorizes the trajectory rather than learning generalizing physics.
   - *Consequence:* Artificially near-zero test error ($R^2 > 0.99$), which collapses when tested on a new flight.
2. **Scenario & Trajectory-Level Leakage:**
   - *Risk:* Splitting rows from the same flight pair (`PAIR_01`) across train and test.
   - *Consequence:* The model learns specific waypoint landmarks or room geometries rather than general relative motion.
3. **Simulation Seed Leakage:**
   - *Risk:* Using identical pseudo-random seeds ($S_{\text{sim}}$) for wireless fading in both training and test sets.
   - *Consequence:* The model memorizes exact packet collision sequences.

---

### 3.2 Proposed Leakage-Proof Validation Protocol

To eliminate data leakage, data splitting must be conducted strictly at the **Group / Scenario Level**:

```
+----------------------------------------------------------------------------------------------------+
|                                  GROUPED LEAKAGE-FREE PARTITIONING                                 |
+----------------------------------------------------------------------------------------------------+

  Dataset Collection: 20 Independent Simulation Runs Across 4 Scenarios (Seeds 101 to 120)
  +--------------------------------------------------------------------------------------------------+
  | Scenario 1 (Low Mobility):   Seeds 101, 102, 103, 104, 105                                      |
  | Scenario 2 (High Mobility):  Seeds 106, 107, 108, 109, 110                                      |
  | Scenario 3 (Dynamic Drift):  Seeds 111, 112, 113, 114, 115                                      |
  | Scenario 4 (AMOVFLY Replay): Real Flight PAIR_01, Real Flight PAIR_02                            |
  +--------------------------------------------------------------------------------------------------+
                                        |
       +--------------------------------+--------------------------------+
       |                                                                 |
       v                                                                 v
  Training & Validation Partition (80%)                          Strict Holdout Test Set (20%)
  [Seeds 101-104, 106-109, 111-114, PAIR_01]                    [Seeds 105, 110, 115, PAIR_02]
  - GroupKFold Cross-Validation (K = 4)                          - ZERO exposure during training or
  - Hyperparameter tuning, feature selection                       hyperparameter tuning.
  - Early stopping for XGBoost / SVR                             - Evaluates true out-of-distribution
                                                                   generalization across unseen flights.
+----------------------------------------------------------------------------------------------------+
```

#### Protocol Specifications:
1. **Hold-Out Real Flight (`PAIR_02`):** `PAIR_01` (559.8s) is allocated to training/validation; `PAIR_02` (527.4s) is held out as an unseen real flight benchmark.
2. **Hold-Out Simulation Seeds:** For synthetic experiments, seeds are grouped. 4 independent seeds per scenario for training, 1 complete independent seed held out strictly for final evaluation.
3. **GroupKFold (K=4):** During model development, cross-validation folds group all rows by `sim_run_id` or `flight_id`. All rows belonging to an entire run are either entirely in the training fold or entirely in the validation fold.

---

## 4. Evaluation Metrics for ML Regressors

Because downstream Adaptive PSO uses ML predictions to **rank** candidate Cluster Heads, evaluation must assess both scalar accuracy and ranking fidelity:

### 4.1 Numerical Accuracy Metrics
1. **Mean Absolute Error (MAE):**
   $$\text{MAE} = \frac{1}{N} \sum_{i=1}^N |y_i - \hat{y}_i|$$
   Directly interpretable in target units (e.g., MAE of PDR in $\%$, MAE of LET in seconds).
2. **Root Mean Squared Error (RMSE):**
   $$\text{RMSE} = \sqrt{\frac{1}{N} \sum_{i=1}^N (y_i - \hat{y}_i)^2}$$
   Penalizes large outlier errors, critical for avoiding catastrophic link breakages.
3. **Coefficient of Determination ($R^2$):**
   $$R^2 = 1 - \frac{\sum (y_i - \hat{y}_i)^2}{\sum (y_i - \bar{y})^2}$$
   Evaluated strictly on held-out scenario test sets.

### 4.2 Downstream Ranking Fidelity Metrics
1. **Spearman’s Rank Correlation Coefficient ($\rho$):**
   $$\rho = 1 - \frac{6 \sum d_k^2}{K(K^2 - 1)}$$
   Measures whether the ML model ranks candidate nodes in the correct relative order of QoS quality within a candidate cluster. If $\rho > 0.85$, PSO will select the correct optimal Cluster Head even if absolute scalar calibration has a slight offset.
2. **Top-K Selection Accuracy:**
   $$\text{Acc}@K = \frac{|\text{Top}_K(\hat{\mathbf{y}}) \cap \text{Top}_K(\mathbf{y})|}{K}$$
   Directly measures whether the $K$ nodes predicted to have the highest QoS match the actual top $K$ nodes identified by simulator ground truth.

---

## 5. Summary & Implementation Prerequisites

- **Code Preservation:** The existing `MLQoSPredictor` class in `ml_qos_predictor.py` remains unmodified during Phase 4.
- **Prerequisite for Phase 5:** In Phase 5, `MLQoSPredictor.train_offline()` will be refactored to ingest `simulated_fanet_qos_dataset.csv` instead of calling `generate_synthetic_training_data()`.
