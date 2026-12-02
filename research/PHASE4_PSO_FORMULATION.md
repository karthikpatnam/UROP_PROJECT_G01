# PHASE 4 — QoS-Aware Adaptive PSO & Cluster Head Optimization Formulation

**Project:** *"An Efficient QoS-Aware Hybrid PSO–ML Framework for Adaptive Cluster Head Selection in Flying Ad-Hoc Networks (FANETs)"*  
**Document ID:** `PHASE4_PSO_FORMULATION.md`  
**Phase:** 4 — Research, Feasibility & Experimental Design  
**Status:** **RESEARCH & DESIGN ONLY — ZERO CODE MODIFICATIONS**

---

## 1. Audit of the Existing Adaptive PSO Formulation

The existing optimization engine consists of two modules:
- [`implementations/pso_optimizer.py`](file:///p:/UROP_PROJECT_G01/implementations/pso_optimizer.py) (`PSOClusterHeadOptimizer`, `Particle`)
- [`implementations/fitness_evaluator.py`](file:///p:/UROP_PROJECT_G01/implementations/fitness_evaluator.py) (`QoSFitnessEvaluator`)

### 1.1 Decision Variable Representation
- **Particle Encoding:** Each particle $p$ holds a continuous position vector $\mathbf{x} \in [0.0, 1.0]^N$, where $N$ is the total number of UAV nodes in the network.
- **CH Extraction Mapping:** Cluster Heads are extracted using an indirect continuous-to-discrete ranking operator:
  $$\mathcal{CH} = \text{argsort}(\mathbf{x})[-K:]$$
  selecting the indices of the $K$ largest components of $\mathbf{x}$.
- **Velocity Clamping:** $v_i \in [-0.2, 0.2]$.
- **Inertia Weight Adaptation:** Linear decay $w(t) = 0.9 \to 0.4$, with an exploratory boost $+0.25$ when swarm diversity $\Delta_{\text{swarm}} < 0.05$.
- **Acceleration Coefficients:** Cognitive coefficient decays $c_1(t) = 2.0 \to 0.5$; social coefficient grows $c_2(t) = 0.5 \to 2.0$.

### 1.2 Audit of Current Fitness Function
In [`fitness_evaluator.py`](file:///p:/UROP_PROJECT_G01/implementations/fitness_evaluator.py), single-node fitness is defined as:
$$f_{\text{node}}(j) = w_{\text{energy}} E_{\text{ratio}, j} + w_{\text{dist}} \left(\frac{1}{1 + \bar{d}_j / R_{\max}}\right) + w_{\text{let}} \min\left(1.0, \frac{\text{LET}_j}{30}\right) + w_{\text{mob}} \left(1 - \frac{v_{\text{rel}, j}}{50}\right)$$
The ML prediction is incorporated as an arbitrary additive term (lines 132–134):
$$f_{\text{particle}} = 0.70 \left[\frac{1}{K} \sum_{j \in \mathcal{CH}} \left(f_{\text{node}}(j) + 0.15 \cdot \widehat{Q}_{\text{ML}}(j)\right)\right] + 0.30 \left[\frac{1}{1 + \bar{d}_{\text{coverage}} / 300}\right]$$

#### Deficiencies Identified:
1. **Ad-Hoc Additive Bonus:** Adding $0.15 \times \widehat{Q}_{\text{ML}}$ lacks physical grounding. If $\widehat{Q}_{\text{ML}}$ was trained on synthetic heuristics, it merely injects circular synthetic bias into PSO.
2. **Missing Packet-Level Constraints:** The current formulation does not penalize nodes whose communication link packet loss exceeds QoS thresholds.
3. **No Capacity Constraint:** Does not penalize an elected CH that becomes overloaded with too many cluster members ($|C_j| > C_{\max}$).

---

## 2. Mathematically Grounded QoS-Aware Fitness Formulation

To transform the PSO engine into a scientifically rigorous optimizer, the fitness function must explicitly optimize simulated/predicted communication QoS while honoring physical FANET operational constraints.

```
+-------------------------------------------------------------------------------------------------------+
|                                    PROPOSED MULTI-OBJECTIVE FITNESS ARCHITECTURE                       |
+-------------------------------------------------------------------------------------------------------+

  Optimization Goal: Maximize Global Network Fitness  J(\mathcal{CH})
  
         J(\mathcal{CH}) = w_1 \cdot \mathcal{F}_{\text{reliability}} + w_2 \cdot \mathcal{F}_{\text{stability}} 
                         + w_3 \cdot \mathcal{F}_{\text{energy}}       + w_4 \cdot \mathcal{F}_{\text{coverage}} 
                         - \mathcal{P}_{\text{capacity}}              - \mathcal{P}_{\text{disconnect}}
                         
  Where:
  1. \mathcal{F}_{\text{reliability}} : Mean Predicted Packet Delivery Ratio (\widehat{PDR}) across cluster links
  2. \mathcal{F}_{\text{stability}}   : Harmonic Mean of Geometric LET (\widehat{LET}) across cluster members
  3. \mathcal{F}_{\text{energy}}      : Minimum Residual Battery Ratio among elected CHs
  4. \mathcal{F}_{\text{coverage}}    : Inverse mean distance from cluster members to designated CH
  5. \mathcal{P}_{\text{capacity}}    : Quadratic penalty for exceeding maximum member capacity C_max
  6. \mathcal{P}_{\text{disconnect}}  : Heavy penalty for any node isolated beyond transmission radius R
+-------------------------------------------------------------------------------------------------------+
```

---

## 3. Evaluation of Candidate Fitness Components

| Component | Symbol | Optimization Goal | Normalization Method | Provenance / Source | Computational Cost | Redundancy Assessment |
|---|:---:|:---:|:---:|:---:|:---:|---|
| **Packet Delivery Ratio** | $\mathcal{F}_{\text{PDR}}$ | **Maximize** ($\uparrow$) | Direct $[0.0, 1.0]$ | ML Regressor ($\widehat{\text{PDR}}$) | $\mathcal{O}(K)$ | Non-redundant; primary reliability driver |
| **End-to-End Delay** | $\mathcal{F}_{\text{delay}}$ | **Minimize** ($\downarrow$) | $\frac{1}{1 + \hat{\tau} / \tau_0}$ | ML Regressor ($\hat{\tau}$) | $\mathcal{O}(K)$ | Partially correlated with PDR under congestion |
| **Geometric LET** | $\mathcal{F}_{\text{LET}}$ | **Maximize** ($\uparrow$) | $\min\left(1.0, \frac{\text{LET}}{T_{\text{horizon}}}\right)$ | Citardauq Quadratic Solver | $\mathcal{O}(K \cdot |C_j|)$ | Orthogonal to instantaneous PDR; lookahead metric |
| **Residual Battery** | $\mathcal{F}_{\text{energy}}$ | **Maximize** ($\uparrow$) | $E_{\text{res}} / E_{\text{init}} \in [0, 1]$ | Aircraft Telemetry / Model | $\mathcal{O}(K)$ | Independent of RF channel; operational longevity |
| **Intra-Cluster Distance** | $\mathcal{F}_{\text{dist}}$ | **Minimize** ($\downarrow$) | $\frac{1}{1 + \bar{d}_{\text{intra}} / R}$ | Geometric Topology | $\mathcal{O}(N)$ | Proxy for path loss and required transmit power |
| **Cluster Load Balance** | $\mathcal{F}_{\text{load}}$ | **Maximize** ($\uparrow$) | $1 - \frac{\text{Var}(|C_j|)}{(N/K)^2}$ | Cluster Membership | $\mathcal{O}(K)$ | Prevents single-CH buffer overflow and MAC collapse |
| **Re-Clustering Cost** | $\mathcal{P}_{\text{recluster}}$ | **Minimize** ($\downarrow$) | $\frac{|\mathcal{CH}_t \setminus \mathcal{CH}_{t-1}|}{K}$ | Temporal State Tracking | $\mathcal{O}(K)$ | Essential for minimizing routing control storm overhead |

---

## 4. Mathematical Definition of Terms & Penalties

### 4.1 Reliability Component ($\mathcal{F}_{\text{reliability}}$)
$$\mathcal{F}_{\text{reliability}}(\mathcal{CH}) = \frac{1}{N - K} \sum_{j \in \mathcal{CH}} \sum_{i \in C_j \setminus \{j\}} \widehat{\text{PDR}}_{ij}$$
where $\widehat{\text{PDR}}_{ij}$ is the ML-predicted link packet delivery ratio between member $i$ and elected CH $j$.

### 4.2 Stability Component ($\mathcal{F}_{\text{stability}}$)
Using the harmonic mean (which penalizes clusters with single vulnerable, rapidly breaking links):
$$\mathcal{F}_{\text{stability}}(\mathcal{CH}) = \frac{1}{K} \sum_{j \in \mathcal{CH}} \left[ \frac{|C_j| - 1}{\sum_{i \in C_j \setminus \{j\}} \frac{1}{\min(t_{\text{expire}}(i, j), T_{\max}) + \epsilon}} \right] \cdot \frac{1}{T_{\max}}$$
where $T_{\max} = 30.0\text{ s}$ is the maximum planning horizon.

### 4.3 Energy Preservation Component ($\mathcal{F}_{\text{energy}}$)
To prevent network partition from early node failure, we evaluate the worst-case CH battery:
$$\mathcal{F}_{\text{energy}}(\mathcal{CH}) = \min_{j \in \mathcal{CH}} \left( \frac{E_{\text{residual}, j}}{E_{\text{initial}, j}} \right)$$

### 4.4 Constraint Penalty Functions ($\mathcal{P}_{\text{penalties}}$)

#### 1. Coverage / Isolation Penalty ($\mathcal{P}_{\text{isolation}}$):
If any node $i$ is separated from all elected CHs by more than transmission radius $R$, it is disconnected:
$$\mathcal{P}_{\text{isolation}}(\mathcal{CH}) = \lambda_{\text{iso}} \sum_{i=1}^N \mathbb{I}\left(\min_{j \in \mathcal{CH}} d_{ij} > R\right)$$
where $\lambda_{\text{iso}} = 10.0$ is a severe penalty driving particles toward solutions with full coverage.

#### 2. Capacity Overload Penalty ($\mathcal{P}_{\text{capacity}}$):
To prevent IEEE 802.11 MAC saturation (CSMA/CA collision breakdown beyond 12–15 nodes per channel), a maximum cluster size $C_{\max} = \lceil 1.5 \times (N/K) \rceil$ is enforced:
$$\mathcal{P}_{\text{capacity}}(\mathcal{CH}) = \lambda_{\text{cap}} \sum_{j \in \mathcal{CH}} \max\left(0, |C_j| - C_{\max}\right)^2$$

#### 3. Low-Energy CH Disqualification Penalty ($\mathcal{P}_{\text{low\_battery}}$):
Any particle nominating a node with battery below critical threshold ($E_{\text{res}} < 0.20$) receives an immediate hard penalty:
$$\mathcal{P}_{\text{low\_battery}}(\mathcal{CH}) = \lambda_{\text{batt}} \sum_{j \in \mathcal{CH}} \max\left(0, 0.20 - E_{\text{res}, j}\right)$$

---

## 5. Mitigating the Risk of ML Prediction Error in PSO

### The Research Risk: "Optimizing for Hallucinations"
If the ML model has a prediction error (e.g., predicting $\widehat{\text{PDR}} = 0.95$ when physical reality is $0.60$ due to unmodeled multipath fading), PSO will aggressively favor this corrupted node. The optimizer will systematically converge to solutions that maximize the model's prediction error rather than real QoS.

```
+----------------------------------------------------------------------------------------------------+
|                             INDEPENDENT SIMULATOR GROUND-TRUTH VERIFICATION                        |
+----------------------------------------------------------------------------------------------------+

  Step 1: PSO Optimization Loop (Online ML Lookahead)
  +--------------------------------------------------------------------------------------------------+
  | Candidate Swarm Particles ---> Evaluated via ML Predictions (\widehat{PDR}, \widehat{LET})       |
  | Global Best Solution Found: \mathcal{CH}^* = \{CH_1, CH_2, \dots, CH_K\}                         |
  +--------------------------------------------------------------------------------------------------+
                                        |
                                        v
  Step 2: Independent Network Simulation Execution (Physical Reality Check)
  +--------------------------------------------------------------------------------------------------+
  | Selected Configuration \mathcal{CH}^* instantiated in NS-3 Simulator                             |
  | NS-3 executes discrete 802.11a packet transmissions with full channel fading & contention        |
  | FlowMonitor logs actual PDR, actual Latency, actual Energy                                        |
  +--------------------------------------------------------------------------------------------------+
                                        |
                                        v
  Step 3: Verification & Comparison
  +--------------------------------------------------------------------------------------------------+
  | Compare Predicted QoS J_ML(\mathcal{CH}^*) vs Actual Simulated QoS J_NS3(\mathcal{CH}^*)         |
  | If \Delta > 15%, log "Model Prediction Gap" and compute robustness sensitivity degradation      |
  +--------------------------------------------------------------------------------------------------+
+----------------------------------------------------------------------------------------------------+
```

### Proposed Independent Evaluation Protocol:
1. **Never Report ML Fitness as Final Performance:** Final evaluation results in research papers and presentations must be reported strictly from **simulator ground truth** (`PDR_simulated`, `Delay_simulated`, `Throughput_simulated`), **not** from ML predictions.
2. **Robustness Metric:** Measure the degradation gap between the ideal simulator-optimized CH set and the ML-guided CH set:
   $$\text{Degradation Gap} = \frac{\text{PDR}(\mathcal{CH}^*_{\text{simulator}}) - \text{PDR}(\mathcal{CH}^*_{\text{ML}})}{\text{PDR}(\mathcal{CH}^*_{\text{simulator}})} \times 100\%$$
   A robust ML model maintains a degradation gap $< 5\%$.

---

## 6. Summary & Preservation Statement

- **Preservation:** No changes are made to `pso_optimizer.py` or `fitness_evaluator.py` during Phase 4.
- **Phase 5 Target:** When implementation begins in Phase 5, the fitness evaluator will be upgraded with the penalty functions and decoupled ML inputs designed above.
