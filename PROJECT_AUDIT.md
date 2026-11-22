# Project Audit Report: FANET Hybrid PSO–ML Clustering Framework

**Date of Audit:** November 22, 2026  
**Auditor:** DeepMind Agentic AI Assistant (Antigravity)  
**Project Path:** `P:\UROP_PROJECT_G01`  
**Audit Scope:** Complete structural, functional, algorithmic, and execution audit of the existing codebase.  
**Audit Phase:** Phase 0 — Strict Audit Only (Zero Code Modifications).

---

## 1. Project Overview & Structure

### 1.1 Purpose
The project implements an **Efficient QoS-Aware Hybrid Particle Swarm Optimization (PSO) and Machine Learning (ML) Framework for Adaptive Cluster Head (CH) Selection in Flying Ad-Hoc Networks (FANETs)**. It aims to solve premature convergence, high control overhead, and dynamic topology instability in 3D airborne networks.

### 1.2 Directory Layout
```
P:\UROP_PROJECT_G01\
├── main.py                               # Master 3-stage execution pipeline orchestrator
├── requirements.txt                      # Project dependencies specification
├── README.md                             # Project overview and instructions
├── cluster_formation.py                  # [ORPHANED] Root copy of cluster formation script
├── fanet_ns3_simulation.trace            # Generated NS-3/NS-2 3D mobility trace file
│
├── inputs/                               # STAGE 1: Environment & Physical Modeling
│   ├── __init__.py                       # Package exports
│   ├── input_system.py                   # Master input orchestrator & FANETInputConfig
│   ├── uav_network.py                    # UAVNode, 3D Gauss-Markov mobility, Friis path loss, SNR
│   └── feature_extraction.py             # 10-dimensional spatio-temporal feature extraction
│
├── implementations/                      # STAGE 2: Algorithmic Intelligence & Resources
│   ├── __init__.py                       # Package exports
│   ├── implementation_system.py          # Master implementation orchestrator
│   ├── ml_qos_predictor.py               # Phase 1: Hybrid XGBoost + SVR Link Expiration Time predictor
│   ├── fitness_evaluator.py              # Phase 2: Dynamic Adaptive Weighting fitness engine
│   ├── pso_optimizer.py                  # Phase 2: Adaptive Particle Swarm Optimization (APSO)
│   ├── cluster_formation.py              # Phase 3: Group Mobility S_ij & Event-Driven Re-Clustering
│   └── resources/                        # External Network Simulation Resources
│       ├── __init__.py                   # Package exports
│       ├── ns3_fanet_simulation.cc       # C++ NS-3 802.11a/AODV simulation script
│       ├── ns3_helper.py                 # NS-3 trace validator and FlowMonitor parser
│       └── NS3_INTEGRATION_GUIDE.md      # Manual deployment instructions for Ubuntu/WSL2
│
├── outputs/                              # STAGE 3: Performance Evaluation & Publication Plots
│   ├── __init__.py                       # Package exports
│   ├── output_system.py                  # Master output orchestrator
│   ├── performance_evaluation.py         # Comparative benchmarking module across 50-1000 nodes
│   ├── plots/                            # High-resolution benchmark figures (PNG)
│   │   ├── throughput_vs_nodes.png
│   │   ├── delay_vs_nodes.png
│   │   ├── pdr_vs_nodes.png
│   │   ├── energy_eff_vs_nodes.png
│   │   └── ch_lifetime_vs_nodes.png
│   └── traces/                           # Destination for exported NS-3 trace files
│       └── fanet_ns3_simulation.trace
│
├── docs/                                 # Documentation & Research Manuscripts
│   ├── conference_paper_draft.md         # IEEE Transactions/Journal draft manuscript
│   ├── team_presentation_guide.md        # 3-Presenter script, timing, and Q&A defense
│   └── technical_description.md          # Comprehensive technical report and formulations
│
└── output_plots/                         # Root mirror of generated publication plots
    ├── throughput_vs_nodes.png
    ├── delay_vs_nodes.png
    ├── pdr_vs_nodes.png
    ├── energy_eff_vs_nodes.png
    └── ch_lifetime_vs_nodes.png
```

---

## 2. Technical Stack & Dependencies

- **Programming Languages:**
  - **Python 3.14.0** (Host environment runtime)
  - **C++ (C++17 / C++20 standard)** for `implementations/resources/ns3_fanet_simulation.cc`
- **Core Python Libraries Identified (`requirements.txt` vs Live Environment):**
  - `numpy` (v2.3.4 installed, spec: `>=1.24.0`)
  - `scipy` (Installed in site-packages, spec: `>=1.10.0`)
  - `scikit-learn` (v1.7.2 installed, spec: `>=1.2.0`)
  - `matplotlib` (v3.11.1 installed, spec: `>=3.7.0`)
  - `pandas` (v3.0.2 installed, spec: `>=2.0.0`)
  - `xgboost` (v3.4.1 installed, spec: `>=1.7.0`)
- **Underlying Network Simulation Engine:**
  - **NS-3 (v3.38 / dev)**: Referenced in C++ scripts and documentation, but **not compiled or executed within the Python pipeline**.

---

## 3. Feature Verification Matrix

Each claimed feature is classified strictly according to the five audit criteria:
1. **IMPLEMENTED AND VERIFIED**
2. **IMPLEMENTED BUT UNVERIFIED**
3. **PARTIALLY IMPLEMENTED**
4. **NOT IMPLEMENTED**
5. **DOCUMENTATION ONLY**

| Feature / Capability | Classification | Verification Details & Evidence |
| :--- | :--- | :--- |
| **3D Gauss-Markov Mobility Model** | **IMPLEMENTED AND VERIFIED** | Implemented in `inputs/uav_network.py` (`GaussMarkov3DMobility`). Uses $\alpha = 0.75$, smooth velocity updates, and boundary margin reflections. Verified via `inputs/input_system.py` and `main.py`. |
| **Physical Channel & Radio Modeling** | **IMPLEMENTED AND VERIFIED** | Friis Free-Space Path Loss ($FSPL$), Signal-to-Noise Ratio ($SNR$), and First-Order Radio Energy Model ($50\text{ nJ/bit}$) implemented in `inputs/uav_network.py`. Local density-based transmission power adaptation ($10-24\text{ dBm}$) verified. |
| **10D Spatio-Temporal Feature Extractor** | **IMPLEMENTED AND VERIFIED** | Implemented in `inputs/feature_extraction.py` (`FeatureExtractor`). Extracts normalized coordinates, speed, energy ratio, node degree, SNR, relative speed, PDR, and LET. Verified shape: `(50, 10)`. |
| **3D Kinematic Link Expiration Time (LET)** | **IMPLEMENTED AND VERIFIED** | Quadratic equation $a \cdot LET^2 + b \cdot LET + c = 0$ based on relative 3D displacement and velocity vectors implemented in `inputs/uav_network.py` (`compute_3d_kinematic_let`). Solves positive real root. |
| **XGBoost + SVR Machine Learning Models** | **IMPLEMENTED AND VERIFIED** | Implemented in `implementations/ml_qos_predictor.py` (`MLQoSPredictor`). Fits `XGBRegressor` and `SVR(kernel='rbf')`, predicts QoS score and LET. Verified cross-validation scores: $R^2 = 0.9528$ (QoS) and $R^2 = 0.9942$ (LET). *(Caveat: Data is synthetically generated).* |
| **Dynamic Adaptive Weighting Mechanism** | **IMPLEMENTED AND VERIFIED** | Implemented in `implementations/fitness_evaluator.py` (`compute_adaptive_weights`). Dynamically adjusts $w_{energy}, w_{dist}, w_{let}, w_{mob}$ using velocity variance $\sigma_v^2$ and residual battery $\bar{E}$. Verified in stage 2 console outputs. |
| **Adaptive PSO Swarm Optimization (APSO)** | **IMPLEMENTED AND VERIFIED** | Implemented in `implementations/pso_optimizer.py` (`PSOClusterHeadOptimizer`). Dynamic inertia decay ($w: 0.9 \to 0.4$), dynamic acceleration ($c_1: 2.0 \to 0.5$, $c_2: 0.5 \to 2.0$), and swarm diversity clamping ($I_{div} < 0.05$) verified across 50 iterations. |
| **3D Group Mobility Clustering ($S_{ij}$)** | **IMPLEMENTED AND VERIFIED** | Implemented in `implementations/cluster_formation.py` (`ClusterFormationEngine`). Combines spatial proximity, speed magnitude similarity, and 3D directional velocity cosine alignment. Verified member assignment to elected CHs. |
| **Event-Driven Dynamic Re-Clustering Triggers** | **IMPLEMENTED AND VERIFIED** | Implemented in `implementations/cluster_formation.py` (`check_reclustering_triggers`). Monitors: battery $<20\%$, LET $<3.0\text{s}$, relative speed $>25\text{m/s}$, member coverage loss $>30\%$. Verified firing link break event in `main.py`. |
| **NS-3 Trace Generation & Export** | **IMPLEMENTED AND VERIFIED** | Implemented in `inputs/uav_network.py` (`export_ns3_trace`). Generates standard TCL/NS-3 setdest format. Validated via `implementations/resources/ns3_helper.py` (`NS3TraceValidator` confirms 3003 lines, 50 nodes). |
| **NS-3 Discrete-Event Protocol Execution** | **PARTIALLY IMPLEMENTED** | C++ simulation file `implementations/resources/ns3_fanet_simulation.cc` and parser `ns3_helper.py` exist. However, the simulation is **not invoked or built** by Python; it requires manual compilation on an external Linux/WSL2 system. |
| **Literature Benchmarking Module** | **PARTIALLY IMPLEMENTED** | `outputs/performance_evaluation.py` generates 5 publication-ready plots. **Critical Audit Finding:** The benchmark comparisons against Papers 1-5 (50-1000 nodes) are generated via **closed-form synthetic functions with Gaussian noise**, not by running simulated discrete-event protocol instances of the 5 baseline algorithms. |
| **Real Empirical FANET Dataset** | **NOT IMPLEMENTED** | No real-world UAV flight logs or empirical RF telemetry datasets exist in the project. Training and evaluation rely entirely on synthetic generation. |
| **Unit & Integration Test Suite** | **NOT IMPLEMENTED** | Zero test files exist (no `pytest`, `unittest`, or CI test scripts). |
| **Interactive Dashboard / GUI** | **NOT IMPLEMENTED** | No web interface, Streamlit, or GUI exists; output is static PNG plots and terminal text. |
| **Root File Consistency (`cluster_formation.py`)** | **DOCUMENTATION ONLY / DEFECT** | An orphaned `cluster_formation.py` resides at root. Running it directly fails with `ModuleNotFoundError: No module named 'uav_network'`. |

---

## 4. Execution & Runtime Audit Findings

### 4.1 Master Pipeline Execution (`main.py`)
- **Command:** `python main.py`
- **Result:** **SUCCESS (Exit Code 0)**
- **Runtime:** $17.17\text{ seconds}$
- **Stages Executed:**
  1. Stage 1: 50 UAV nodes initialized, 5 mobility warm-up steps, 10D feature matrix extracted.
  2. Stage 2: Hybrid XGBoost+SVR trained ($R^2 > 0.95$), APSO converged (fitness $= 0.6389$), 5 clusters formed, event triggers fired link break alert, NS-3 trace exported.
  3. Stage 3: Scalability benchmark curves evaluated (50 to 1000 nodes), 5 publication PNG plots generated in `outputs/plots/` and synced to `output_plots/`.

### 4.2 Modular Component Execution
- `python inputs/input_system.py`: **SUCCESS (Exit Code 0)**. Correctly prints 3D spatial properties and sample feature vector.
- `python implementations/implementation_system.py`: **SUCCESS (Exit Code 0)**. Correctly runs ML training, APSO, cluster association, and trace export.
- `python outputs/output_system.py`: **SUCCESS (Exit Code 0)**. Correctly generates all 5 publication PNG figures and outputs comparison table.
- `python implementations/resources/ns3_helper.py`: **SUCCESS (Exit Code 0)**. Correctly parses and validates `fanet_ns3_simulation.trace`.
- `python cluster_formation.py` (root copy): **FAILED (Exit Code 1)**.
  - Error: `ModuleNotFoundError: No module named 'uav_network'`
  - Root Cause: Relies on `from uav_network import ...` from when files were flat at root. The actual implementation in `implementations/cluster_formation.py` functions correctly.

---

## 5. Critical Audit Summary & Gap Analysis

1. **Synthetic vs Empirical Data Reality:**
   The ML models are genuinely trained and achieve high $R^2$ scores, but they are trained on synthetic samples produced by `generate_synthetic_training_data()`. While mathematically sound for kinematic simulations, there is no real-world empirical UAV dataset.
2. **Benchmark Generation Reality:**
   The comparative graphs comparing the proposed framework to Papers 1 to 5 (Standard PSO, Pure ML, Fixed Weights, MFO, GWO-PSO) across 50 to 1000 nodes are mathematical approximations using exponential density decay and Gaussian noise in `performance_evaluation.py`. They are not produced by running discrete-event simulations of the competitor protocols.
3. **NS-3 Simulation Boundary:**
   The project produces a syntactically valid NS-3 mobility trace and provides a complete C++ script for NS-3, but NS-3 is not installed or executed automatically.
4. **Missing Test Infrastructure:**
   No automated testing harness (`pytest`, `unittest`, coverage) exists.
