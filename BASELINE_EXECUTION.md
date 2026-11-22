# Baseline Execution Record: FANET Hybrid PSO–ML Framework

**Execution Date:** November 22, 2026  
**Environment Host:** Windows 10/11 Enterprise (Build 26100)  
**Execution Runtime:** Python 3.14.0 (x64) inside sandbox environment  
**Working Directory:** `P:\UROP_PROJECT_G01`

---

## 1. System Environment & Installed Dependencies

### 1.1 Python & Environment Info
- **Python Version:** 3.14.0
- **Shell:** Windows PowerShell

### 1.2 Key Package Versions Verified
```
Package                      Version
---------------------------- -----------
numpy                        2.3.4
scipy                        Installed in .venv site-packages
scikit-learn                 1.7.2
xgboost                      3.4.1
matplotlib                   3.11.1
pandas                       3.0.2
```

---

## 2. Test Execution Log & Results by Entry Point

### Entry Point 1: `main.py` (Master Orchestrator)
- **Command:** `python main.py`
- **Exit Code:** `0` (SUCCESS)
- **Execution Duration:** $17.17\text{ seconds}$
- **Recorded Standard Output Summary:**
  ```
  ==========================================================================================
    UROP PROJECT PRESENTATION: HYBRID PSO-ML FRAMEWORK FOR ADAPTIVE CH SELECTION IN FANETS
    Organized Architecture: [1] inputs/  -->  [2] implementations/  -->  [3] outputs/
  ==========================================================================================

  >>> STAGE 1: INPUT SYSTEM & 3D FANET MODELING (PRESENTER 1)
  [Domain] Area: 1000.0m x 1000.0m x 300.0m
  [Swarm] Total UAV Nodes: 50 | Target CHs: 5 (10%)
  [Mobility] Gauss-Markov 3D (alpha=0.75, mean_speed=25.0 m/s)
  [Radio] Carrier: 2.4 GHz | Bandwidth: 1.0 MHz | Base Tx: 21.0 dBm
  [Feature Matrix] Shape: (50, 10) (10 Features per UAV)

  >>> STAGE 2: ALGORITHMIC IMPLEMENTATIONS & RESOURCES (PRESENTER 2)
  [OK] Trained HYBRID XGBoost+SVR Models | QoS R^2: 0.9528 | LET R^2: 0.9942
  [Phase 2] Optimizing Cluster Heads via Adaptive PSO (Swarm=30, Iter=50)...
  [Phase 3] Associating Member Nodes via 3D Mobility Similarity (S_ij)...
  [Phase 3 Monitor] Running 5 dynamic mobility steps to monitor Re-Clustering events...
      - Step  1s: [RE-CLUSTER TRIGGERED] -> Link Break Predicted between CH #44 & CM #8 (LET=0.0s < 3.0s)
  [OK] Exported NS-3 Mobility Trace to outputs/traces/fanet_ns3_simulation.trace
  [Elected Cluster Heads] IDs: [44, 32, 45, 49, 10]
  [APSO Best Fitness] Score: 0.6389
  [Dynamic Weights] w_energy: 0.125, w_dist: 0.125, w_let: 0.375, w_mob: 0.375

  >>> STAGE 3: OUTPUT SYSTEM & BENCHMARK EVALUATIONS (PRESENTER 3)
  [Output System] Running Benchmark Simulations across [50, 100, 200, 400, 600, 800, 1000] UAV nodes...
  [OK] Publication benchmark figures generated in 'outputs/plots/'
  [Visual Output Artifacts Saved in 'outputs/plots/']:
      - [OK Exists] throughput_vs_nodes.png   : Network Throughput vs. Node Density (50-1000 UAVs)
      - [OK Exists] delay_vs_nodes.png        : End-to-End Transmission Delay vs. Node Density
      - [OK Exists] pdr_vs_nodes.png          : Packet Delivery Ratio (PDR) vs. Node Density
      - [OK Exists] energy_eff_vs_nodes.png   : Network Energy Efficiency vs. Node Density
      - [OK Exists] ch_lifetime_vs_nodes.png  : Cluster Head Average Lifetime vs. Node Density
  [COMPLETED] Entire 3-Stage Pipeline Executed Successfully in 17.17 seconds.
  ```
- **Recorded Warnings / Errors:**
  - Non-fatal warning: `C:\Users\Karthik\.matplotlib is not a writable directory; Matplotlib created a temporary cache directory`.

---

### Entry Point 2: `inputs/input_system.py`
- **Command:** `python inputs/input_system.py`
- **Exit Code:** `0` (SUCCESS)
- **Execution Duration:** $< 1.0\text{ second}$
- **Recorded Standard Output Summary:**
  ```
  ================================================================================
    STAGE 1: INPUT SYSTEM SUMMARY (PRESENTER 1)
  ================================================================================
    [Domain] Area: 1000.0m x 1000.0m x 300.0m
    [Swarm] Total UAV Nodes: 50 | Target CHs: 5 (10%)
    [Mobility] Gauss-Markov 3D (alpha=0.75, mean_speed=25.0 m/s)
    [Radio] Carrier: 2.4 GHz | Bandwidth: 1.0 MHz | Base Tx: 21.0 dBm
    [Feature Matrix] Shape: (50, 10) (10 Features per UAV)

    Sample Extracted Node Input (UAV Node #0):
      - Norm_X              : 0.176
      - Norm_Y              : 0.301
      - Norm_Z              : 0.690
      - Speed               : 28.297
      - Residual_Energy_Ratio: 1.000
      - Node_Degree         : 3.000
      - Avg_Neighbor_SNR    : 55.820
      - Relative_Speed      : 36.924
      - Historical_PDR      : 0.950
      - Avg_Neighbor_LET    : 1.393
  ================================================================================
  ```

---

### Entry Point 3: `implementations/implementation_system.py`
- **Command:** `python implementations/implementation_system.py`
- **Exit Code:** `0` (SUCCESS)
- **Execution Duration:** $\approx 4.5\text{ seconds}$
- **Recorded Standard Output Summary:**
  ```
  [Phase 1] Training & Executing Hybrid XGBoost + SVR Predictor...
  [OK] Trained HYBRID XGBoost+SVR Models | QoS R^2: 0.9528 | LET R^2: 0.9942
  [Phase 2] Optimizing Cluster Heads via Adaptive PSO (Swarm=30, Iter=50)...
  [Phase 3] Associating Member Nodes via 3D Mobility Similarity (S_ij)...
  [Phase 3 Monitor] Running 3 dynamic mobility steps to monitor Re-Clustering events...
      - Step  1s: [RE-CLUSTER TRIGGERED] -> Link Break Predicted between CH #46 & CM #9 (LET=0.0s < 3.0s)
  [Resource] Exporting NS-3 3D Mobility Trace (10s)...
  [OK] Exported NS-3 Mobility Trace to fanet_ns3_simulation.trace
  [Elected Cluster Heads] IDs: [46, 47, 19, 49, 48]
  [APSO Best Fitness] Score: 0.6307
  [Dynamic Weights] w_energy: 0.125, w_dist: 0.125, w_let: 0.375, w_mob: 0.375
  [NS-3 Integration Resource] Trace File: fanet_ns3_simulation.trace (Valid: True, Lines: 2003)
  ```

---

### Entry Point 4: `outputs/output_system.py`
- **Command:** `python outputs/output_system.py`
- **Exit Code:** `0` (SUCCESS)
- **Execution Duration:** $\approx 4.2\text{ seconds}$
- **Recorded Standard Output Summary:**
  ```
  [Output System] Running Benchmark Simulations across [50, 100, 200, 400, 600, 800, 1000] UAV nodes...
  [OK] Publication benchmark figures generated in 'outputs/plots/'
  STAGE 3: QUANTITATIVE BENCHMARK EVALUATION (PRESENTER 3)
  Scheme / Algorithm         | Throughput | Delay    | PDR (%)  | Energy Eff | CH Lifetime | Re-Clustering       
  ---------------------------------------------------------------------------------------------------------
  Proposed Hybrid PSO-ML     | 9.4 Kbps   | 0.21 s   | 95.2%    | 94.0%      | 28.0 s      | Event-Driven (Low)  
  Paper 1: Standard PSO      | 6.4 Kbps   | 0.44 s   | 82.5%    | 78.0%      | 15.5 s      | Fixed Schedule (High)
  Paper 2: Pure ML Routing   | 5.8 Kbps   | 0.62 s   | 78.0%    | 62.0%      | 12.0 s      | High (Battery Drain)
  Paper 3: Fixed Weights     | 5.2 Kbps   | 0.72 s   | 75.0%    | 70.0%      | 11.0 s      | Medium-High         
  Paper 4: MFO Algorithm     | 6.8 Kbps   | 0.50 s   | 84.0%    | 72.0%      | 16.0 s      | High (Heavy Compute)
  Paper 5: GWO-PSO Hybrid    | 7.5 Kbps   | 0.38 s   | 87.0%    | 74.0%      | 18.5 s      | Medium (Multi-Swarm)
  [Visual Output Artifacts Saved in 'outputs/plots/']:
      - [OK Exists] throughput_vs_nodes.png
      - [OK Exists] delay_vs_nodes.png
      - [OK Exists] pdr_vs_nodes.png
      - [OK Exists] energy_eff_vs_nodes.png
      - [OK Exists] ch_lifetime_vs_nodes.png
  ```

---

### Entry Point 5: `implementations/resources/ns3_helper.py`
- **Command:** `python implementations/resources/ns3_helper.py`
- **Exit Code:** `0` (SUCCESS)
- **Recorded Standard Output Summary:**
  ```
  ================================================================================
    NS-3 Helper Utility & Trace File Inspector
  ================================================================================
  [OK] Trace File 'fanet_ns3_simulation.trace' is VALID!
    - Total Lines          : 2003
    - Unique UAV Nodes     : 50
    - Simulation Duration  : 9.0 s
    - Node Waypoint Moves  : 500
  ```

---

### Entry Point 6: `cluster_formation.py` (Root Copy)
- **Command:** `python cluster_formation.py`
- **Exit Code:** `1` (**FAILED**)
- **Recorded Standard Error:**
  ```
  Traceback (most recent call last):
    File "P:\UROP_PROJECT_G01\cluster_formation.py", line 13, in <module>
      from uav_network import UAVNode, FANETEnvironment
  ModuleNotFoundError: No module named 'uav_network'
  ```
- **Failure Diagnosis:** This file is an orphaned duplicate sitting at the root directory left over from previous flat structuring. It assumes `uav_network.py` is in the same directory, whereas `uav_network.py` is inside `inputs/`. The working copy is located at `implementations/cluster_formation.py`.

---

## 3. Test Status

- **Automated Tests (Pytest / Unittest):** **None exist.**
- **Manual Verification Status:** All four modular pipeline entry points (`main.py`, `inputs/input_system.py`, `implementations/implementation_system.py`, `outputs/output_system.py`, and `ns3_helper.py`) execute and produce valid outputs.
