# Phase 3.1 — Scientific & Numerical Corrections Record

This document records all exact numerical, algorithmic, and provenance corrections made during **Phase 3.1: Independent Numerical Verification & Scientific Audit**.

---

## 1. Algorithmic Correction: Numerically Stable Quadratic Geometric LET Formulation

### Identified Issue
In `data_engineering/geometric_analysis.py`, the quadratic root for link expiration time was originally computed via the standard textbook formula:
$$t_{\text{expire}} = \frac{-b + \sqrt{b^2 - 4ac}}{2a}$$
When drones diverge along the line of sight ($b > 0$), as relative acceleration or velocity becomes small, $\sqrt{b^2 - 4ac} \approx b$. Subtracting $b$ from $\sqrt{b^2 - 4ac}$ produces subtractive cancellation (loss of precision in IEEE 754 float64).

### Resolution & Code Correction
Replaced with the mathematically identical **Citardauq / Muller stable formulation** in [`data_engineering/geometric_analysis.py`](file:///p:/UROP_PROJECT_G01/data_engineering/geometric_analysis.py):
- When $b > 0$:
  $$t_{\text{expire}} = \frac{-2c}{b + \sqrt{b^2 - 4ac}}$$
  *(Since $c \le 0$ for connected nodes, $-2c \ge 0$, and the denominator is a strict addition of positive numbers, eliminating subtractive cancellation).*
- When $b \le 0$:
  $$t_{\text{expire}} = \frac{-b + \sqrt{b^2 - 4ac}}{2a}$$
- Similarly, for approaching disconnected nodes ($b < 0, c > 0$):
  $$t_{\text{entry}} = \frac{2c}{-b + \sqrt{b^2 - 4ac}}$$

---

## 2. Velocity Threshold Tolerance Calibration

### Identified Issue
In `compute_geometric_let`, the zero-relative-velocity regime was gated by `tol = 1e-6`. Because $a = \mathbf{v} \cdot \mathbf{v}$ has units of $(\text{m/s})^2$, a threshold of $10^{-6}$ caused relative velocities smaller than $1\text{ mm/s}$ ($10^{-3}\text{ m/s}$) to be prematurely classified as stationary ($\text{LET} = \infty$).

### Resolution
Calibrated `tol` to $10^{-9}\text{ (m/s)}^2$, corresponding to a physical threshold of $\approx 0.03\text{ mm/s}$. Speeds between $0.1\text{ mm/s}$ and $1\text{ mm/s}$ are now solved with full precision via the stable Citardauq formulation.

---

## 3. Metric Classification: Mobility Similarity Labeled Exploratory

### Identified Issue
The group mobility similarity score:
$$S_{ij} = 0.4 S_{\text{spatial}} + 0.3 S_{\text{speed}} + 0.3 S_{\text{dir}}$$
was inherited from legacy `implementations/cluster_formation.py`. It uses heuristic weights ($0.4, 0.3, 0.3$) and an arbitrary $100\text{ m}$ spatial scaling divisor. Furthermore, when both drones hover stationary ($\mathbf{v}_1 = \mathbf{0}, \mathbf{v}_2 = \mathbf{0}$), directional cosine similarity defaults to neutral $0.5$, penalizing two co-located stationary drones to $S = 0.85$ instead of $1.0$.

### Resolution
In [`data_engineering/feature_export.py`](file:///p:/UROP_PROJECT_G01/data_engineering/feature_export.py) and [`data/metadata/feature_provenance.json`](file:///p:/UROP_PROJECT_G01/data/metadata/feature_provenance.json):
- Reclassified `mobility_similarity` from `GEOMETRIC_MODEL` to **`EXPLORATORY_HEURISTIC`**.
- Added documentation explicitly stating that $S_{ij}$ is an exploratory heuristic that must not be used as a validated clustering feature without empirical ablation.

---

## 4. Reconciliation of Report Statistics with Synchronized CSV Data

### Identified Issue
In `research/PHASE3_RESULTS.md`, distance summary statistics were previously reported from an earlier asynchronous draft (reporting mean distance $48.24\text{ m}$ for Pair 1 and $51.10\text{ m}$ for Pair 2).

### Resolution
Directly recomputed and updated in [`research/PHASE3_RESULTS.md`](file:///p:/UROP_PROJECT_G01/research/PHASE3_RESULTS.md) using exact script outputs from `pair_01_synchronized_trajectory.csv` and `pair_02_synchronized_trajectory.csv`:
- **`PAIR_01` Distance:** Min $= 9.55\text{ m}$, Max $= 92.63\text{ m}$, Mean $= 52.70 \pm 18.94\text{ m}$.
- **`PAIR_01` Rel Speed:** Min $= 0.04\text{ m/s}$, Max $= 12.70\text{ m/s}$, Mean $= 4.38 \pm 2.30\text{ m/s}$.
- **`PAIR_01` Radial Velocity:** Min $= -11.95\text{ m/s}$, Max $= +12.16\text{ m/s}$, Mean $= -0.01\text{ m/s}$.
- **`PAIR_02` Distance:** Min $= 2.30\text{ m}$, Max $= 95.30\text{ m}$, Mean $= 58.23 \pm 19.08\text{ m}$.
- **`PAIR_02` Rel Speed:** Min $= 0.04\text{ m/s}$, Max $= 12.00\text{ m/s}$, Mean $= 4.20 \pm 1.95\text{ m/s}$.
- **`PAIR_02` Radial Velocity:** Min $= -10.25\text{ m/s}$, Max $= +10.29\text{ m/s}$, Mean $= +0.13\text{ m/s}$.

---

## 5. Formalization of Link Session vs Transition Counting Convention

### Identified Issue
Apparent ambiguity between "30 transitions" and "15 distinct sessions" at $R = 50\text{ m}$ for Pair 1.

### Resolution
Timestamp-level analysis of the binary sequence $A_{12}(t) = \mathbb{I}(d_{12}(t) \le 50.0)$ revealed:
- Initial state at $t=0$: **Connected** ($A_{12}(0) = 1$, distance $\approx 20\text{ m} \le 50\text{ m}$).
- Final state at $t=559.8\text{ s}$: **Connected** ($A_{12}(559.8) = 1$).
- Total link loss events ($1 \to 0$): **15 disappearances**.
- Total link reconnection events ($0 \to 1$): **15 appearances**.
- Total transitions: $15 + 15 = \mathbf{30}\text{ transitions}$.
- **Contiguous Session Count:** Because the flight begins connected and ends connected, there are:
  - 1 initial session ($t=0$ to first disconnection)
  - 14 complete intermediate sessions
  - 1 final session (last reconnection to $t=559.8\text{ s}$)
  - Total contiguous active periods = $1 + 14 + 1 = \mathbf{16}\text{ sessions}$.
The earlier mention of "15 sessions" informally counted the 15 reconnection appearances and omitted the initial boundary session. The formal counting convention is now documented.

---

## 6. Test Suite Expansion

Added analytical test `test_let_numerical_stability_small_velocity` in [`tests/test_geometric_analysis.py`](file:///p:/UROP_PROJECT_G01/tests/test_geometric_analysis.py), verifying that Citardauq quadratic evaluation avoids floating-point subtractive cancellation for small relative speeds ($10^{-4}\text{ m/s}$). Total tests in project suite increased from 49 to **50 passed tests (100% success rate)**.
