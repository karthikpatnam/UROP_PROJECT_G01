# PHASE 4 — Comprehensive Scientific Risk Register & Mitigation Matrix

**Project:** *"An Efficient QoS-Aware Hybrid PSO–ML Framework for Adaptive Cluster Head Selection in Flying Ad-Hoc Networks (FANETs)"*  
**Document ID:** `PHASE4_RISK_REGISTER.md`  
**Phase:** 4 — Research, Feasibility & Experimental Design  
**Status:** **RESEARCH & DESIGN ONLY — ZERO CODE MODIFICATIONS**

---

## 1. Risk Matrix Overview

In advanced FANET research, bridging physical UAV robotics, discrete-event network simulation, and machine learning introduces severe cross-domain vulnerabilities. This risk register identifies 12 critical scientific, algorithmic, and engineering risks, systematically quantifying their **Severity** (1–5), **Likelihood** (1–5), and resulting **Risk Priority Number (RPN = Severity $\times$ Likelihood)**, along with concrete, actionable mitigation protocols.

```
       5 | [R05]             [R01]             [R07]
   S   4 | [R08]             [R04]   [R02]     [R03]
   E   3 |         [R09]     [R06]   [R10]
   V   2 |                   [R11]   [R12]
       1 |
         +-------------------------------------------
             1       2         3       4         5
                       LIKELIHOOD
   Legend: High Risk (RPN >= 15), Moderate Risk (8 <= RPN < 15), Low Risk (RPN < 8)
```

---

## 2. Detailed Risk Registry & Actionable Mitigations

| Risk ID | Risk Category | Risk Description & Scientific Impact | Severity (1-5) | Likelihood (1-5) | RPN | Actionable Mitigation Strategy | Verification & Monitoring Metric |
|---|---|---|:---:|:---:|:---:|---|---|
| **R01** | **Simulation-to-Reality Gap** | High-fidelity NS-3 simulations assume idealized isotropic antennas, planar ground reflections, and standard 802.11 MAC, whereas physical multirotor airframes experience propeller modulation, battery-dependent RF power drops, and airframe shielding. | 5 (Critical) | 3 (Moderate) | **15** | Incorporate Nakagami-m fading with fading parameter $m=1.5$ to account for propeller-induced signal fluctuation; benchmark against real AMOVFLY dual-drone telemetry in Track A. | Track A Link Degradation Gap ($\le 10\%$ difference between modeled and empirical bounds). |
| **R02** | **Two-Node Real Mobility Scope** | AMOVFLY provides real synchronized flight records for strictly 2 UAVs per pair. Claiming this validates a 50-node real swarm is scientifically fraudulent. | 4 (Major) | 4 (High) | **16** | Strictly isolate Track A (Real 2-UAV flight validation) from Track B (Synthetic 20-100 node scalability). Explicitly label all Track B results as `SIMULATED`. Never duplicate drones. | Documented dual-track separation in all presentation and research reports. |
| **R03** | **Temporal & Spatial Data Leakage** | Consecutive trajectory frames at $\Delta t = 0.2\text{ s}$ are highly autocorrelated. Standard random row splitting causes the ML regressor to memorize specific flights, yielding deceptive $R^2 > 0.99$. | 4 (Major) | 5 (Very High)| **20** | Enforce strict **Grouped Holdout Partitioning**: Train on `PAIR_01`, evaluate on `PAIR_02`. For synthetic experiments, split strictly by independent random mobility seeds (GroupKFold). | Verification that no rows sharing `sim_run_id` or `flight_id` appear in both train and test. |
| **R04** | **ML Error Propagation into PSO** | If ML regressors hallucinate or overpredict QoS ($\widehat{\text{PDR}} = 0.95$ when physical reality is $0.50$), PSO will aggressively select this defective node as CH, degrading the entire network. | 4 (Major) | 3 (Moderate) | **12** | Implement **Independent Simulator Verification**: All final network QoS evaluations must be measured by running the elected CH configuration inside NS-3, never relying solely on predicted fitness. | Robustness Degradation Gap: $\frac{\text{PDR}(\mathcal{CH}^*_{\text{sim}}) - \text{PDR}(\mathcal{CH}^*_{\text{ML}})}{\text{PDR}(\mathcal{CH}^*_{\text{sim}})} < 5\%$. |
| **R05** | **Propulsion vs. Radio Energy Conflation** | Multirotor lift power ($\sim 228\text{ W}$) is 3 orders of magnitude larger than radio transceiver power ($\sim 1\text{ W}$). Treating AMOVFLY motor power as network energy corrupts communication efficiency metrics. | 5 (Critical) | 1 (Low, Post-Audit)| **5** | Enforce strict provenance labeling: $P_{\text{mech}}$ is marked `REAL TELEMETRY` (flight dynamics), while $E_{\text{radio}}$ is marked `DIRECT SIMULATOR MEASUREMENT` (NS-3 energy model). | Automated unit test checking that $E_{\text{radio}} \le 5\text{ W}$. |
| **R06** | **Arbitrary Dynamic Fitness Weights** | Dynamic weighting factors ($w_{\text{energy}}, w_{\text{dist}}, w_{\text{let}}, w_{\text{mob}}$) adjusted via velocity variance might lack physical calibration, causing unstable CH turnover. | 3 (Moderate) | 3 (Moderate) | **9** | Perform formal ablation study: Compare dynamic weights against equal static weights ($0.25$ each) across all 4 scenarios. Calibrate weighting boundaries using grid search. | Coefficient sensitivity curves demonstrating monotonic convergence stability. |
| **R07** | **Unfair Baseline Comparison** | Comparing against literature baselines (Standard PSO, MFO, GWO-PSO) using synthetic mathematical formulas rather than genuine protocol implementations invalidates research claims. | 5 (Critical) | 4 (High) | **20** | Implement true baseline implementations inside the shared evaluation framework under identical 3D trajectories, radio parameters, packet loads, and random seeds. | Codebase parity check ensuring all baseline functions execute identical trace files. |
| **R08** | **Synthetic Mobility Kinematic Bias** | Synthetic Gauss-Markov 3D models can generate unrealistic instantaneous step changes in velocity or ignore aerodynamic turn radius limits. | 4 (Major) | 2 (Low) | **8** | Calibrate Gauss-Markov memory parameter ($\alpha = 0.75$) and maximum acceleration limits ($a_{\max} \le 8\text{ m/s}^2$) against empirical distributions observed in AMOVFLY. | Kolmogorov-Smirnov test comparing synthetic velocity distributions against real telemetry. |
| **R09** | **Excessive Simulation Wall-Clock Cost** | Simulating 100 UAV nodes over 60 seconds with packet-level CSMA/CA across 10 seeds and 6 algorithms requires $100 \times 10 \times 6 = 6,000$ simulation runs, risking combinatorial compute explosion. | 3 (Moderate) | 3 (Moderate) | **9** | Use a decoupled offline dataset generation workflow: run NS-3 over representative scenarios to generate the offline ML training dataset once; use headless batch C++ runs with multi-threading. | Total execution runtime logging per seed ($\le 45\text{ s}$ per 60s scenario). |
| **R10** | **Cross-Platform Host Incompatibilities** | NS-3 is predominantly a Linux POSIX tool; compiling and executing on Windows 11 host environments frequently encounters toolchain failures. | 3 (Moderate) | 4 (High) | **12** | Containerize the NS-3 execution environment inside a standardized Docker container (Ubuntu 22.04 LTS + NS-3.40 pre-built) or execute via WSL2 CLI with file-based IPC. | Dockerfile verification producing identical bit-exact traces on Windows and Linux. |
| **R11** | **Target Multicollinearity in ML** | Training regressors simultaneously on PDR and Packet Loss Ratio (PLR) introduces mathematical redundancy ($r = -1.0$), degrading model generalization. | 2 (Minor) | 3 (Moderate) | **6** | Formally eliminate PLR from ML training targets. Retain PDR as the sole delivery reliability target; calculate PLR as a derived post-processing metric ($1 - \text{PDR}$). | Variance Inflation Factor (VIF) $< 5.0$ across all retained ML prediction targets. |
| **R12** | **Heuristic Metric Misrepresentation** | The mobility similarity score $S_{ij}$ defaults to $0.85$ instead of $1.0$ for co-located hovering drones. Presenting it as a validated physical invariant invites peer-review rejection. | 2 (Minor) | 4 (High) | **8** | Formally classified $S_{ij}$ as `EXPLORATORY_HEURISTIC` in metadata and documentation; added zero-velocity guard to prevent anomalous clustering under hovering conditions. | Documented heuristic labeling in `feature_provenance.json` and audit reports. |

---

## 3. High-Priority Mitigation Execution Roadmap

The three highest-priority risks (RPN $\ge 15$) are assigned immediate mitigation ownership:

1. **R07 (Unfair Baselines — RPN 20):** In Phase 5, eliminate all formula-based baseline code in `performance_evaluation.py`. Implement true algorithmic baselines (Random, HEC, MOBIC, Standard PSO, Pure ML) executing over identical NS-3 traces.
2. **R03 (Data Leakage — RPN 20):** Implement `GroupKFold` and `GroupShuffleSplit` in the ML training pipeline before any model fitting occurs. Evaluate strictly on held-out flight `PAIR_02` and independent simulation seeds.
3. **R02 (Two-Node Scope — RPN 16):** Enforce strict visual and textual separation between Track A and Track B across all diagrams, manuscripts, and presentation slides.
