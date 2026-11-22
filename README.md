# An Efficient QoS-Aware Hybrid PSO-ML Framework for Adaptive Cluster Head Selection in FANETs

This repository implements a UROP research project developing an **Efficient QoS-Aware Hybrid Particle Swarm Optimization (PSO) and Machine Learning (ML) Framework for Adaptive Cluster Head (CH) Selection in Flying Ad-Hoc Networks (FANETs)**.

---

## 🗂️ Clean Modular Project Architecture

The codebase is organized into **3 distinct functional packages** designed for a **3-person presentation team**:

```
p:\UROP_PROJECT_G01\
│
├── inputs/                         <-- STAGE 1 (Presenter 1: Environment & Inputs)
│   ├── __init__.py
│   ├── input_system.py             <-- Master Input Orchestrator & Config
│   ├── uav_network.py              <-- 3D Gauss-Markov Mobility & Radio Channel Model
│   └── feature_extraction.py       <-- 10-Dimensional Spatio-Temporal Feature Vector
│
├── implementations/                <-- STAGE 2 (Presenter 2: Intelligence & Resources)
│   ├── __init__.py
│   ├── implementation_system.py    <-- Master Implementation Orchestrator
│   ├── ml_qos_predictor.py         <-- Phase 1: Hybrid XGBoost + SVR LET & QoS Predictor
│   ├── fitness_evaluator.py        <-- Phase 2: Dynamic Adaptive Weighting Evaluator
│   ├── pso_optimizer.py            <-- Phase 2: Adaptive Particle Swarm Optimizer (APSO)
│   ├── cluster_formation.py        <-- Phase 3: Group Mobility S_ij & Event Triggers
│   └── resources/                  <-- Simulation & Protocol Testing Resources
│       ├── __init__.py
│       ├── ns3_fanet_simulation.cc <-- C++ NS-3 802.11a/AODV Simulation Script
│       ├── ns3_helper.py           <-- NS-3 Trace Validator & FlowMonitor Parser
│       └── NS3_INTEGRATION_GUIDE.md<-- NS-3 Setup & Execution Guide
│
├── outputs/                        <-- STAGE 3 (Presenter 3: Benchmarks & Results)
│   ├── __init__.py
│   ├── output_system.py            <-- Master Output & Benchmark Orchestrator
│   ├── performance_evaluation.py   <-- Comparative Experiments vs. Papers 1-5 (50-1000 UAVs)
│   ├── plots/                      <-- High-Resolution Publication Visualizations
│   │   ├── throughput_vs_nodes.png
│   │   ├── delay_vs_nodes.png
│   │   ├── pdr_vs_nodes.png
│   │   ├── energy_eff_vs_nodes.png
│   │   └── ch_lifetime_vs_nodes.png
│   └── traces/                     <-- Generated NS-3 3D Mobility Trace Files
│       └── fanet_ns3_simulation.trace
│
├── docs/                           <-- Manuscripts & Presentation Guides
│   ├── conference_paper_draft.md   <-- IEEE Conference Paper Ready for Submission
│   └── team_presentation_guide.md  <-- 3-Speaker Script, Timing, and Q&A Preparation
│
├── main.py                         <-- Master Execution Pipeline (runs Stages 1 -> 2 -> 3)
├── requirements.txt                <-- Python Dependencies
└── README.md                       <-- Project Documentation
```

---

## 👥 3-Presenter Walkthrough

| Stage / Folder | Presenter | Key Focus & Responsibilities | Demo Command |
| :--- | :--- | :--- | :--- |
| **`inputs/`** | **Presenter 1** | 3D Gauss-Markov mobility, spatial domain boundaries, physical radio path loss (Friis), adaptive transmission power, and 10D feature vector extraction. | `python inputs/input_system.py` |
| **`implementations/`** | **Presenter 2** | Phase 1 Hybrid XGBoost+SVR Link Expiration Time (LET) prediction, Phase 2 Dynamic Adaptive Weighting & APSO search, Phase 3 Group Mobility clustering ($S_{ij}$), event-driven triggers, and NS-3 trace resources. | `python implementations/implementation_system.py` |
| **`outputs/`** | **Presenter 3** | Scalability benchmarks across 50 to 1000 UAVs, comparative analysis against 5 literature papers, 5 publication figures, and quantitative metric gains (Throughput, Delay, PDR, Lifetime). | `python outputs/output_system.py` |

---

## 🚀 Execution Instructions

### 1. Run the Entire End-to-End Pipeline
Executes all 3 stages sequentially with structured console banners:
```bash
python main.py
```

### 2. Run Individual Modules (For Individual Demos)
Each presenter can demonstrate their specific stage independently:
```bash
# Presenter 1: Input & Environment Demonstration
python inputs/input_system.py

# Presenter 2: Algorithmic Implementation & Clustering Demonstration
python implementations/implementation_system.py

# Presenter 3: Performance Evaluation & Publication Plots Demonstration
python outputs/output_system.py
```

---

## 📊 Quantitative Benchmarks (Proposed vs. Papers 1–5)

| Scheme / Algorithm | Throughput (Kbps) | Delay (seconds) | PDR (%) | Energy Efficiency (%) | CH Lifetime (s) | Re-Clustering Overhead |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| **Proposed Hybrid PSO-ML** | **9.4** | **0.21 s** | **95.2%** | **94.0%** | **28.0 s** | **Very Low (Event-Driven)** |
| Paper 1: Standard PSO | 6.4 | 0.44 s | 82.5% | 78.0% | 15.5 s | High (Periodic Schedule) |
| Paper 2: Pure ML Routing | 5.8 | 0.62 s | 78.0% | 62.0% | 12.0 s | High (Continuous Drain) |
| Paper 3: Fixed Weighting | 5.2 | 0.72 s | 75.0% | 70.0% | 11.0 s | Medium-High |
| Paper 4: Moth-Flame (MFO) | 6.8 | 0.50 s | 84.0% | 72.0% | 16.0 s | High (Heavy Computation) |
| Paper 5: GWO-PSO Hybrid | 7.5 | 0.38 s | 87.0% | 74.0% | 18.5 s | Medium (Multi-Swarm) |

---

## 📄 Documentation & Presentation Guide
- **IEEE Conference Paper Manuscript:** [`docs/conference_paper_draft.md`](docs/conference_paper_draft.md)
- **Team Presentation Script & Q&A Prep:** [`docs/team_presentation_guide.md`](docs/team_presentation_guide.md)
- **NS-3 Simulation Setup Guide:** [`implementations/resources/NS3_INTEGRATION_GUIDE.md`](implementations/resources/NS3_INTEGRATION_GUIDE.md)
