# PHASE 4.1 — Baseline Clustering Specifications, Literature Provenance & Fairness Protocol

**Project:** *"An Efficient QoS-Aware Hybrid PSO–ML Framework for Adaptive Cluster Head Selection in Flying Ad-Hoc Networks (FANETs)"*  
**Document ID:** `PHASE4_1_BASELINE_SPECIFICATION.md`  
**Phase:** 4.1 — Scientific Design Corrections & Readiness Audit  
**Status:** **RESEARCH & DESIGN ONLY — ZERO CODE MODIFICATIONS**

---

## 1. Executive Summary & Literature Provenance

A critical vulnerability identified during the Phase 4 audit was that existing benchmark comparisons in [`outputs/performance_evaluation.py`](file:///p:/UROP_PROJECT_G01/outputs/performance_evaluation.py) were generated using mathematical formulas with Gaussian noise rather than actual algorithmic implementations.

To establish scientific validity, this document specifies genuine, peer-reviewed clustering algorithms, defines their exact input features and constraints, documents any necessary adaptations for 3D FANETs, and establishes an airtight fairness protocol.

---

## 2. Detailed Specification of Baseline Algorithms

### Baseline 0: Random Cluster Head Selection (Lower Bound)
- **Algorithm Class:** Uncoordinated Stochastic Baseline.
- **Literature Role:** Establishes the performance floor; verifies that structured clustering delivers statistically significant gains over random selection.
- **Selection Procedure:** At each clustering epoch, uniformly samples $K$ unique node IDs from the eligible pool: $\mathcal{CH}_{\text{random}} \sim \text{Uniform}(\mathcal{V}_{\text{eligible}}, K)$.
- **Computational Complexity:** $\mathcal{O}(K)$.
- **Classification:** **Project-Defined Benchmark Standard**.

---

### Baseline 1: HEC (Highest Energy Cluster)
- **Algorithm Class:** Energy-Centric Deterministic Heuristic.
- **Primary Literature Reference:** Adapted from the clustering philosophy of LEACH (Heinzelman et al., IEEE HICSS 2000) and HEED (Younis & Fahmy, IEEE TMC 2004) for mobile ad-hoc topologies.
- **Literature Provenance:** DOI: `10.1109/TMC.2004.41`.
- **Selection Procedure:**
  1. Prune nodes with $E_{\text{res}} < 0.20$.
  2. Sort eligible nodes in descending order of residual battery ratio: $\mathcal{V}_{\text{sorted}} = \text{sort\_desc}(E_{\text{res}, i})$.
  3. Greedily select the top $K$ nodes that maintain mutual separation $d_{jk} > R / 2$ to prevent spatial clustering collapse.
- **Input Features:** Residual energy ratio ($E_{\text{res}}$), 3D position ($\mathbf{p}_i$).
- **Published vs. Adapted Details:**
  - *Original Method:* HEED used probabilistic iterations based on residual energy and intra-cluster communication cost in static WSNs.
  - *Project Adaptation:* Adapted for 3D continuous UAV coordinates with a spatial non-maximum suppression radius ($R/2$) to prevent electing adjacent drones.
- **Computational Complexity:** $\mathcal{O}(N \log N)$.
- **Classification:** **Literature-Adapted Deterministic Baseline**.

---

### Baseline 2: MOBIC (Lowest Relative Mobility Clustering)
- **Algorithm Class:** Kinematic Stability Heuristic.
- **Primary Literature Reference:** Basu, Khan, and Little, *"A Mobility Based Metric for Clustering in Mobile Ad Hoc Networks,"* IEEE ICDCSW, 2001.
- **Literature Provenance:** DOI: `10.1109/CDCSW.2001.936577`.
- **Selection Procedure:**
  1. For each node $i$, compute the relative mobility metric $M_i^{\text{rel}}$ with respect to all 1-hop neighbors $\mathcal{N}_i(R)$:
     $$M_i^{\text{rel}} = \frac{1}{|\mathcal{N}_i(R)|} \sum_{j \in \mathcal{N}_i(R)} \left| \frac{d(t) - d(t - \Delta t)}{\Delta t} \right|$$
     representing the mean magnitude of distance change (radial speed).
  2. Compute the variance of relative mobility across neighbors: $\text{Var}(M_i^{\text{rel}})$.
  3. Elect the $K$ nodes exhibiting the lowest relative mobility variance (the most kinematically stable nodes relative to their local neighborhood).
- **Input Features:** Consecutive 3D positions $\mathbf{p}_i(t), \mathbf{p}_i(t - \Delta t)$, 1-hop neighbor sets.
- **Published vs. Adapted Details:**
  - *Original Method:* Evaluated on 2D Random Waypoint mobility using received signal strength power ratios ($RxPr_t / RxPr_{t-\Delta t}$) as a proxy for velocity.
  - *Project Adaptation:* Evaluated directly on true 3D Euclidean distances and velocity vectors available from UAV telemetry.
- **Computational Complexity:** $\mathcal{O}(N \cdot k_{\text{avg}})$.
- **Classification:** **Faithful Literature Adaptation**.

---

### Baseline 3: Standard Heuristic PSO (PSO-Without-ML)
- **Algorithm Class:** Metaheuristic Search without Predictive ML.
- **Primary Literature Reference:** Adapted from standard FANET PSO clustering formulations (e.g., Shi et al., IEEE Access 2020; Zafar et al., IEEE Access 2019).
- **Literature Role / Ablation:** **Directly isolates the scientific contribution of the Machine Learning predictor.**
- **Selection Procedure:**
  - Executes Adaptive PSO using the identical swarm size ($P=30$), iteration limit ($I=50$), and dynamic inertia decay ($w: 0.9 \to 0.4$) as the proposed framework.
  - **Difference:** The fitness function uses strictly heuristic/analytical factors (Residual Energy, Intra-Cluster Distance, Analytical Citardauq LET) with **zero ML-predicted PDR inputs**:
    $$J_{\text{heuristic}}(\mathcal{CH}) = w_1 \mathcal{F}_{\text{LET}} + w_2 \mathcal{F}_{\text{energy}} + w_3 \mathcal{F}_{\text{dist}} - \mathcal{P}_{\text{penalties}}$$
- **Computational Budget:** 1,500 fitness evaluations ($30 \times 50$).
- **Classification:** **Ablation Baseline (PSO-Only)**.

---

### Baseline 4: Pure ML Clustering (ML-Without-PSO)
- **Algorithm Class:** Greedy Ranking via Machine Learning Inference.
- **Literature Role / Ablation:** **Directly isolates the scientific contribution of the Particle Swarm Optimizer.**
- **Selection Procedure:**
  1. For every node $i \in \mathcal{V}_{\text{eligible}}$, compute its feature vector $\mathbf{x}_i$.
  2. Pass $\mathbf{x}_i$ through the trained XGBoost model to obtain predicted delivery probability $\widehat{\text{PDR}}_i$.
  3. Greedily elect the top $K$ nodes with the highest predicted PDR, subject to minimum separation distance $R/2$:
     $$\mathcal{CH}_{\text{ML}} = \text{GreedyTopK}(\widehat{\text{PDR}}_i, d_{ij} > R/2)$$
- **Computational Budget:** $N$ forward ML inference calls + sorting ($\mathcal{O}(N \log N)$); zero metaheuristic swarm iterations.
- **Classification:** **Ablation Baseline (ML-Only)**.

---

### Proposed Scheme: Hybrid Adaptive PSO-ML Framework
- **Algorithm Class:** Machine Learning-Augmented Metaheuristic Search.
- **Selection Procedure:** Integrates offline trained XGBoost PDR predictions ($\widehat{\text{PDR}}$) into the multi-objective Adaptive PSO fitness engine, constrained by hard coverage and capacity filters, with Phase 3 event-triggered re-clustering.

---

## 3. The 2x2 Factorial Ablation Matrix

The baseline suite forms a mathematically rigorous $2 \times 2$ factorial ablation design that scientifically isolates the exact value added by each subsystem:

```
                          | NO MACHINE LEARNING          | WITH MACHINE LEARNING (XGBoost)
--------------------------+------------------------------+----------------------------------
NO METAHEURISTIC (Greedy) | Baseline 1 (HEC) /           | Baseline 4 (Pure ML Clustering)
                          | Baseline 2 (MOBIC)           | [Isolates ML without Search]
--------------------------+------------------------------+----------------------------------
WITH METAHEURISTIC (APSO) | Baseline 3 (Standard PSO)    | PROPOSED HYBRID PSO-ML
                          | [Isolates Search without ML] | [Full Synergy Architecture]
```

---

## 4. Airtight Fairness Protocol

To eliminate benchmark bias and prevent unfair comparisons:

1. **Identical Trajectory Traces:** All algorithms execute on the exact same `.trace` files for each seed.
2. **Identical Radio & Channel Noise:** All algorithms run in NS-3 under the same `RngSeedManager` seed (identical multipath fading realizations and packet drop conditions).
3. **Identical Hard Constraints:** All algorithms enforce the same battery eligibility threshold ($E_{\text{res}} \ge 0.20$) and target Cluster Head count ($K$).
4. **Identical Traffic Workload:** In every simulation run, the identical $100\text{ Kbps}$ CBR UDP traffic profile is transmitted.
5. **Identical Independent Evaluator:** The final network QoS metrics for all algorithms are extracted strictly from the **independent NS-3 FlowMonitor XML results**, never from intermediate algorithmic fitness scores.

---

## 5. Minimum Baseline Recommendation for Student Feasibility

While evaluating all six schemes is comprehensive, implementing and debugging six distinct algorithms in NS-3 can present an excessive workload for a student research team.

### Recommended Minimum Baseline Suite (4 Core Schemes):
If development bandwidth is constrained, the study should focus on **four essential schemes**:
1. **Random CH Selection:** Establishes the empirical lower bound.
2. **MOBIC (Basu et al.):** Industry-standard mobility benchmark for ad-hoc networks.
3. **Standard Heuristic PSO:** Proves whether ML adds value beyond standard optimization.
4. **Proposed Hybrid PSO-ML:** Full proposed architecture.

This 4-scheme suite preserves full scientific integrity, satisfies peer-review standards, and reduces implementation overhead by $33\%$.
