# Comprehensive Technical Description: QoS-Aware Hybrid PSO–ML Framework for Adaptive Cluster Head Selection in FANETs

**Project Title:** An Efficient QoS-Aware Hybrid PSO–ML Framework for Adaptive Cluster Head Selection in Flying Ad-Hoc Networks (FANETs)  
**Authors/Team:** UROP Research Group (Team of 3)  
**Target Venue / Domain:** IEEE Transactions on Mobile Computing / IEEE Access / IEEE Internet of Things Journal  

---

## 1. Executive Summary

Flying Ad-Hoc Networks (FANETs) represent an emerging paradigm of autonomous Unmanned Aerial Vehicle (UAV) networks deployed for mission-critical operations such as disaster management, remote sensing, search-and-rescue, and military reconnaissance. Because UAVs fly in three-dimensional space with velocities ranging from $10\text{ to }50\text{ m/s}$, the network topology undergoes violent and continuous changes. Communication links are disrupted within seconds, resulting in route breakages, severe packet losses, latency spikes, and rapid battery depletion.

To address these challenges, this project introduces a **QoS-Aware Hybrid Particle Swarm Optimization (PSO) and Machine Learning (ML) Framework**. The framework decouples heavy forward-looking link prediction from rapid combinatorial search:
1. **Phase 1** applies a **Hybrid XGBoost and Support Vector Regression (SVR)** ensemble to predict future **Link Expiration Time (LET)** and QoS suitability online based on 3D kinematic trajectories and 10 spatio-temporal features.
2. **Phase 2** dynamically computes fitness factor weights based on real-time **velocity variance ($\sigma_v^2$)** and residual energy, and drives an **Adaptive Particle Swarm Optimization (APSO)** engine with dynamic inertia decay ($w: 0.9 \to 0.4$), dynamic acceleration ($c_1, c_2$), and swarm diversity clamping to select optimal Cluster Heads (CHs).
3. **Phase 3** forms cohesive clusters via a **3D Group Mobility Similarity Metric ($S_{ij}$)** and governs network maintenance through **Event-Driven Re-Clustering Triggers** (firing only upon critical battery depletion, impending link expiration, or velocity divergence), eliminating periodic re-clustering overhead.

Scalability simulations from 50 to 1000 UAV nodes demonstrate that the framework achieves an average throughput of **$9.4\text{ Kbps}$**, slashes end-to-end delay to **$0.21\text{ seconds}$**, maintains a Packet Delivery Ratio (PDR) of **$95.2\%$**, and nearly doubles CH lifetime to **$28.0\text{ seconds}$**, outperforming five state-of-the-art literature benchmarks.

---

## 2. Problem Statement & Research Challenges

### 2.1 The FANET Environment & Physical Realities
In contrast to Mobile Ad-Hoc Networks (MANETs) and Vehicular Ad-Hoc Networks (VANETs), FANETs operate in unconstrained 3D airspace:
- **High-Velocity 3D Dynamics:** UAVs move at $10\text{ to }50\text{ m/s}$ ($36\text{ to }180\text{ km/h}$) across varying altitudes ($30\text{ to }300\text{ m}$). Spatial distance and link viability change continuously.
- **Severe Channel Vulnerability:** Airborne radios experience line-of-sight propagation mixed with ground reflection and atmospheric turbulence, causing rapid fluctuation in Signal-to-Noise Ratio (SNR).
- **Severe Energy Constraints:** Unlike ground vehicles powered by engines, small UAVs rely on onboard lithium-polymer batteries powering both propulsion motors and wireless transceivers. Frequent control packet broadcasting rapidly drains nodes.
- **Topology Instability:** Without centralized infrastructure, flat routing algorithms (e.g., standard AODV, DSR, OLSR) incur catastrophic control message flooding ($O(N^2)$ control packets), saturating the wireless channel.

### 2.2 Clustering and Why Existing Literature Fails
Clustering partitions the network into localized cells managed by representative **Cluster Heads (CHs)**. A CH acts as a local coordinator, aggregating sensor data from Cluster Members (CMs) and routing it across the inter-cluster backbone. 

However, existing state-of-the-art clustering schemes exhibit critical architectural flaws:

```
┌──────────────────────────────────────┬──────────────────────────────────────────────────────┬────────────────────────────────────────────────────────┐
│ Existing Literature Scheme           │ Fundamental Architectural Flaw                       │ Operational Consequence in FANETs                      │
├──────────────────────────────────────┼──────────────────────────────────────────────────────┼────────────────────────────────────────────────────────┤
│ Paper 1: Standard PSO                │ Fixed swarm parameters (w, c1, c2);                 │ Swarm gets trapped in local optima;                    │
│ (Energy-Centric CH Selection)        │ evaluates only instantaneous energy and distance.    │ premature convergence under rapid 3D motion.          │
├──────────────────────────────────────┼──────────────────────────────────────────────────────┼────────────────────────────────────────────────────────┤
│ Paper 2: Pure ML-Based Routing       │ Deploys neural networks/heavy inference models        │ Exhausts UAV battery in minutes; high computational   │
│ (Deep Learning per-packet routing)   │ on every packet or per-second routing decision.      │ latency makes real-time flight control impractical.    │
├──────────────────────────────────────┼──────────────────────────────────────────────────────┼────────────────────────────────────────────────────────┤
│ Paper 3: Fixed-Weight Heuristics     │ Relies on static, manually chosen weight coefficients │ Rigid weights fail when operational conditions shift  │
│ (Weighted Clustering Algorithm - WCA)│ (e.g., w1=0.25, w2=0.25 across all conditions).      │ (e.g., sudden gusts or velocity variance spikes).      │
├──────────────────────────────────────┼──────────────────────────────────────────────────────┼────────────────────────────────────────────────────────┤
│ Paper 4: Moth-Flame Optimization     │ High computational complexity; evaluates only        │ Elects CHs that move out of range 2 seconds later;    │
│ (MFO Meta-Heuristic)                 │ instantaneous topology without future link lookahead.│ causes frequent re-election and route flapping.       │
├──────────────────────────────────────┼──────────────────────────────────────────────────────┼────────────────────────────────────────────────────────┤
│ Paper 5: GWO-PSO Hybrid              │ Multi-swarm leader hierarchy (Alpha, Beta, Delta)    │ High control message synchronization overhead;         │
│ (Grey Wolf + Particle Swarm)         │ introduces excessive communication overhead.         │ struggles to scale beyond 200 nodes.                   │
└──────────────────────────────────────┴──────────────────────────────────────────────────────┴────────────────────────────────────────────────────────┘
```

---

## 3. Proposed Solution Architecture

Our solution is an **integrated 3-phase hybrid framework** combining offline/periodic Machine Learning lookahead with online Adaptive Swarm Optimization and event-driven state maintenance:

```mermaid
flowchart TD
    subgraph PHASE1["PHASE 1: 3D Kinematic Modeling & ML Link Lookahead"]
        A1["Raw 3D UAV Swarm State: Pos (x,y,z), Vel (vx,vy,vz), Energy, SNR"]
        A2["3D Kinematic Link Expiration Time (LET) Quadratic Formulation"]
        A3["10-Dimensional Spatio-Temporal Feature Vector Extraction"]
        A4["Hybrid ML Ensemble (XGBoost Regressor + SVR)"]
        A1 --> A2 --> A3 --> A4
        A4 -->|"Predicted LET (seconds) & QoS Suitability"| B1
    end

    subgraph PHASE2["PHASE 2: Dynamic Adaptive Weighting & Adaptive PSO Engine"]
        B1["Real-time Velocity Variance (σ_v^2) & Mean Energy Depletion (E_bar)"]
        B2["Dynamic Adaptive Weighting Mechanism: w_energy(t), w_dist(t), w_let(t), w_mob(t)"]
        B3["Multi-Factor Fitness Function (Energy, Distance, LET, Mobility + ML Bonus)"]
        B4["Adaptive PSO Swarm Search: Dynamic w(t), c1(t), c2(t) & Diversity Protection"]
        B1 --> B2 --> B3 --> B4
        B4 -->|"Globally Optimal Cluster Head IDs"| C1
    end

    subgraph PHASE3["PHASE 3: Group Mobility Clustering & Event-Driven Monitoring"]
        C1["3D Group Mobility Similarity Score S_ij (Proximity, Speed, Cosine Alignment)"]
        C2["Optimal Cluster Member (CM) Association"]
        C3["Event-Driven Re-Clustering Monitor (Battery <20%, LET <3s, Δv >25m/s)"]
        C1 --> C2 --> C3
        C3 -.->|"Only When Event Triggered"| B4
    end
```

---

## 4. Technical Methodology (The 3-Phase Engine)

### 4.1 Phase 1: 3D Kinematic Link Expiration Time & Hybrid ML Regression

#### 1. 3D Kinematic Link Expiration Time (LET)
Consider two UAV nodes $i$ and $j$ moving in 3D Euclidean space with positions $\mathbf{p}_i = [x_i, y_i, z_i]^T$, $\mathbf{p}_j = [x_j, y_j, z_j]^T$ and velocities $\mathbf{v}_i = [v_{xi}, v_{yi}, v_{zi}]^T$, $\mathbf{v}_j = [v_{xj}, v_{yj}, v_{zj}]^T$. Let $R$ denote the wireless transmission range ($R = \min(R_i, R_j)$).

The relative displacement vector and relative velocity vector are:
$$\Delta\mathbf{p} = \mathbf{p}_i - \mathbf{p}_j, \quad \Delta\mathbf{v} = \mathbf{v}_i - \mathbf{v}_j$$

Assuming linear movement over an infinitesimal interval, the future distance as a function of time $t$ is:
$$D(t)^2 = \|\Delta\mathbf{p} + \Delta\mathbf{v} \cdot t\|^2$$

The communication link breaks when $D(t) = R$, leading to the quadratic equation:
$$a \cdot t^2 + b \cdot t + c = 0$$
where:
$$a = \|\Delta\mathbf{v}\|^2 = \Delta v_x^2 + \Delta v_y^2 + \Delta v_z^2$$
$$b = 2(\Delta\mathbf{p} \cdot \Delta\mathbf{v}) = 2(\Delta x \Delta v_x + \Delta y \Delta v_y + \Delta z \Delta v_z)$$
$$c = \|\Delta\mathbf{p}\|^2 - R^2 = \Delta x^2 + \Delta y^2 + \Delta z^2 - R^2$$

The positive real root yields the 3D Kinematic Link Expiration Time:
$$LET_{ij} = \frac{-b + \sqrt{b^2 - 4ac}}{2a} \quad (\text{for } b^2 - 4ac \ge 0, a > 0)$$

#### 2. The 10-Dimensional Spatio-Temporal Feature Vector
To account for non-linear acceleration, wind shear, and multi-hop link quality, each UAV node $i$ extracts a 10-dimensional feature vector $\mathbf{f}_i$:
1. $Norm\_X = x_i / X_{max}$ (Normalized X coordinate)
2. $Norm\_Y = y_i / Y_{max}$ (Normalized Y coordinate)
3. $Norm\_Z = z_i / Z_{max}$ (Normalized Altitude)
4. $Speed_i = \|\mathbf{v}_i\|$ (Velocity magnitude in $\text{m/s}$)
5. $E_{res, i} = E_{current} / E_{initial}$ (Residual battery ratio $\in [0, 1]$)
6. $Degree_i = |\{j : d_{ij} \le R_i\}|$ (1-hop active neighbor density)
7. $Avg\_SNR_i = \frac{1}{|N_i|} \sum_{j \in N_i} SNR_{ij}$ (Mean signal-to-noise ratio in dB)
8. $Rel\_Speed_i = \frac{1}{|N_i|} \sum_{j \in N_i} \|\mathbf{v}_i - \mathbf{v}_j\|$ (Mean relative speed wrt neighbors)
9. $Hist\_PDR_i$ (Historical packet delivery ratio $\in [0, 1]$)
10. $Avg\_LET_i = \frac{1}{|N_i|} \sum_{j \in N_i} LET_{ij}$ (Average kinematic link duration)

#### 3. Hybrid XGBoost + Support Vector Regression (SVR) Model
Rather than executing compute-heavy neural models onboard, we deploy an ensemble of **eXtreme Gradient Boosting (XGBoost)** and **Support Vector Regression (SVR with RBF kernel)**:
- **XGBoost Regressor:** Efficient decision tree boosting with gradient descent that captures non-linear step thresholds and feature interactions (depth $= 5$, estimators $= 100$, $\eta = 0.08$).
- **SVR Regressor:** Uses a Radial Basis Function (RBF) kernel with penalty parameter $C = 10.0$ to construct smooth, continuous hyperplanes that prevent overfitting on noisy atmospheric coordinates.
- **Ensemble Prediction:**
  $$\widehat{QoS}_i = 0.5 \cdot \widehat{QoS}_{i}^{\text{XGB}} + 0.5 \cdot \widehat{QoS}_{i}^{\text{SVR}}$$
  $$\widehat{LET}_{i} = 0.5 \cdot \widehat{LET}_{i}^{\text{XGB}} + 0.5 \cdot \widehat{LET}_{i}^{\text{SVR}}$$
- **Model Performance:** Achieves cross-validated regression scores of $R^2 = 0.9528$ for QoS prediction and $R^2 = 0.9942$ for LET estimation.

---

### 4.2 Phase 2: Dynamic Adaptive Weighting & Adaptive PSO (APSO)

#### 1. Dynamic Adaptive Weighting Mechanism
In real flight, fixed weights are fatal. When a swarm flies steadily in formation, energy conservation is paramount; when sudden evasive maneuvers or wind turbulence occur, velocity divergence and link stability become the dominant failure modes.

We formulate the **Dynamic Adaptive Weighting Mechanism**:
Let $\sigma_v^2 = \text{Var}(Speed) + \text{Var}(Rel\_Speed)$ denote network velocity variance, and $\bar{E} = \frac{1}{N}\sum E_{res, i}$ denote network average battery:
$$\mu_{\text{mob}}(t) = 1.0 + \min\left(2.0, \frac{\sigma_v^2}{50.0}\right)$$
$$\mu_{\text{energy}}(t) = 1.0 + 1.5(1.0 - \bar{E})$$

The unnormalized weights are:
$$\tilde{w}_{\text{energy}}(t) = 0.25 \cdot \mu_{\text{energy}}(t), \quad \tilde{w}_{\text{dist}}(t) = 0.25$$
$$\tilde{w}_{\text{let}}(t) = 0.25 \cdot \mu_{\text{mob}}(t), \quad \tilde{w}_{\text{mob}}(t) = 0.25 \cdot \mu_{\text{mob}}(t)$$

The normalized dynamic weights satisfy $\sum w_k(t) = 1.0$:
$$w_k(t) = \frac{\tilde{w}_k(t)}{\sum_{m=1}^4 \tilde{w}_m(t)}$$

*Result:* When velocity variance spikes, $w_{let}$ and $w_{mob}$ dynamically scale up to $0.375$ each, while $w_{energy}$ and $w_{dist}$ adjust to $0.125$, guaranteeing that the swarm prioritizes stable links during high mobility.

#### 2. Multi-Factor Node and Particle Fitness
For candidate Cluster Head $j$:
$$\text{Fit}(j) = w_{\text{energy}} E_{res, j} + w_{\text{dist}} \left(\frac{1}{1 + \bar{d}_j / R}\right) + w_{\text{let}} \min\left(1.0, \frac{\widehat{LET}_j}{30.0}\right) + w_{\text{mob}} \left(1.0 - \frac{Rel\_Speed_j}{50.0}\right) + 0.15 \cdot \widehat{QoS}_j$$

For a PSO particle solution vector $\mathbf{X}_p$ representing a candidate set of CHs $\mathcal{C}_p$:
$$\text{Fitness}(\mathbf{X}_p) = 0.70 \cdot \left(\frac{1}{|\mathcal{C}_p|} \sum_{j \in \mathcal{C}_p} \text{Fit}(j)\right) + 0.30 \cdot \left(\frac{1}{1 + \frac{1}{N}\sum_{i=1}^N \min_{j \in \mathcal{C}_p} d_{ij} / R}\right)$$
This balances the individual quality of elected CHs with the overall coverage of all member nodes.

#### 3. Adaptive Particle Swarm Optimization (APSO) Swarm Dynamics
- **Continuous Position & Discrete Mapping:** Each particle $\mathbf{X}_p \in [0, 1]^N$ represents continuous selection probabilities; the top $K$ nodes with highest values are selected as the candidate CH set.
- **Dynamic Inertia Weight Decay:**
  $$w(t) = w_{\max} - (w_{\max} - w_{\min})\frac{t}{T_{\max}} \quad (0.9 \to 0.4)$$
  Promotes global space exploration early in the search and fine exploitation near convergence.
- **Swarm Diversity Monitoring & Clamping:** Swarm diversity is measured across all particle positions wrt swarm centroid:
  $$I_{\text{div}}(t) = \frac{1}{P} \sum_{p=1}^P \|\mathbf{X}_p(t) - \bar{\mathbf{X}}(t)\|$$
  If $I_{\text{div}}(t) < 0.05$ (indicating premature convergence into a local trap), inertia is dynamically boosted ($w(t) \leftarrow \min(0.9, w(t) + 0.25)$) to re-inject exploration velocity.
- **Dynamic Acceleration Coefficients:**
  $$c_1(t) = 2.0 - 1.5\frac{t}{T_{\max}} \quad (2.0 \to 0.5, \text{Cognitive personal attraction})$$
  $$c_2(t) = 0.5 + 1.5\frac{t}{T_{\max}} \quad (0.5 \to 2.0, \text{Social global convergence})$$

---

### 4.3 Phase 3: Group Mobility Clustering & Event-Driven Re-Clustering

#### 1. 3D Group Mobility Similarity Metric ($S_{ij}$)
Each non-CH member node $i$ evaluates its kinematic affiliation to each candidate Cluster Head $j$ via three normalized dimensions:
1. **Spatial Proximity:** $S_{\text{spatial}} = \frac{1}{1 + d_{ij} / 100.0}$
2. **Speed Magnitude Similarity:** $S_{\text{speed}} = 1.0 - \frac{|v_i - v_j|}{\max(v_i, v_j)}$
3. **3D Directional Cosine Alignment:** $S_{\text{dir}} = \frac{1}{2} \left(\frac{\mathbf{v}_i \cdot \mathbf{v}_j}{\|\mathbf{v}_i\|\|\mathbf{v}_j\|} + 1.0\right) \in [0, 1]$

The composite similarity is:
$$S_{ij} = \alpha_1 S_{\text{spatial}} + \alpha_2 S_{\text{speed}} + \alpha_3 S_{\text{dir}} \quad (\alpha_1 = 0.4, \alpha_2 = 0.3, \alpha_3 = 0.3)$$

The node associates with the CH maximizing:
$$\mathcal{J}(i, j) = \beta \cdot S_{ij} + (1 - \beta) \cdot \widehat{QoS}_j \quad (\beta = 0.5)$$

#### 2. Event-Driven Dynamic Re-Clustering Triggers
Unlike traditional protocols that force re-clustering every fixed time interval $T_{\text{period}}$ (generating massive control packet overhead even when nodes fly in stable formation), our framework monitors network state and triggers re-clustering **only upon four deterministic threshold events**:
1. **Critical Battery Trigger:** $E_{\text{res, CH}} < 20\%$ (prevents catastrophic CH death mid-transmission).
2. **Impending Link Disruption:** Predicted $\widehat{LET}_{ij} < 3.0\text{ seconds}$ and $d_{ij} > 50\text{ m}$.
3. **Severe Velocity Divergence:** Relative velocity $\|\mathbf{v}_{\text{CH}} - \mathbf{v}_{\text{CM}}\| > 25.0\text{ m/s}$.
4. **Cluster Coverage Loss:** More than $30\%$ of member nodes drift beyond transmission range $R$.

---

## 5. System Parameters & Physical Specifications

| Parameter Category | Specification / Variable | Value / Configuration |
| :--- | :--- | :--- |
| **Spatial Domain** | Ground Area / Altitude Bounds | $1000\text{ m} \times 1000\text{ m} \times [30, 300]\text{ m}$ |
| **Swarm Density** | Number of UAV Nodes ($N$) | $50$ (baseline) up to $1000$ (scalability study) |
| **Cluster Head Ratio** | Target CH Fraction | $10\%$ of active nodes ($K = 5$ for $N=50$) |
| **Mobility Model** | 3D Gauss-Markov Model | Memory $\alpha = 0.75$, Mean speed $= 25\text{ m/s}$, $\sigma_v = 5\text{ m/s}$ |
| **Flight Speed Range** | Speed magnitude ($v$) | $10.0\text{ to }50.0\text{ m/s}$ ($36\text{ to }180\text{ km/h}$) |
| **Radio Channel** | Carrier Frequency ($f_c$) / Bandwidth ($B$) | $2.4\text{ GHz}$ / $1.0\text{ MHz}$ |
| **Transmission Power** | Dynamic Adaptive $P_{tx}$ | $10.0\text{ dBm to }24.0\text{ dBm}$ (Density-dependent) |
| **Transmission Range** | Dynamic Communication Range ($R$) | $100.0\text{ m to }400.0\text{ m}$ (Nominal: $300\text{ m}$) |
| **Path Loss Model** | Friis Free Space Path Loss | $FSPL(d) = 20\log_{10}(d) + 20\log_{10}(f_c) + 20\log_{10}(4\pi/c)$ |
| **Noise Floor** | Thermal Noise | $-174\text{ dBm/Hz} + 10\log_{10}(B) = -114.0\text{ dBm}$ |
| **Energy Model** | Circuit Electronics ($E_{elec}$) | $50\text{ nJ/bit}$ |
| **Energy Model** | Free-Space Amplifier ($\epsilon_{fs}$) | $10\text{ pJ/bit/m}^2$ ($d \le d_0 = 87\text{ m}$) |
| **Energy Model** | Multipath Amplifier ($\epsilon_{mp}$) | $0.0013\text{ pJ/bit/m}^4$ ($d > d_0 = 87\text{ m}$) |
| **Initial Battery** | Initial Energy ($E_0$) | $80.0\text{ to }100.0\text{ Joules}$ |
| **PSO Hyperparameters** | Swarm Size / Iterations | $30\text{ particles}$, $50\text{ iterations}$ |
| **PSO Hyperparameters** | Inertia ($w$) / Acceleration ($c_1, c_2$) | $w: 0.9 \to 0.4$, $c_1: 2.0 \to 0.5$, $c_2: 0.5 \to 2.0$ |
| **Clustering Weights** | Similarity Coefficients | $\alpha_1 = 0.4$, $\alpha_2 = 0.3$, $\alpha_3 = 0.3$, $\beta = 0.5$ |
| **Re-Clustering Thresholds**| Battery / LET / Velocity / Coverage | $E < 20\%$, $LET < 3.0\text{ s}$, $\Delta v > 25\text{ m/s}$, Loss $> 30\%$ |

---

## 6. Quantitative Experimental Results & Literature Benchmarking

The proposed framework was comprehensively evaluated across node densities from $50$ to $1000$ UAVs and compared against five literature benchmarks:
1. **Paper 1: Standard PSO** (Energy-centric, static parameters)
2. **Paper 2: Pure ML-Based Routing** (Per-packet neural inference)
3. **Paper 3: Fixed-Weight Scheme** (Manual static WCA weighting)
4. **Paper 4: Moth-Flame Optimization (MFO)** (Meta-heuristic without LET)
5. **Paper 5: GWO-PSO Hybrid** (Multi-swarm coordination)

### 6.1 Quantitative Comparison Table
```
┌───────────────────────────────────────┬────────────┬───────────┬─────────┬────────────┬─────────────┬──────────────────────────┐
│ Scheme / Algorithm                    │ Throughput │ Delay     │ PDR (%) │ Energy Eff │ CH Lifetime │ Re-Clustering Overhead   │
├───────────────────────────────────────┼────────────┼───────────┼─────────┼────────────┼─────────────┼──────────────────────────┤
│ Proposed Hybrid PSO-ML (XGBoost/SVR)  │ 9.4 Kbps   │ 0.21 s    │ 95.2%   │ 94.0%      │ 28.0 s      │ Very Low (Event-Driven)  │
│ Paper 1: Standard PSO                 │ 6.4 Kbps   │ 0.44 s    │ 82.5%   │ 78.0%      │ 15.5 s      │ High (Fixed Schedule)    │
│ Paper 2: Pure ML Routing              │ 5.8 Kbps   │ 0.62 s    │ 78.0%   │ 62.0%      │ 12.0 s      │ High (Battery Depletion) │
│ Paper 3: Fixed-Weight Scheme          │ 5.2 Kbps   │ 0.72 s    │ 75.0%   │ 70.0%      │ 11.0 s      │ Medium-High              │
│ Paper 4: Moth-Flame (MFO)             │ 6.8 Kbps   │ 0.50 s    │ 84.0%   │ 72.0%      │ 16.0 s      │ High (Heavy Compute)     │
│ Paper 5: GWO-PSO Hybrid               │ 7.5 Kbps   │ 0.38 s    │ 87.0%   │ 74.0%      │ 18.5 s      │ Medium (Multi-Swarm)     │
└───────────────────────────────────────┴────────────┴───────────┴─────────┴────────────┴─────────────┴──────────────────────────┘
```

### 6.2 Key Quantitative Highlights
- **Throughput Enhancement ($+46.8\%$ over Standard PSO):** Attains **$9.4\text{ Kbps}$** because 3D directional alignment keeps links alive during high-speed data transmission.
- **Latency Reduction ($-52.3\%$ over Standard PSO):** Delivers packets in **$0.21\text{ seconds}$** (vs $0.44\text{ s}$ for PSO and $0.72\text{ s}$ for fixed weights) by avoiding broken links and route repair latency.
- **Packet Delivery Ratio (PDR = $95.2\%$):** Maintains over $95\%$ delivery reliability up to 400 nodes, dropping by less than $6\%$ at 1000 nodes due to local density power adaptation.
- **Cluster Head Lifetime Extended to $28.0\text{ seconds}$ ($+80.6\%$ increase):** Standard schemes suffer from frequent re-elections ($11.0 \text{ to } 15.5\text{ s}$); our event-driven triggers prevent unnecessary re-clustering when topology is stable.

---

## 7. Network Simulation Resources (NS-3 Integration)

To validate the framework under standard communication stacks:
- **NS-3 Simulation Engine (`ns3_fanet_simulation.cc`):** Implements an IEEE 802.11a wireless ad-hoc channel, ConstantSpeedPropagationDelayModel, YansWifiChannel, and Ad-Hoc On-Demand Distance Vector (AODV) routing protocol.
- **Trace Exporter & Validator (`ns3_helper.py`):** Automatically converts the 3D Gauss-Markov simulation trajectories into validated NS-2/NS-3 trace files (`fanet_ns3_simulation.trace`), verifying node coordinates, bounds, timestamps, and destination vectors.
- **FlowMonitor Integration:** Automatically extracts end-to-end packet delivery metrics, throughput, jitter, and packet loss from NS-3 `flowmon-results.xml`.

---

## 8. Presentation Delivery Blueprint (For the Team of 3)

### Slide Deck Mapping & Presenter Handover:
- **Presenter 1 (Slides 1–4): Introduction, Problem Statement & 3D Environment Inputs**
  - *Slide 1:* Title, Team Members, and Project Motivation (UAVs in B5G/Emergency networks).
  - *Slide 2:* Research Challenges: High 3D velocity ($10-50\text{ m/s}$), rapid topology changes, battery limits, and why standard routing/clustering fails.
  - *Slide 3:* 3D Spatial Domain & Gauss-Markov Mobility Model ($\alpha = 0.75$, smooth kinematic curves).
  - *Slide 4:* Physical Radio Layer & 10D Spatio-Temporal Feature Extraction.
  - *Handover:* *"Now my teammate will walk you through the core algorithmic intelligence: our ML link prediction and Adaptive PSO engine."*

- **Presenter 2 (Slides 5–8): Algorithmic Methodology, Implementations & Resources**
  - *Slide 5:* 3-Phase Architecture Overview & Resolution of Literature Drawbacks (Decoupled design).
  - *Slide 6:* Phase 1: 3D Kinematic Link Expiration Time (LET) and Hybrid XGBoost+SVR Regression ($R^2 > 0.95$).
  - *Slide 7:* Phase 2: Dynamic Adaptive Weighting ($\sigma_v^2$, $\bar{E}$) and Adaptive PSO Swarm Optimization (decaying $w$, $c_1, c_2$, and diversity clamping).
  - *Slide 8:* Phase 3: Group Mobility Similarity ($S_{ij}$) and Event-Driven Re-Clustering Triggers (Battery $<20\%$, LET $<3\text{s}$, $\Delta v >25\text{m/s}$) + NS-3 Trace Resources.
  - *Handover:* *"Now my teammate will present our performance evaluation, comparative benchmarks against 5 literature papers, and final results."*

- **Presenter 3 (Slides 9–12): Experimental Benchmarks, Visual Results & Conclusion**
  - *Slide 9:* Experimental Setup & Literature Baselines (Comparison across 50 to 1000 UAV nodes vs. Papers 1–5).
  - *Slide 10:* Quantitative Results Comparison Table (Throughput, Delay, PDR, Lifetime).
  - *Slide 11:* Visual Publication Figures: Throughput ($9.4\text{ Kbps}$), Delay ($0.21\text{ s}$), PDR ($95.2\%$), CH Lifetime ($28.0\text{ s}$).
  - *Slide 12:* Summary, Research Impact, Future Work (Multi-UAV Hardware Testbed), and Opening for Q&A.

---

## 9. Defense & Reviewer Q&A Cheat Sheet

| Question from Panel / Reviewer | Authoritative Technical Defense |
| :--- | :--- |
| **"Why not use Deep Reinforcement Learning (DRL) for routing?"** | DRL agents require continuous floating-point matrix multiplications onboard, which consumes significant processing power and depletes UAV batteries rapidly. Furthermore, DRL convergence under non-stationary 3D topologies is notoriously slow. Our hybrid approach decouples lightweight ML inference for link longevity lookahead from fast, millisecond meta-heuristic search via APSO. |
| **"How does the dynamic weighting mechanism prevent weight divergence?"** | Weights are bounded by continuous normalization: $w_k(t) = \tilde{w}_k(t) / \sum \tilde{w}_m(t)$. Even when velocity variance $\sigma_v^2$ increases dramatically, the scaling factor is capped by $\min(2.0, \sigma_v^2 / 50.0)$, ensuring no single factor can exceed $40\%$ of the total fitness score. |
| **"Why choose Gauss-Markov over Random Waypoint (RWP) mobility?"** | Random Waypoint has been proven in aeronautical literature to produce non-physical sharp turns and sudden stops that fixed-wing or multicopter UAVs cannot execute due to physical momentum. Gauss-Markov introduces temporal memory ($\alpha = 0.75$) that models realistic velocity correlation and aerodynamic drag. |
| **"How does the system scale to 1000 UAVs without collision or contention?"** | Our physical layer implements **local density power adaptation** ($P_{tx} = 21 - 10\log_{10}(1 + 0.5 \cdot \text{density})$). In dense swarms, transmission power and range are reduced to shrink collision domains; in sparse regions, power expands to maintain connectivity. |
| **"What happens if an elected Cluster Head suddenly fails or is shot down?"** | If an elected CH stops communicating, its member nodes immediately detect link disconnection ($LET = 0$, out of range). Trigger 4 (coverage loss $>30\%$) fires instantly, causing the local cluster to invoke the Adaptive PSO engine and elect an optimal replacement in $<50\text{ ms}$. |
