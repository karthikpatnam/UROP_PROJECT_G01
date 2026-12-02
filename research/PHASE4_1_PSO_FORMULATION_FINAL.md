# PHASE 4.1 — Final Rigorous PSO Formulation, Constraint Pruning & Edge-Case Analysis

**Project:** *"An Efficient QoS-Aware Hybrid PSO–ML Framework for Adaptive Cluster Head Selection in Flying Ad-Hoc Networks (FANETs)"*  
**Document ID:** `PHASE4_1_PSO_FORMULATION_FINAL.md`  
**Phase:** 4.1 — Scientific Design Corrections & Readiness Audit  
**Status:** **PROPOSED DESIGN ONLY — NOT IMPLEMENTED OR EXPERIMENTALLY VALIDATED**

---

## 1. Architectural Restructuring: Hard Feasibility Filters vs. Soft Objectives

A primary flaw identified in the preliminary Phase 4 PSO design was treating physical operational requirements (e.g., node battery depletion, out-of-range cluster isolation) as arbitrary additive linear penalties ($\mathcal{P}$).

In multi-objective meta-heuristics, additive penalties suffer from tuning fragility: if the penalty weight is too small, the optimizer selects physically invalid solutions (e.g., dead drones as Cluster Heads); if too large, it creates severe gradient plateaus.

### Corrected Architectural Approach: Two-Stage Optimization Pipeline
1. **Stage 1: Deterministic Feasibility Filtering & Pruning (Pre-PSO):**
   - Infeasible nodes (e.g., $E_{\text{res}} < 0.20$) are **disqualified upfront** before particles are evaluated.
   - Particles nominating disconnected or partitioned topologies are assigned an immediate hard penalty ($\text{Fitness} = -\infty$).
2. **Stage 2: Multi-Objective Pareto-Bounded Fitness Optimization (In-PSO):**
   - The swarm evaluates strictly feasible configurations across normalized, non-redundant communication objectives.

```
+-------------------------------------------------------------------------------------------------------+
|                                  TWO-STAGE FEASIBILITY & OPTIMIZATION PIPELINE                        |
+-------------------------------------------------------------------------------------------------------+

  Candidate UAV Swarm: N Nodes in 3D Space
  +----------------------------------------------------------------------------------------------------+
  | Stage 1: Deterministic Feasibility Pre-Filtering                                                   |
  | - Node Pruning: Disqualify any node with E_res < 0.20 (Critical Battery Reserve).                  |
  | - Degree Filter: Disqualify isolated nodes with k_i(R) = 0 (Cannot serve as CH).                   |
  | Result: Candidate CH Pool \mathcal{V}_{\text{eligible}} \subseteq \mathcal{V}                     |
  +----------------------------------------------------------------------------------------------------+
                                      |
                                      v
  Stage 2: Continuous Particle Swarm Optimization (APSO)
  +----------------------------------------------------------------------------------------------------+
  | Particle Position: \mathbf{x} \in [0, 1]^{|\mathcal{V}_{\text{eligible}}|}                         |
  | Mapping: Select Top-K indices from \mathcal{V}_{\text{eligible}} as \mathcal{CH}                   |
  |                                                                                                    |
  | Hard Constraint Gate:                                                                              |
  | If \exists i \in \mathcal{V} such that \min_{j \in \mathcal{CH}} d_{ij} > R:                       |
  |    Return J(\mathcal{CH}) = -\infty   (Topological Partition / Infeasible Solution)                |
  |                                                                                                    |
  | Soft Multi-Objective Evaluation (Feasible Particles Only):                                         |
  |    J(\mathcal{CH}) = w_1 \cdot \mathcal{F}_{\text{PDR}} + w_2 \cdot \mathcal{F}_{\text{LET}}       |
  |                    + w_3 \cdot \mathcal{F}_{\text{energy}} - \lambda \cdot \mathcal{P}_{\text{cap}} |
  +----------------------------------------------------------------------------------------------------+
```

---

## 2. Structured Assessment of Candidate Objective Terms

| Term Name | Exact Mathematical Formula | Physical Meaning | Dimensionless Units / Range | Optimization Direction | Normalization Method | Redundancy Assessment | Role | Justification |
|---|---|---|:---:|:---:|---|---|:---:|---|
| **Delivery Reliability** | $\mathcal{F}_{\text{PDR}} = \frac{1}{\sum \|C_j\|} \sum_{j \in \mathcal{CH}} \sum_{i \in C_j} \widehat{\text{PDR}}_{ij}$ | Mean predicted packet delivery probability across all cluster member links | $[0.0, 1.0]$ | **Maximize** ($\uparrow$) | Naturally bounded in $[0, 1]$ by ML regressor | Partially overlaps with distance, but uniquely captures channel fading & contention | **Soft Objective** | Directly guarantees application QoS reliability |
| **Kinematic Stability** | $\mathcal{F}_{\text{LET}} = \frac{1}{K} \sum_{j \in \mathcal{CH}} \left[\frac{\|C_j\|}{\sum_{i \in C_j} \frac{1}{\min(t_{\text{expire}}(i,j), T_{\max})}}\right] \frac{1}{T_{\max}}$ | Harmonic mean of analytical geometric link expiration time across cluster members | $[0.0, 1.0]$ | **Maximize** ($\uparrow$) | Scaled by planning horizon $T_{\max} = 30.0\text{ s}$ | Replaces crude scalar relative speed; captures exact 3D departure trajectory | **Soft Objective** | Prevents electing CHs that are rapidly diverging from their members |
| **Energy Reserve** | $\mathcal{F}_{\text{energy}} = \min_{j \in \mathcal{CH}} \left(\frac{E_{\text{res}, j}}{E_{\text{init}}}\right)$ | Worst-case residual battery ratio among elected Cluster Heads | $[0.20, 1.0]$ | **Maximize** ($\uparrow$) | Normalized by initial battery capacity $E_{\text{init}}$ | Independent of communication channel; reflects airframe endurance | **Soft Objective** | Prevents early network failure caused by single CH battery depletion |
| **Cluster Capacity Load** | $\mathcal{P}_{\text{cap}} = \sum_{j \in \mathcal{CH}} \max\left(0, \frac{\|C_j\| - C_{\max}}{C_{\max}}\right)^2$ | Quadratic penalty for exceeding maximum member capacity $C_{\max} = \lceil 1.5 (N/K) \rceil$ | $[0.0, \infty)$ | **Minimize** ($\downarrow$) | Normalized by $C_{\max}$ | Correlates with PDR degradation under MAC CSMA/CA queue saturation | **Soft Penalty** | Prevents single-CH buffer overflow and MAC contention collapse |
| **Topological Coverage** | $\mathbb{I}(\max_i \min_{j \in \mathcal{CH}} d_{ij} > R)$ | Verifies that every UAV in the network has at least one CH within transmission radius $R$ | Binary $\{0, 1\}$ | **Feasibility** | Binary pass/fail | Distinct from intra-cluster distance | **Hard Constraint** | A disconnected network topology is physically non-viable |
| **Battery Threshold** | $\mathbb{I}(E_{\text{res}, j} < 0.20)$ | Verifies that candidate CH has sufficient energy reserve to handle relaying | Binary $\{0, 1\}$ | **Feasibility** | Binary pass/fail | Distinct from continuous energy maximization | **Hard Constraint** | Prevents electing battery-critical UAVs that will fail within seconds |

---

## 3. Investigation of Redundancy & Double-Counting

1. **PDR vs. Distance ($d_{ij}$):**
   - *Investigation:* In free space, signal attenuation follows Friis law ($P_{\text{rx}} \propto d^{-2}$). Including both $\mathcal{F}_{\text{PDR}}$ and $\mathcal{F}_{\text{dist}}$ double-counts Euclidean separation.
   - *Correction:* **Distance is removed as a standalone soft objective.** PDR natively accounts for path loss while simultaneously modeling Nakagami-m fading and CSMA contention. Distance is retained solely in the geometric constraint check ($d_{ij} \le R$).
2. **Geometric LET vs. Relative Mobility ($v_{\text{rel}}$):**
   - *Investigation:* The legacy formula evaluated $S_{\text{speed}}$ and $S_{\text{dir}}$ alongside LET. However, Citardauq LET explicitly solves for the intersection of the relative velocity vector with the sphere radius $R$.
   - *Correction:* **Relative speed is eliminated as a separate fitness term.** Geometric LET fully encapsulates the vector kinetics ($\mathbf{r}_{ij}, \mathbf{v}_{ij}$).
3. **Continuous Energy vs. Battery Threshold:**
   - *Investigation:* Rewarding energy continuously while simultaneously penalizing low battery causes duplicate weighting.
   - *Correction:* Disqualification at $E_{\text{res}} < 0.20$ is strictly a **pre-search pruning filter**. The soft objective $\mathcal{F}_{\text{energy}}$ operates strictly over the valid interval $[0.20, 1.0]$.

---

## 4. Comprehensive Edge-Case Handling Protocol

| Edge Case Scenario | Physical Condition | Potential Mathematical Failure | Explicit Protocol / Algorithmic Resolution |
|---|---|---|---|
| **Stationary Connected Pair** | Both UAVs hovering stationary ($\mathbf{v}_{\text{rel}} = \mathbf{0}, d \le R$) | $\text{LET} = \infty \implies$ causes division overflow in arithmetic averages | Clamped to the planning horizon $T_{\max} = 30.0\text{ s}$ ($\min(\text{LET}, 30.0) = 30.0$). Normalized stability score evaluates to exactly $1.0$. |
| **Disconnected Link** | Pair separated by $d > R$ | $\text{LET}$ is undefined or negative | In Citardauq solver, returns $\text{LET} = \text{None}$. Assigned value $0.0\text{ s}$ in cluster stability calculation. |
| **Zero-Energy Node** | Drone battery exhausted ($E_{\text{res}} = 0$) | Node crashes or ceases transmission | Disqualified during Stage 1 pre-filtering. Cannot be elected as CH under any particle position. |
| **Coverage Partition** | Swarm geometry disperses such that no $K$ CHs can cover all nodes | Infeasible solution space | Particle receives fitness $-\infty$. If all particles fail, algorithm triggers an emergency alert: increases target CH count ($K \leftarrow K + 1$) or signals partition. |
| **Degenerate Variance (Equal Values)** | At $t=0$, all nodes have identical initial battery ($E_{\text{res}} = 1.0$) | Division by zero in min-max normalization: $\frac{x - x_{\min}}{x_{\max} - x_{\min}} = \frac{0}{0}$ | **Fixed baseline normalization:** Normalized values are scaled by physical maximums (e.g. $E / E_{\text{init}}$), **never** by sample min-max ranges. |
| **Cluster Overload** | Single CH attracts 25 members in a 30-node network | MAC buffer collapse, massive packet drops | Quadratic capacity penalty $\mathcal{P}_{\text{cap}}$ severely depresses particle score, driving swarm toward balanced partitions. |

---

## 5. Weight Selection & Sensitivity Analysis Protocol

### The Danger of Arbitrary Weights
Setting $w_1 = 0.4, w_2 = 0.3, w_3 = 0.3$ without sensitivity analysis is arbitrary and vulnerable to reviewer criticism.

### Proposed Systematic Weight Calibration Method:
In Phase 5, the objective weights $\mathbf{w} = [w_{\text{PDR}}, w_{\text{LET}}, w_{\text{energy}}]$ subject to $\sum w_i = 1.0$ will be calibrated using a **Dirichlet Grid Search** over a triangular simplex:

$$\mathcal{W} = \left\{(w_1, w_2, w_3) \in \{0.1, 0.2, \dots, 0.8\}^3 \;\middle|\; w_1 + w_2 + w_3 = 1.0\right\} \quad \text{(36 discrete weight vectors)}$$

1. **Calibration Criterion:** Select the weight vector that maximizes the independently measured NS-3 network Packet Delivery Ratio while maintaining Cluster Head lifetime $> 25.0\text{ s}$.
2. **Robustness Bound:** Report performance sensitivity curves demonstrating that small weight variations ($\pm 0.10$) do not cause catastrophic clustering collapse.

---

## 6. Formal Status Declaration

**PROPOSED SPECIFICATION ONLY — NOT IMPLEMENTED OR EXPERIMENTALLY VALIDATED.**  
This document represents a mathematically refined blueprint. No source code modifications have been made to `fitness_evaluator.py` or `pso_optimizer.py`. Implementation will occur in Phase 5 upon human authorization.
