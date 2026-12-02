# PHASE 4 — Executive Recommendations & Implementation Roadmap

**Project:** *"An Efficient QoS-Aware Hybrid PSO–ML Framework for Adaptive Cluster Head Selection in Flying Ad-Hoc Networks (FANETs)"*  
**Document ID:** `PHASE4_RECOMMENDATION.md`  
**Phase:** 4 — Research, Feasibility & Experimental Design  
**Status:** **RESEARCH & DESIGN ONLY — ZERO CODE MODIFICATIONS**

---

## 1. Executive Summary

Phase 4 establishes the scientific, algorithmic, and experimental blueprints required to transition this FANET project from synthetic heuristic formulas to a defensible, publication-grade research framework. This document provides clear, definitive answers to the 9 core strategic questions governing the project's future execution.

---

## 2. Answers to the 9 Core Strategic Questions

### 1. What simulator should we use?
**Recommendation: NS-3 (Network Simulator 3, Release 3.38 or 3.40) inside a standardized Linux/WSL2 or Docker container, connected via a decoupled File-Based CLI Interface.**
- *Rationale:* NS-3 is the recognized gold standard in wireless ad-hoc and vehicular network research, offering fully validated IEEE 802.11a/p MAC/PHY models, 3D propagation models, FlowMonitor instrumentation, and discrete-event timing without clock drift.
- *Architecture:* Python orchestrates mobility and extracts features $\to$ exports `.trace` and `config.json` $\to$ NS-3 executes headlessly in C++ $\to$ writes `flowmon-results.xml` $\to$ Python parses results into tabular ground truth.

### 2. What should we simulate first?
**Recommendation: Simulate Track A (Dual-UAV Real AMOVFLY Flight Validation) with `PAIR_01` first.**
- *Rationale:* Simulating the 2-node real flight establishes an immediate, verified empirical anchor. It exercises the entire pipeline (telemetry ingestion $\to$ coordinate transformation $\to$ NS-3 trace export $\to$ packet transmission $\to$ FlowMonitor metric extraction) with minimal computational complexity ($559.8\text{ s}$ of real flight at $\Delta t = 0.2\text{ s}$). Once the 2-UAV pipeline is validated, scaling to Track B synthetic swarms is mathematically and architecturally trivial.

### 3. What QoS metrics should be retained?
**Recommendation: Retain 4 primary non-redundant metrics, strictly decoupled from aircraft telemetry:**
1. **Packet Delivery Ratio ($\text{PDR} \in [0.0, 1.0]$):** Primary delivery reliability metric at the application layer.
2. **Mean and 95th Percentile Latency ($\bar{\tau}, \tau_{95} \ge 0\text{ ms}$):** Critical for real-time UAV command, control, and telemetry QoS SLAs.
3. **Network Throughput ($\text{Thr} \ge 0\text{ Kbps}$):** Effective payload delivery capacity.
4. **Radio Transceiver Energy ($E_{\text{radio}} \ge 0\text{ J}$):** Computed via `ns3::WifiRadioEnergyModel` ($\sim 1\text{ W}$).
- *Eliminated:* Packet Loss Ratio (PLR) is eliminated from ML training because $\text{PLR} = 1 - \text{PDR}$ is mathematically redundant. Aircraft motor power from AMOVFLY ($\sim 228\text{ W}$) is retained under aircraft telemetry, but **never** conflated with network communication energy.

### 4. What should the ML model predict?
**Recommendation: Train a Dual-Target ML Regressor (XGBoost + SVR) predicting physical link metrics rather than an arbitrary "QoS score":**
- **Head 1:** Expected Packet Delivery Ratio ($\widehat{\text{PDR}}_{ij} \in [0, 1]$).
- **Head 2:** Expected Link Expiration Time / Link Lifetime ($\widehat{\text{LET}}_{ij} \in [0, 100\text{ s}]$).
- *Rationale:* Predicting physical quantities allows the downstream PSO optimizer to apply grounded multi-objective trade-offs, rather than optimizing for a hand-crafted heuristic weighting.

### 5. How should data be split?
**Recommendation: Enforce Strict Grouped Partitioning by Flight Scenario and Simulation Seed (Zero Random Row Splitting):**
- **Track A (Real Data):** Train on `PAIR_01` ($559.8\text{ s}$); hold out `PAIR_02` ($527.4\text{ s}$) as an unseen real flight test benchmark.
- **Track B (Synthetic Data):** Partition by independent simulation runs and random seeds (e.g. 70% seeds for training, 15% validation, 15% holdout test).
- *Rationale:* Eliminates temporal autocorrelation leakage across consecutive $5\text{ Hz}$ frames, ensuring reported $R^2$ reflect genuine physical generalization.

### 6. How should PSO consume ML predictions?
**Recommendation: Use predicted QoS as objective terms in a multi-objective fitness function with hard penalty constraints, validated by an Independent Simulator Execution:**
- **Fitness Terms:** $\mathcal{F} = w_1 \widehat{\text{PDR}} + w_2 \widehat{\text{LET}} + w_3 E_{\text{res}} + w_4 \text{Proximity} - \mathcal{P}_{\text{penalties}}$.
- **Hard Constraints:** Coverage constraint ($\min d_{i, \text{CH}} \le R$), maximum cluster capacity ($|C_j| \le C_{\max}$), and battery disqualification ($E_{\text{res}} \ge 0.20$).
- **Independent Verification:** The elected CH set is re-executed inside NS-3 to record actual simulated QoS, proving that the system does not fall victim to ML prediction errors.

### 7. What is the minimum viable experiment (MVE)?
**Recommendation: The Minimum Viable Experiment consists of:**
1. Exporting AMOVFLY `PAIR_01` trajectory into `outputs/traces/pair_01_amovfly.trace`.
2. Executing a headless NS-3 simulation with 802.11a ad-hoc WiFi transmitting 100 Kbps UDP CBR traffic between the two drones over the 559.8s mission.
3. Parsing `flowmon-results.xml` into `pair_01_simulated_qos.csv`.
4. Plotting empirical PDR and Delay curves against Inter-UAV Distance and Geometric LET.

### 8. What are the next implementation steps (Phase 5)?
1. **Containerize / Build NS-3:** Set up the headless NS-3 (v3.38 or v3.40) executable inside a Docker container or WSL2.
2. **Update C++ Script (`ns3_fanet_simulation.cc`):** Upgrade the script to accept dynamic cluster assignments via JSON/CLI arguments rather than hardcoded CH arrays.
3. **Execute Track A Minimum Viable Experiment:** Run the 2-node simulation on real AMOVFLY trajectories.
4. **Execute Track B Parameter Sweep:** Generate the multi-seed synthetic dataset for Scenarios 1–3.
5. **Retrain ML Regressors on Simulator Ground Truth:** Replace `generate_synthetic_training_data()` in `ml_qos_predictor.py` with the new dataset.
6. **Implement True Literature Baselines:** Replace the formulaic baselines in `performance_evaluation.py` with genuine implementations (Random, HEC, MOBIC, Standard PSO, Pure ML) executing over identical NS-3 traces.

### 9. What should be avoided?
1. **DO NOT** clone or duplicate AMOVFLY drones to invent a synthetic 50-drone "real" swarm.
2. **DO NOT** use random row splitting on time-series trajectory data.
3. **DO NOT** conflate aircraft battery motor power ($\sim 228\text{ W}$) with network radio energy ($\sim 1\text{ W}$).
4. **DO NOT** report ML prediction scores as actual network QoS in conference papers or presentations; report actual NS-3 FlowMonitor outputs.
5. **DO NOT** use mathematical formulas with Gaussian noise to simulate literature baselines.
6. **DO NOT** modify existing project algorithms prematurely until simulation ground truth is landed and verified.

---

## 3. Phase 4 Deliverables Checklist

All required Phase 4 research artifacts have been generated in the [`research/`](file:///p:/UROP_PROJECT_G01/research/) directory:

- [x] [`research/PHASE4_SIMULATOR_FEASIBILITY.md`](file:///p:/UROP_PROJECT_G01/research/PHASE4_SIMULATOR_FEASIBILITY.md): In-depth simulator comparison and justified NS-3 recommendation.
- [x] [`research/PHASE4_QOS_LABEL_SPECIFICATION.md`](file:///p:/UROP_PROJECT_G01/research/PHASE4_QOS_LABEL_SPECIFICATION.md): Mathematical formulations, boundary treatments, energy domain separation, and CSV/JSON output schemas.
- [x] [`research/PHASE4_ML_VALIDATION_DESIGN.md`](file:///p:/UROP_PROJECT_G01/research/PHASE4_ML_VALIDATION_DESIGN.md): Dual-target regression formulation, hierarchical feature schema, and grouped leakage-proof validation protocol.
- [x] [`research/PHASE4_PSO_FORMULATION.md`](file:///p:/UROP_PROJECT_G01/research/PHASE4_PSO_FORMULATION.md): Audited PSO dynamics, proposed multi-objective fitness with capacity and coverage penalties, and ML error mitigation.
- [x] [`research/PHASE4_EXPERIMENTAL_DESIGN.md`](file:///p:/UROP_PROJECT_G01/research/PHASE4_EXPERIMENTAL_DESIGN.md): Detailed Track A and Track B definitions, 4 concrete experimental scenarios, 802.11a/p radio parameters, 6 genuine baseline methods, and statistical hypothesis testing protocol.
- [x] [`research/PHASE4_RISK_REGISTER.md`](file:///p:/UROP_PROJECT_G01/research/PHASE4_RISK_REGISTER.md): Quantified 12-item risk matrix with concrete mitigations for high-priority vulnerabilities.
- [x] [`research/PHASE4_RECOMMENDATION.md`](file:///p:/UROP_PROJECT_G01/research/PHASE4_RECOMMENDATION.md): Executive summary answering all 9 core strategic questions.

---

## 4. Strict Stop Condition Met

Phase 4 is strictly research and experimental design.
- **No NS-3 simulation code was implemented or executed.**
- **No ML models were retrained.**
- **No PSO or clustering logic was modified.**
- **No existing source code was altered.**
- **Test suite status:** 51/51 tests passing (`pytest tests/`).
- **Baseline pipeline status:** `main.py` executing cleanly with zero regressions.

**Execution is halted. Awaiting human review and explicit authorization before proceeding to Phase 5.**
