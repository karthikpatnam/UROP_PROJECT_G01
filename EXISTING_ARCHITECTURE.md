# Existing Architecture Document: FANET Hybrid PSO–ML Framework

**Document Version:** 1.0  
**Status:** Audit Baseline  
**Project:** An Efficient QoS-Aware Hybrid PSO–ML Framework for Adaptive Cluster Head Selection in FANETs  
**Scope:** Structural, algorithmic, and mathematical architecture of the codebase as of November 22, 2026.

---

## 1. High-Level Architecture Overview

The system is structured as an end-to-end modular pipeline partitioned into three core packages:
1. **`inputs/` (Stage 1):** 3D Spatial Environment, Gauss-Markov Mobility Modeling, Physical Wireless Channel, and 10D Spatio-Temporal Feature Extraction.
2. **`implementations/` (Stage 2):** Algorithmic Intelligence (Hybrid XGBoost + SVR Link Expiration Time Predictor, Dynamic Adaptive Weighting Evaluator, Adaptive Particle Swarm Optimizer, 3D Group Mobility Clustering Engine) and Network Resources (NS-3 C++ simulation & trace validation).
3. **`outputs/` (Stage 3):** Performance Benchmarking against 5 literature baseline schemes, high-resolution publication plot generation, and quantitative results reporting.

```mermaid
graph TD
    subgraph S1["STAGE 1: INPUT SYSTEM (inputs/)"]
        direction TB
        E1["FANETInputConfig<br>(Area: 1000x1000x300m, N=50)"]
        E2["UAVNode<br>(Pos, Vel, Residual Battery, Range)"]
        E3["GaussMarkov3DMobility<br>(Memory α=0.75, v=10-50 m/s)"]
        E4["Physical Channel & Radio Model<br>(Friis Path Loss, SNR, Adaptive P_tx)"]
        E5["FeatureExtractor<br>(10D Spatio-Temporal Feature Matrix)"]
        E1 --> E2 --> E3 --> E4 --> E5
    end

    subgraph S2["STAGE 2: IMPLEMENTATIONS & RESOURCES (implementations/)"]
        direction TB
        M1["Phase 1: MLQoSPredictor<br>(Hybrid XGBoost + SVR Ensemble)"]
        M2["Phase 2: QoSFitnessEvaluator<br>(Dynamic Weighting: w_energy, w_dist, w_let, w_mob)"]
        M3["Phase 2: PSOClusterHeadOptimizer<br>(APSO: w(t): 0.9->0.4, c1, c2, Diversity Clamping)"]
        M4["Phase 3: ClusterFormationEngine<br>(3D Group Mobility S_ij + Event Triggers)"]
        M5["Resources: NS3TraceValidator & Exporter<br>(fanet_ns3_simulation.trace)"]
        M1 --> M2 --> M3 --> M4 --> M5
    end

    subgraph S3["STAGE 3: OUTPUT SYSTEM (outputs/)"]
        direction TB
        O1["PerformanceEvaluator<br>(Benchmarks vs Papers 1 to 5 across 50-1000 UAVs)"]
        O2["5 High-Resolution Publication Plots<br>(Throughput, Delay, PDR, Energy, Lifetime)"]
        O3["Quantitative Comparative Results Table"]
        O1 --> O2
        O1 --> O3
    end

    S1 -->|"Feature Matrix (N x 10) & Distance Matrix"| S2
    S2 -->|"Elected CHs, Clusters, Event Logs & Traces"| S3
```

---

## 2. Component-by-Component Data Flow & Interfaces

### 2.1 Stage 1: Input System (`inputs/`)
- **`FANETInputConfig` (`inputs/input_system.py`):**
  - Defines spatial boundaries: $X \in [0, 1000]\text{m}, Y \in [0, 1000]\text{m}, Z \in [30, 300]\text{m}$.
  - Sets radio parameters: Carrier frequency $f_c = 2.4\text{ GHz}$, Bandwidth $B = 1.0\text{ MHz}$.
  - Sets mobility parameters: Gauss-Markov memory $\alpha = 0.75$, mean speed $\bar{v} = 25\text{ m/s}$, std $= 5\text{ m/s}$.
  - Sets radio energy constants: Circuit electronics $E_{elec} = 50\text{ nJ/bit}$, free-space amp $\epsilon_{fs} = 10\text{ pJ/bit/m}^2$, multipath amp $\epsilon_{mp} = 0.0013\text{ pJ/bit/m}^4$.
- **`UAVNode` & `FANETEnvironment` (`inputs/uav_network.py`):**
  - Manages $N$ node objects with dynamic 3D positions $\mathbf{p}_i(t)$ and velocity vectors $\mathbf{v}_i(t)$.
  - Calculates $N \times N$ Euclidean distance matrix:
    $$d_{ij} = \|\mathbf{p}_i - \mathbf{p}_j\| = \sqrt{(x_i - x_j)^2 + (y_i - y_j)^2 + (z_i - z_j)^2}$$
  - Computes dynamic transmission power and range based on local neighbor density:
    $$P_{tx} = \max\left(10.0, \min\left(24.0, 21.0 - 10\log_{10}(1.0 + 0.5 \cdot \text{density})\right)\right) \text{ dBm}$$
    $$R = \max\left(100.0, \min\left(400.0, 300.0 \cdot 10^{(P_{tx} - 21.0)/20.0}\right)\right) \text{ m}$$
- **`FeatureExtractor` (`inputs/feature_extraction.py`):**
  - Produces an $N \times 10$ feature matrix where column indices represent:
    0. `Norm_X`: $x_i / 1000.0$
    1. `Norm_Y`: $y_i / 1000.0$
    2. `Norm_Z`: $z_i / 300.0$
    3. `Speed`: $\|\mathbf{v}_i\|$ (m/s)
    4. `Residual_Energy_Ratio`: $E_{res, i} / E_{0, i} \in [0, 1]$
    5. `Node_Degree`: Count of neighbors within transmission range $R_i$
    6. `Avg_Neighbor_SNR`: Mean SNR in dB to active neighbors
    7. `Relative_Speed`: Mean relative speed wrt neighbors ($\|\mathbf{v}_i - \mathbf{v}_j\|$)
    8. `Historical_PDR`: Baseline Packet Delivery Ratio ($0.95$)
    9. `Avg_Neighbor_LET`: Average 3D Kinematic Link Expiration Time (seconds)

---

### 2.2 Stage 2: Algorithmic Implementations (`implementations/`)

```mermaid
sequenceDiagram
    autonumber
    participant Input as Stage 1 (InputSystem)
    participant ML as Phase 1 (MLQoSPredictor)
    participant Weight as Phase 2 (DynamicWeighting)
    participant APSO as Phase 2 (PSOOptimizer)
    participant Cluster as Phase 3 (ClusterFormation)
    participant Monitor as Phase 3 (ReClusteringMonitor)

    Input->>ML: Pass Feature Matrix (N x 10)
    Note over ML: Train XGBoost + SVR offline<br/>Predict QoS & LET online
    ML-->>APSO: Return predicted QoS scores & predicted LETs
    Input->>Weight: Pass Feature Matrix (Speeds, Rel_Speeds, Energies)
    Note over Weight: Compute σ_v^2 & E_bar<br/>Adjust w_energy, w_dist, w_let, w_mob
    Weight-->>APSO: Pass active dynamic weights
    Note over APSO: 30 particles, 50 iterations<br/>Decaying w(t), c1, c2 & Diversity Clamping
    APSO-->>Cluster: Return optimal Cluster Head IDs
    Input->>Cluster: Pass UAV Node objects & positions
    Note over Cluster: Compute S_ij (Proximity, Speed, Cosine Sim)<br/>Assign CMs to CHs
    Cluster-->>Monitor: Initial Cluster Mapping
    loop Dynamic Time Steps
        Monitor->>Monitor: Check Battery < 20% | LET < 3s | Δv > 25m/s
        opt Event Trigger Fired
            Monitor->>APSO: Re-run Adaptive Optimization
        end
    end
```

#### Detailed Algorithmic Mechanics:
1. **Phase 1 ML Regression (`implementations/ml_qos_predictor.py`):**
   - Synthesizes 3,500 training samples via `generate_synthetic_training_data()`.
   - Scaler: `StandardScaler`.
   - Models: `xgb.XGBRegressor(n_estimators=100, max_depth=5)` and `SVR(kernel='rbf', C=10.0)`.
   - Output: Predicted QoS scores $\in [0, 1]$ and predicted LET values $\in [0, 100]\text{s}$.
2. **Phase 2 Dynamic Adaptive Weighting (`implementations/fitness_evaluator.py`):**
   - Measures real-time velocity variance $\sigma_v^2 = \text{Var}(Speed) + \text{Var}(Rel\_Speed)$.
   - Calculates operational multipliers:
     $$\mu_{\text{mob}} = 1.0 + \min(2.0, \sigma_v^2 / 50.0), \quad \mu_{\text{energy}} = 1.0 + 1.5(1.0 - \bar{E})$$
   - Scales weights:
     $$w_k(t) = \frac{\tilde{w}_k(t)}{\sum \tilde{w}_m(t)}$$
     where $\tilde{w}_{\text{energy}} = 0.25\mu_{\text{energy}}$, $\tilde{w}_{\text{dist}} = 0.25$, $\tilde{w}_{\text{let}} = 0.25\mu_{\text{mob}}$, $\tilde{w}_{\text{mob}} = 0.25\mu_{\text{mob}}$.
3. **Phase 2 Adaptive PSO Search (`implementations/pso_optimizer.py`):**
   - Swarm Size: $P = 30$ particles; Maximum iterations: $T_{\max} = 50$.
   - Particle encoding: continuous vector $\mathbf{X}_p \in [0, 1]^N$.
   - CH selection mapping: indices of top $K$ largest position coordinates.
   - Dynamic parameter decay:
     $$w(t) = 0.9 - 0.5 \frac{t}{T_{\max}}, \quad c_1(t) = 2.0 - 1.5 \frac{t}{T_{\max}}, \quad c_2(t) = 0.5 + 1.5 \frac{t}{T_{\max}}$$
   - Swarm Diversity Clamping:
     $$I_{\text{div}}(t) = \frac{1}{P}\sum_{p=1}^P \|\mathbf{X}_p - \bar{\mathbf{X}}\|$$
     If $I_{\text{div}}(t) < 0.05$, $w(t) \leftarrow \min(0.9, w(t) + 0.25)$.
4. **Phase 3 3D Group Mobility Cluster Formation (`implementations/cluster_formation.py`):**
   - 3D similarity between member $i$ and candidate CH $j$:
     $$S_{ij} = 0.4 \left(\frac{1}{1 + d_{ij}/100.0}\right) + 0.3 \left(1.0 - \frac{|v_i - v_j|}{\max(v_i, v_j)}\right) + 0.3 \left(\frac{1}{2}\left(\frac{\mathbf{v}_i \cdot \mathbf{v}_j}{\|\mathbf{v}_i\|\|\mathbf{v}_j\|} + 1\right)\right)$$
   - Member assignment rule: $\arg\max_j [0.5 S_{ij} + 0.5 \widehat{QoS}_j]$.
5. **Phase 3 Event-Driven Re-Clustering Monitor:**
   - Triggers re-election if:
     1. $E_{\text{res, CH}} < 0.20$
     2. $\widehat{LET}_{ij} < 3.0\text{ s}$ and $d_{ij} > 50\text{ m}$
     3. $\|\mathbf{v}_{\text{CH}} - \mathbf{v}_{\text{CM}}\| > 25.0\text{ m/s}$
     4. Coverage loss $> 30\%$ of members

---

### 2.3 Stage 3: Output System (`outputs/`)
- **`PerformanceEvaluator` (`outputs/performance_evaluation.py`):**
  - Generates comparative data for 6 schemes:
    1. `Proposed_Hybrid_PSO_ML`
    2. `Paper1_Standard_PSO`
    3. `Paper2_Pure_ML`
    4. `Paper3_Fixed_Weights`
    5. `Paper4_MFO`
    6. `Paper5_GWO_PSO`
  - Evaluates metrics across $N \in [50, 100, 200, 400, 600, 800, 1000]$ nodes:
    * Throughput (Kbps)
    * Transmission Delay (seconds)
    * Packet Delivery Ratio (PDR %)
    * Network Energy Efficiency (%)
    * Cluster Head Lifetime (seconds)
  - Plots and saves publication-quality 300 DPI figures to `outputs/plots/` and synchronizes to `output_plots/`.

---

## 3. Mathematical Models Implemented

### 3.1 3D Gauss-Markov Mobility Model
$$v_x(t) = \alpha v_x(t-1) + (1-\alpha)\bar{v}_x + \sqrt{1-\alpha^2} w_{x}(t)$$
$$v_y(t) = \alpha v_y(t-1) + (1-\alpha)\bar{v}_y + \sqrt{1-\alpha^2} w_{y}(t)$$
$$v_z(t) = \alpha v_z(t-1) + (1-\alpha)\bar{v}_z + \sqrt{1-\alpha^2} w_{z}(t)$$
where $\alpha = 0.75$, $w \sim \mathcal{N}(0, \sigma^2)$, with boundary reflection margins at $50\text{ m}$.

### 3.2 Friis Free-Space Path Loss & SNR
$$FSPL(d) = 20\log_{10}(d) + 20\log_{10}(f_c) + 20\log_{10}\left(\frac{4\pi}{c}\right) \text{ dB}$$
$$P_{rx}(d) = P_{tx} - FSPL(d) \text{ dBm}$$
$$SNR = P_{rx}(d) - N_{floor} \text{ dB}, \quad N_{floor} = -174 + 10\log_{10}(B) \text{ dBm}$$

### 3.3 3D Kinematic Link Expiration Time (LET)
$$\Delta\mathbf{p} = \mathbf{p}_i - \mathbf{p}_j, \quad \Delta\mathbf{v} = \mathbf{v}_i - \mathbf{v}_j$$
$$a = \|\Delta\mathbf{v}\|^2, \quad b = 2(\Delta\mathbf{p} \cdot \Delta\mathbf{v}), \quad c = \|\Delta\mathbf{p}\|^2 - R^2$$
$$LET_{ij} = \frac{-b + \sqrt{b^2 - 4ac}}{2a} \quad (\text{if } b^2 - 4ac \ge 0, a > 0)$$
