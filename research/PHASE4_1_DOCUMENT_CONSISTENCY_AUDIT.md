# PHASE 4.1 — Cross-Document Scientific Consistency Audit & Reconciliation Matrix

**Project:** *"An Efficient QoS-Aware Hybrid PSO–ML Framework for Adaptive Cluster Head Selection in Flying Ad-Hoc Networks (FANETs)"*  
**Document ID:** `PHASE4_1_DOCUMENT_CONSISTENCY_AUDIT.md`  
**Phase:** 4.1 — Scientific Design Corrections & Readiness Audit  
**Status:** **RESEARCH & DESIGN ONLY — ZERO CODE MODIFICATIONS**

---

## 1. Executive Summary & Purpose

To ensure that the research package forms a coherent, scientifically defensible body of work without internal contradictions, all seven initial Phase 4 documents and the Phase 4.1 specifications were audited across twelve critical architectural dimensions.

This document records the cross-document consistency matrix, identifies the exact discrepancies discovered between preliminary Phase 4 drafts and Phase 4.1 corrections, and formalizes how each contradiction has been resolved.

---

## 2. Cross-Document Consistency Matrix

The following matrix audits the status of each architectural dimension across all research documents:

| Architectural Dimension | Preliminary Phase 4 State | Phase 4.1 Corrected State | Reconciled Documents | Audit Finding |
|---|---|---|---|:---:|
| **1. NS-3 Version** | NS-3.38 / NS-3.40 mentioned | Standardized on **NS-3.38 or NS-3.40** | `FEASIBILITY`, `RADIO_CFG` | **Consistent** |
| **2. Radio Standard & Band** | Conflated 802.11a (5.9 GHz) with 802.11p | Primary: **802.11p (5.89 GHz, 10 MHz)**; Variant: 802.11a (5.18 GHz, 20 MHz) | `FEASIBILITY`, `RADIO_CFG`, `CORRECTIONS` | **Reconciled** |
| **3. ML Prediction Target** | Dual-Target: $[\widehat{\text{PDR}}, \widehat{\text{LET}}]$ | **Option B: Predict PDR only ($\widehat{\text{PDR}}$)**; Analytical Citardauq LET | `ML_VALIDATION`, `PSO_FORM`, `CORRECTIONS` | **Reconciled** |
| **4. Feature Hierarchy** | 10D synthetic flat feature vector | Hierarchical: Node-level, Link-level, Cluster-level | `ML_VALIDATION`, `QOS_LABEL` | **Consistent** |
| **5. Dataset Partitioning** | Mixed mentions of random splitting & seed holdout | **Strict Grouped Holdout:** 4-Fold GroupKFold (seeds) + Untouched Test (`PAIR_02`, Seed 105) | `ML_VALIDATION`, `CORRECTIONS` | **Reconciled** |
| **6. PSO Formulation** | 4 soft objectives + arbitrary $+0.15 \times \widehat{Q}$ bonus | **3 Soft Objectives + 3 Hard Feasibility Filters** (Pre-PSO pruning) | `PSO_FORM`, `CORRECTIONS` | **Reconciled** |
| **7. Multi-Target Redundancy**| PDR and PLR both discussed | **PLR formally eliminated from ML targets** ($r = -1.0$) | `QOS_LABEL`, `ML_VALIDATION` | **Consistent** |
| **8. Energy Separation** | Risk of conflating motor power & radio power | **Strict domain separation:** $P_{\text{mech}} \sim 228\text{ W}$ (telemetry) vs $P_{\text{radio}} \sim 1\text{ W}$ (simulator) | `QOS_LABEL`, `MVE_CRITERIA` | **Consistent** |
| **9. Baseline Methods** | Formula-based comparisons with Gaussian noise | **4 Genuine Algorithms** (Random, HEC, MOBIC, Std PSO) over identical traces | `BASELINES`, `CORRECTIONS` | **Reconciled** |
| **10. Experimental Scale** | Initial scale up to 100 nodes | **Staged Scale Progression:** MVE (2) $\to$ Small (20) $\to$ Medium (30) $\to$ Full (50) | `MVE_CRITERIA`, `EXPERIMENTAL` | **Reconciled** |
| **11. Statistical Units** | Ambiguous sample size (packets vs runs) | **Strictly one complete simulation run per seed** ($N=5$ pilot, $N=10$ confirmatory) | `STATISTICS`, `CORRECTIONS` | **Reconciled** |
| **12. Real Data Scope** | "Real-world validation" claimed loosely | **Track A = Trajectory Replay under Simulated RF** (strictly 2 UAVs, zero swarm claim) | `ML_VALIDATION`, `MVE_CRITERIA` | **Reconciled** |

---

## 3. Discrepancy Reconciliation Log

### Discrepancy 1: Radio Protocol Standard in C++ vs. Design Docs
- **Location:** `implementations/resources/ns3_fanet_simulation.cc` (line 90) vs. `research/PHASE4_EXPERIMENTAL_DESIGN.md` (Section 2).
- **The Issue:** The draft C++ script configured `WIFI_STANDARD_80211a` but set the propagation loss frequency to `5.9e9` (5.9 GHz). Standard 802.11a does not operate at 5.9 GHz.
- **Resolution:** `PHASE4_1_RADIO_CONFIGURATION_FINAL.md` formally establishes **IEEE 802.11p (`WIFI_STANDARD_80211p`) at 5.890 GHz with 10 MHz channel bandwidth** as the project's primary baseline. In Phase 5, `ns3_fanet_simulation.cc` will be updated to match this specification.

### Discrepancy 2: Machine Learning Target Specification
- **Location:** `research/PHASE4_ML_VALIDATION_DESIGN.md` (Section 2.1) vs. `research/PHASE4_PSO_FORMULATION.md` (Section 3).
- **The Issue:** Preliminary ML design proposed predicting both PDR and LET using regression models. However, the geometric analysis module already contains an exact, stabilized Citardauq solver executing in $< 0.8\,\mu\text{s}$.
- **Resolution:** Reconciled in `PHASE4_1_ML_VALIDATION_FINAL.md` and `PHASE4_1_SCIENTIFIC_CORRECTIONS.md`. The ML subsystem will predict **PDR only** ($\widehat{\text{PDR}}_{ij}$). Link Expiration Time will be computed **analytically**, eliminating redundant regression error.

### Discrepancy 3: Soft Penalties vs. Hard Constraints in PSO
- **Location:** `research/PHASE4_PSO_FORMULATION.md` (Section 4.4) vs. legacy `implementations/fitness_evaluator.py`.
- **The Issue:** Preliminary designs applied additive linear penalties for disconnected topologies and battery depletion. Additive penalties can allow invalid solutions to survive if penalty weights are small.
- **Resolution:** Reconciled in `PHASE4_1_PSO_FORMULATION_FINAL.md`. Disconnected topologies are assigned hard $-\infty$ fitness, while battery-depleted drones ($E_{\text{res}} < 0.20$) are pruned prior to particle evaluation.

### Discrepancy 4: Benchmark Baseline Realism
- **Location:** `outputs/performance_evaluation.py` vs. `research/PHASE4_EXPERIMENTAL_DESIGN.md` (Section 4).
- **The Issue:** Legacy code generated comparisons using synthetic mathematical equations.
- **Resolution:** Reconciled in `PHASE4_1_BASELINE_SPECIFICATION.md`. All benchmark curves in Phase 5 will be generated from genuine implementations of Random, HEC, MOBIC, and Standard PSO running over identical NS-3 mobility traces.

---

## 4. Updates to the Scientific Risk Register

Based on the Phase 4.1 critical audit, two newly discovered risks have been added to the master Risk Register:

| Risk ID | Newly Identified Risk | Severity | Likelihood | RPN | Mitigation Strategy |
|---|---|:---:|:---:|:---:|---|
| **R13** | **Radio Standard Frequency Mismatch in NS-3** | 4 (Major) | 3 (Moderate) | **12** | Explicitly set `WIFI_STANDARD_80211p` and verify that NS-3 channel frequency matches physical carrier (5.890 GHz). Enforce through automated NS-3 configuration assertions. |
| **R14** | **Optimizer Regret under ML Uncertainty** | 4 (Major) | 3 (Moderate) | **12** | Implement the **Prediction Exploitation Gap Metric**: measure $\Delta = \widehat{\text{PDR}}_{\text{ML}} - \text{PDR}_{\text{NS3}}$. If gap exceeds $10\%$, flag solution as over-optimistic and trigger model retraining. |

---

## 5. Audit Conclusion

All internal contradictions between the Phase 4 exploratory drafts and Phase 4.1 rigorous specifications have been **fully reconciled**. The research design is now 100% internally consistent, mathematically grounded, and pre-implementation certified.
