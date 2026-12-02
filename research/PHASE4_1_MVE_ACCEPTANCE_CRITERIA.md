# PHASE 4.1 — Minimum Viable Experiment (MVE) Acceptance Criteria & Track Boundaries

**Project:** *"An Efficient QoS-Aware Hybrid PSO–ML Framework for Adaptive Cluster Head Selection in Flying Ad-Hoc Networks (FANETs)"*  
**Document ID:** `PHASE4_1_MVE_ACCEPTANCE_CRITERIA.md`  
**Phase:** 4.1 — Scientific Design Corrections & Readiness Audit  
**Status:** **RESEARCH & DESIGN ONLY — ZERO CODE MODIFICATIONS**

---

## 1. Executive Summary & Purpose of the MVE

Before executing large-scale multi-node swarm simulations, a **Minimum Viable Experiment (MVE)** must be executed under **Track A (AMOVFLY Real-Trajectory Replay)**.

The purpose of the MVE is strictly engineering and pipeline verification: it proves that the toolchain can ingest real UAV telemetry, transform coordinates, generate valid NS-3 mobility traces, execute discrete-event packet transmissions, and parse structured QoS metrics with bit-exact repeatability.

### Critical Scope Demarcation:
- **What Track A MVE Proves:** Confirms that the end-to-end data pipeline functions correctly and that real-world multirotor acceleration and distance changes drive expected RF path loss and packet delivery dynamics in simulation.
- **What Track A MVE Does NOT Prove:** Does **not** prove the superiority of the hybrid PSO-ML clustering algorithm, does **not** evaluate multi-cluster formation, does **not** test multi-hop routing, and does **not** validate physical hardware RF performance.

---

## 2. Track A MVE Specification & Scope

### 2.1 Physical Setup
- **Aircraft Record:** AMOVFLY `PAIR_01` (`UavR_P200VarAS4_5` & `UavY_P0Random_3`).
- **Nodes:** Strictly 2 UAVs (`Node 0 = UAV_RED`, `Node 1 = UAV_YELLOW`).
- **Duration:** Exactly $559.80\text{ seconds}$ ($2,800\text{ timesteps}$ at $\Delta t = 0.200\text{ s}$).
- **Kinematic Envelope:** Inter-UAV distance ranges from $9.55\text{ m}$ to $92.63\text{ m}$; relative speed ranges from $0.04\text{ m/s}$ to $12.70\text{ m/s}$.
- **Simulated Communication:** IEEE 802.11p (5.9 GHz, 10 MHz, 21 dBm) with 100 Kbps UDP CBR stream transmitted from Node 0 to Node 1.

---

## 3. Strict MVE Pass / Fail Acceptance Criteria

The MVE will be declared **FAILED** if any of the following eight validation checks are violated:

| Check ID | Validation Check | Pass Condition / Tolerance | Failure Condition (Triggers Rejection) | Verification Method |
|---|---|---|---|---|
| **CHK-1** | **Temporal Monotonicity** | Timestamps strictly monotonic: $t_{k+1} - t_k = 0.200 \pm 10^{-6}\text{ s}$ across all 2,800 frames | Any negative $\Delta t$, non-monotonic step, or temporal jitter exceeding $1\,\mu\text{s}$ | Automated assertion script on exported trace |
| **CHK-2** | **Zero Sample Loss** | Exactly 2,800 position records per node exported to NS-3 trace | Fewer or more than 2,800 steps recorded in `.trace` | Line count and node state audit in `ns3_helper.py` |
| **CHK-3** | **Coordinate Validity** | 3D Cartesian coordinates $(x, y, z)$ match ENU geodetic conversions within $10^{-4}\text{ m}$ | Any `NaN`, `Inf`, or coordinate discrepancy $> 0.1\text{ mm}$ | Cross-check against `pair_01_synchronized_trajectory.csv` |
| **CHK-4** | **Packet Conservation Law** | Exact packet accounting balance: $N_{\text{tx}} = N_{\text{rx}} + N_{\text{lost}}$ | Discrepancy $|N_{\text{tx}} - (N_{\text{rx}} + N_{\text{lost}})| > 0$ | FlowMonitor XML root attribute reconciliation |
| **CHK-5** | **Zero-Packet Graceful Handling** | When $d > R$ and zero packets arrive ($N_{\text{rx}} = 0$), parser sets $\text{PDR} = 0.0$ and $\text{Delay} = \text{None}$ | Parser throws `ZeroDivisionError`, returns `NaN`, or assigns arbitrary delay | Edge-case unit test on `FlowMonitorParser` |
| **CHK-6** | **Latency Physical Bounds** | All recorded packet delays satisfy $\tau_{\text{prop}} \le \tau_k \le 1.0\text{ s}$ | Any negative delay ($\tau < 0$) or delays smaller than propagation time | Range check on individual packet timestamps |
| **CHK-7** | **Deterministic Repeatability** | Re-running the simulation with identical seed produces bit-exact identical metrics | Any deviation in $N_{\text{tx}}, N_{\text{rx}}, N_{\text{lost}}$, or delay | SHA-256 hash comparison of output `flowmon-results.xml` |
| **CHK-8** | **Energy Model Decoupling** | Radio transceiver energy satisfies $E_{\text{comm}} \le 2.0\text{ W} \times T_{\text{sim}}$ | Aircraft propulsion power ($228\text{ W}$) appears in network energy fields | Schema assertion on output CSV columns |

---

## 4. Track B: Synthetic Swarm Staged Progression

To prevent overambitious initial scale from causing toolchain failures, Track B multi-UAV experiments must follow a **staged scale progression**:

```
+-------------------------------------------------------------------------------------------------------+
|                                  TRACK B STAGED SCALE PROGRESSION                                     |
+-------------------------------------------------------------------------------------------------------+

  Stage 1: Small Swarm Baseline
  -----------------------------
  - Node Count: 20 UAVs
  - Target CHs: K = 2 CHs (10% ratio)
  - Airspace: 500m x 500m x 150m
  - Purpose: Validates multi-particle PSO convergence, cluster membership association, and AODV routing
             with minimal simulation wall-clock overhead (< 15 seconds per run).

  Stage 2: Medium Swarm (Intermediate Scalability)
  -----------------------------------------------
  - Node Count: 30 UAVs
  - Target CHs: K = 3 CHs (10% ratio)
  - Airspace: 750m x 750m x 200m
  - Purpose: Tests cluster load balancing and dynamic re-clustering triggers under moderate density.

  Stage 3: Full-Scale Swarm (Final Research Publication Target)
  -------------------------------------------------------------
  - Node Count: 50 UAVs
  - Target CHs: K = 5 CHs (10% ratio)
  - Airspace: 1000m x 1000m x 300m
  - Purpose: Primary publication benchmark evaluating all 4 competitive baseline schemes across 10 seeds.
+-------------------------------------------------------------------------------------------------------+
```

### Clarification on 100-Node Scale:
- Simulating 100 nodes in NS-3 with packet-level CSMA/CA across multiple routing hops increases event queue processing non-linearly ($\mathcal{O}(N^2)$ due to wireless interference checks).
- **Rule:** 100-node simulations are classified as an **optional asymptotic stress test**, not a prerequisite for the primary research paper. The core publication findings will be anchored firmly on the 20-, 30-, and 50-node staged experiments.

---

## 5. Summary & Acceptance Gate

Passing the Track A MVE is the **mandatory gate condition** for beginning Phase 5. If any MVE check fails, simulation execution must halt immediately until the root cause is resolved.
