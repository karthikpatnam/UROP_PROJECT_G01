# PHASE 3 — Integration Plan: Real UAV Mobility Integration & Geometric FANET Analysis

## 1. Executive Context & Objectives

This document establishes the architecture and design for **Phase 3** of the research project:
> *"An Efficient QoS-Aware Hybrid PSO–ML Framework for Adaptive Cluster Head Selection in Flying Ad-Hoc Networks (FANETs)"*

### Primary Objectives of Phase 3
1. **Real Mobility Integration:** Ingest clean, synchronized, 3D metric trajectory records from the real AMOVFLY dataset (`data/processed/amovfly/`) into a standardized mobility playback interface.
2. **Geometric FANET Analysis:** Implement mathematically rigorous 3D distance, relative velocity vector, radial separation rate, and quadratic geometric Link Expiration Time (LET) calculations.
3. **Geometric Topology & Churn Tracking:** Track dynamic time-varying connectivity graphs, neighbor sets, connected components, and link churn across experimental communication radii ($10\text{m}, 25\text{m}, 50\text{m}, 75\text{m}, 100\text{m}$).
4. **Feature Extraction & Provenance:** Generate verified feature matrices documenting exact provenance without generating synthetic QoS labels or retraining models.
5. **Architectural Preservation:** Guarantee zero regressions in existing code (`inputs/`, `implementations/`, `outputs/`).

---

## 2. Existing Architecture Analysis

The existing codebase consists of three layered subsystems:

```
[Layer 1: inputs/]
   ├── uav_network.py        -> UAVNode, GaussMarkov3DMobility, FANETEnvironment
   ├── feature_extraction.py -> FeatureExtractor (10D heuristic features)
   └── input_system.py       -> FANETInputConfig, InputSystem orchestrator

[Layer 2: implementations/]
   ├── ml_qos_predictor.py   -> MLQoSPredictor (Offline XGBoost / SVR on synthetic data)
   ├── fitness_evaluator.py  -> QoSFitnessEvaluator (4-factor adaptive weighting)
   ├── pso_optimizer.py      -> AdaptivePSOOptimizer (APSO CH selection)
   ├── cluster_formation.py  -> ClusterFormationEngine (Mobility similarity S_ij & re-clustering)
   └── implementation_system.py -> Pipeline orchestrator

[Layer 3: outputs/]
   ├── performance_evaluation.py -> Benchmarks & QoS metrics
   └── output_system.py          -> Visualizations & exports
```

### Key Architectural Characteristics
- In `inputs/uav_network.py`, nodes are instances of `UAVNode`, tracking:
  - `position`: `np.ndarray([x, y, z])` (Cartesian coordinates in meters)
  - `velocity`: `np.ndarray([vx, vy, vz])` (Velocity vector in m/s)
  - `tx_range`: Communication radius in meters
  - `residual_energy`: Battery/energy level
- In `inputs/uav_network.py`, `FANETEnvironment.compute_3d_kinematic_let(node_i, node_j)` computes a quadratic LET estimate.
- In `implementations/cluster_formation.py`, `ClusterFormationEngine.compute_similarity_score(node_i, node_j)` computes group mobility similarity $S_{ij} = \alpha_1 S_{spatial} + \alpha_2 S_{speed} + \alpha_3 S_{dir}$.

---

## 3. Integration Point & Adapter Design

### The Core Integration Challenge
The existing `FANETEnvironment` assumes a synthetic swarm of $N=50$ nodes moving via `GaussMarkov3DMobility` within a static $[0, 1000]\text{ m}$ box. However, the real AMOVFLY dataset contains **two physical UAVs per simultaneous flight pair** flying in a real $\sim 130\text{ m} \times 80\text{ m} \times 40\text{ m}$ corridor.

### Adapter Design (`data_engineering/mobility_adapter.py`)
To prevent corrupting existing simulations while enabling real-data playback:
1. **Separation of Concerns:** The adapter acts as an immutable trajectory provider. It does NOT modify `UAVNode` or `FANETEnvironment`.
2. **Stateful Trajectory Playback:**
   - Exposes discrete time-step advancement: `step(dt)` or direct timestamp indexing `get_state_at_time(t)` / `get_state_at_index(idx)`.
   - Returns standard `UAVNode` instances or clean state dictionaries with exact coordinates, velocities, accelerations, and battery levels.
3. **Boundary Protection (No Extrapolation):**
   - Strictly enforces $t \in [t_{start}, t_{end}]$. Requesting times outside the observed flight raises a clear boundary exception or clamps with an explicit `UNAVAILABLE` flag.
4. **Data Provenance Preservation:**
   - Every state inspection retains its `data_source_flag` (`DIRECT_MEASUREMENT`, `INTERPOLATED`).

```mermaid
flowchart TD
    A["Raw Processed Trajectories\n(data/processed/amovfly/*.csv)"] --> B["RealMobilityAdapter\n(data_engineering/mobility_adapter.py)"]
    B --> C["Trajectory Playback Engine\n- Step-by-step or Timestamp Indexing\n- Deterministic No-Extrapolation Bounds"]
    C --> D["UAVNode State Mapping\n(pos, vel, accel, battery, flag)"]
    D --> E["Geometric Analysis Layer\n(geometric_analysis.py)"]
    D --> F["Topology & Churn Tracker\n(topology.py)"]
    E & F --> G["Feature Export Pipeline\n(feature_export.py)"]
```

---

## 4. Modules to be Created

| Module Name | File Location | Responsibility |
|---|---|---|
| **Mobility Adapter** | `data_engineering/mobility_adapter.py` | Trajectory playback, timestamp handling, state generation, boundary enforcement. |
| **Geometric Analysis** | `data_engineering/geometric_analysis.py` | 3D distance, relative velocity vector, relative speed, radial velocity, mobility similarity, and quadratic geometric LET solver. |
| **Topology & Graph** | `data_engineering/topology.py` | Geometric neighbor detection ($d_{ij} \le R$), time-dependent graph snapshots, connected components, link appearance/disappearance, link churn. |
| **Feature Export** | `data_engineering/feature_export.py` | Generation of standardized feature matrices from real mobility with machine-readable provenance metadata. |
| **Research Artifacts** | `research/PHASE3_LIMITATIONS.md`<br>`research/PHASE3_RESULTS.md` | Formal experimental limitations and empirical results report. |
| **Automated Tests** | `tests/test_mobility_adapter.py`<br>`tests/test_geometric_analysis.py`<br>`tests/test_topology.py`<br>`tests/test_feature_export.py` | Dedicated deterministic pytest suites covering all mathematical edge cases. |

---

## 5. Mathematical Formulations

### 5.1 3D Euclidean Distance
For UAVs $i$ and $j$ at local ENU positions $\mathbf{p}_i(t) = [x_i, y_i, z_i]^T$ and $\mathbf{p}_j(t) = [x_j, y_j, z_j]^T$:
$$d_{ij}(t) = \|\mathbf{p}_i(t) - \mathbf{p}_j(t)\| = \sqrt{(x_i - x_j)^2 + (y_i - y_j)^2 + (z_i - z_j)^2}$$

### 5.2 Relative Velocity & Radial Separation Rate
- Relative velocity vector:
  $$\mathbf{v}_{ij}(t) = \mathbf{v}_i(t) - \mathbf{v}_j(t) = [v_{x,i} - v_{x,j}, \; v_{y,i} - v_{y,j}, \; v_{z,i} - v_{z,j}]^T$$
- Relative speed magnitude:
  $$s_{ij}(t) = \|\mathbf{v}_{ij}(t)\| = \sqrt{\mathbf{v}_{ij} \cdot \mathbf{v}_{ij}}$$
- Radial separation velocity (rate of change of distance $\dot{d}_{ij}(t)$):
  $$v_{\text{radial}, ij}(t) = \frac{\mathbf{r}_{ij}(t) \cdot \mathbf{v}_{ij}(t)}{\|\mathbf{r}_{ij}(t)\|} = \frac{(x_i - x_j)(v_{x,i} - v_{x,j}) + (y_i - y_j)(v_{y,i} - v_{y,j}) + (z_i - z_j)(v_{z,i} - v_{z,j})}{d_{ij}(t)}$$
  - If $v_{\text{radial}} > 0$: UAVs are moving apart.
  - If $v_{\text{radial}} < 0$: UAVs are approaching each other.
  - If $v_{\text{radial}} = 0$: Pure tangential motion or constant separation.

### 5.3 Geometric Link Expiration Time (LET)
Given communication radius $R$, relative position $\mathbf{r} = \mathbf{p}_i - \mathbf{p}_j$, and relative velocity $\mathbf{v} = \mathbf{v}_i - \mathbf{v}_j$:
$$\|\mathbf{r} + \mathbf{v} t\|^2 = R^2 \iff (\mathbf{v} \cdot \mathbf{v}) t^2 + 2(\mathbf{r} \cdot \mathbf{v}) t + (\mathbf{r} \cdot \mathbf{r} - R^2) = 0$$
Let $a = \mathbf{v} \cdot \mathbf{v}$, $b = 2(\mathbf{r} \cdot \mathbf{v})$, $c = \|\mathbf{r}\|^2 - R^2$.

#### Condition Matrix:
1. **Stationary / Zero Relative Velocity ($a < 10^{-6}$):**
   - If $\|\mathbf{r}\| \le R$: Link remains connected indefinitely (returns $\infty$ or max horizon $t_{\max}$).
   - If $\|\mathbf{r}\| > R$: Link is disconnected (returns `None` / 0.0).
2. **Currently Connected ($\|\mathbf{r}\| \le R \implies c \le 0$):**
   - Discriminant $\Delta = b^2 - 4ac \ge b^2 \ge 0$.
   - Positive departure time:
     $$t_{\text{expire}} = \frac{-b + \sqrt{b^2 - 4ac}}{2a}$$
3. **Currently Disconnected ($\|\mathbf{r}\| > R \implies c > 0$):**
   - Must NOT be reported as an existing link LET.
   - If moving toward each other ($b < 0$) and $\Delta \ge 0$, predicted link-entry time is $t_{\text{entry}} = \frac{-b - \sqrt{\Delta}}{2a}$.

### 5.4 Geometric Topology & Link Churn
- Link indicator: $A_{ij}(t) = \mathbb{I}(d_{ij}(t) \le R)$.
- Link churn between consecutive snapshots $t_{k-1}$ and $t_k$:
  $$\text{Churn}(t_k) = \sum_{i < j} |A_{ij}(t_k) - A_{ij}(t_{k-1})| = N_{\text{appearance}} + N_{\text{disappearance}}$$

---

## 6. Compatibility & Code Preservation

- **Zero Breaking Changes:** `inputs/uav_network.py` and `implementations/` will remain untouched.
- **Node API Parity:** The adapter provides `UAVNode` objects compatible with any existing code expecting `.position`, `.velocity`, `.speed`, and `.residual_energy`.
- **Honest Swarm Scale:** Because AMOVFLY contains pairs of simultaneous UAVs, tests and analyses are framed around 2-node links and interaction metrics without pretending to have a 50-node swarm.

---

## 7. Testing Strategy

1. **Unit Tests:** Deterministic analytic cases for all geometric functions (stationary, collinear, orthogonal, boundary cases).
2. **Trajectory Tests:** Playback verification on `PAIR_01` and `PAIR_02`.
3. **Edge Case Tests:** Handling of $a=0$, $d=R$, $d>R$, negative roots.
4. **Regression Tests:** Verify Phase 2 test suite and baseline pipeline continue passing.
