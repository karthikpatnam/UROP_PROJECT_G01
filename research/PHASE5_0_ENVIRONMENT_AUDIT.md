# PHASE 5.0 — Execution Environment & Reproducibility Audit Report

**Project Title:** *"An Efficient QoS-Aware Hybrid PSO–ML Framework for Adaptive Cluster Head Selection in Flying Ad-Hoc Networks (FANETs)"*  
**Document ID:** `PHASE5_0_ENVIRONMENT_AUDIT.md`  
**Phase:** 5 — Implementation & Experimental Execution  
**Gate:** Gate 0 — Environment & Reproducibility Audit  
**Audit Status:** **AUDIT COMPLETED — BLOCKED ON NS-3 INSTALLATION**

---

## 1. Executive Summary & Objective

The objective of Gate 0 is to eliminate environmental uncertainty prior to attempting any simulation execution. In accordance with the strict scientific rules:
- **No simulation results will be fabricated.**
- **No fake simulation surrogate will replace NS-3.**
- **No packages or system configurations will be altered without explicit assessment and authorization.**

This audit inspected the operating system, virtualization/containerization layers, C++ compilers, Python dependencies, dataset integrity, and NS-3 availability on the host machine.

---

## 2. Complete Environment Inventory

### 2.1 Host Operating System & Hardware Architecture
- **OS Name:** Microsoft Windows 11 Enterprise / Pro (64-bit)
- **OS Version:** Microsoft Windows NT `10.0.26300.0` (Build 26300)
- **Architecture:** AMD64 (x86_64)
- **Working Repository:** `p:\UROP_PROJECT_G01`

### 2.2 Linux & Virtualization Subsystems
- **WSL (Windows Subsystem for Linux):** **INSTALLED & FUNCTIONAL** (Version 2).
  - *Distribution:* `Ubuntu` (Default, Version 2, currently Stopped when idle).
  - *Linux Kernel:* Linux version `6.6.87.2-microsoft-standard-WSL2 #1 SMP PREEMPT_DYNAMIC` (x86_64).
  - *Linux OS Release:* **Ubuntu 24.04.1 LTS ("Noble Numbat")**.
  - *WSL Invocation Characteristics:*
    - Inside standard sandboxed command execution: returns `Wsl/E_ACCESSDENIED` (sandbox container isolation prevents cross-VM invocation).
    - Outside sandbox (`BypassSandbox: true`): `wsl.exe -d Ubuntu` executes smoothly.
- **Docker:** **NOT INSTALLED.** (`docker` command not recognized on host).

### 2.3 Compiler & Build-Tool Availability
- **Host Windows Environment:**
  - `g++`, `gcc`, `clang`, `cmake`, `ninja`, `make`, `cl.exe`: **NONE INSTALLED IN PATH**.
  - No native Windows C++ POSIX build toolchain is present.
- **Ubuntu WSL2 Environment:**
  - `gcc-14-base` and `libgcc-s1` installed.
  - `g++`, `gcc`, `cmake`, `ninja-build`, `make`: **NOT YET INSTALLED** in the Ubuntu user space.

### 2.4 Python Environment & Scientific Dependencies
- **Interpreter Path:** `C:\Python314\python.exe` (Python 3.14.0, 64-bit AMD64).
- **Virtual Environment:** `p:\UROP_PROJECT_G01\venv` exists.
- **Scientific Libraries Audit:**
  - `numpy`: **2.3.4** (Installed & verified)
  - `scipy`: **1.16.2** (Installed & verified)
  - `pandas`: **3.0.2** (Installed & verified)
  - `scikit-learn`: **1.7.2** (Installed & verified)
  - `xgboost`: **3.4.1** (Installed & verified)
  - `matplotlib`: **3.11.1** (Installed & verified)
  - `pytest`: **9.2.0** (Installed & verified)
- **Codebase Tests Status:** **51 / 51 tests passing** (`python -m pytest tests/ -v`).

### 2.5 NS-3 Installation Status
- **Host Windows:** **NOT INSTALLED.**
- **Ubuntu WSL2:** **NOT INSTALLED.** (A full search `find / -name ns3` found zero NS-3 executables; an empty directory `/mnt/p/UROP/simulation/ns3` with `.gitkeep` was located, but no NS-3 source or binary exists).
- **Existing C++ Template:** The draft simulation script [`implementations/resources/ns3_fanet_simulation.cc`](file:///p:/UROP_PROJECT_G01/implementations/resources/ns3_fanet_simulation.cc) exists in the repository, but has never been compiled into an executable binary.

---

## 3. Dataset Integrity & Trajectory Verification

The AMOVFLY real flight dataset was inspected across all files in `data/`:

### 3.1 Raw Data Ingestion Audit (`data/raw/amovfly/`)
- `Flight_info.csv` (31,795 bytes) — SHA-256: `7dc3015e6482fe11...` (**VERIFIED**)
- `Multi-Uav_infosheet.csv` (1,934 bytes) — SHA-256: `ea11423aed2956f4...` (**VERIFIED**)
- `UavR_P200VarAS4_5.csv` (1,002,614 bytes) — SHA-256: `c5c9c6f1472c2bbe...` (**VERIFIED**)
- `UavR_P400VarAS4_5.csv` (1,022,089 bytes) — SHA-256: `49979a35d57c2a35...` (**VERIFIED**)
- `UavY_P0Random_3.csv` (919,787 bytes) — SHA-256: `51791cc09ccc30ac...` (**VERIFIED**)
- `UavY_P200Random_1.csv` (870,977 bytes) — SHA-256: `92c8d920d9e31532...` (**VERIFIED**)

### 3.2 Processed Trajectory Audit (`data/processed/amovfly/`)
- `pair_01_synchronized_trajectory.csv` (605,863 bytes, exactly 2,800 timesteps, $559.8\text{ s}$ duration, $\Delta t = 0.200\text{ s}$) — **PRISTINE**
- `pair_01_mobility_features_r50m.csv` (1,106,459 bytes) — **PRISTINE**
- `pair_02_synchronized_trajectory.csv` (575,622 bytes, exactly 2,638 timesteps, $527.4\text{ s}$ duration, $\Delta t = 0.200\text{ s}$) — **PRISTINE**
- `pair_02_mobility_features_r50m.csv` (1,042,240 bytes) — **PRISTINE**

**Result:** Trajectory data required for Track A Minimum Viable Experiment (MVE) is completely available, verified, and uncorrupted.

---

## 4. Experiment Output Isolation & Protection

- Existing output directories:
  - `outputs/plots/`: Contains baseline presentation figures (`throughput_vs_nodes.png`, etc.).
  - `outputs/traces/`: Contains synthetic trace `fanet_ns3_simulation.trace`.
- **Isolation Policy:** All Phase 5 experimental outputs will be written to dedicated, isolated subdirectories:
  - `outputs/mve/`: Raw MVE traces, FlowMonitor XMLs, and CSV logs.
  - `outputs/simulation_results/`: Synthetic Track B batch runs.
  - `outputs/trained_models/`: Saved XGBoost / SVR model files.
- This ensures **zero risk of overwriting or corrupting existing historical outputs**.

---

## 5. Execution Blockers & Identified Risks

### Blocker 1: NS-3 is Not Installed (Hard Blocker)
- **Description:** NS-3 does not exist on either Windows or the WSL2 Ubuntu subsystem.
- **Impact:** Simulation execution cannot take place until NS-3 (version 3.40 or 3.38) is downloaded, configured, and compiled.

### Blocker 2: Sandboxed Terminal Permission Boundary on WSL2 (Engineering Blocker)
- **Description:** When commands run in standard sandbox mode, invoking `wsl.exe` fails with `Wsl/E_ACCESSDENIED`. Running commands in Ubuntu WSL2 requires executing with `BypassSandbox: true`.

---

## 6. Recommended Execution Strategy & Installation Plan

To establish a reproducible, robust execution environment without modifying host Windows files:

### The Recommended Path: Ubuntu WSL2 Decoupled CLI Pipeline
Since Ubuntu 24.04 LTS is already installed as a functional WSL2 container on this machine, it is the optimal host for NS-3.

```
+----------------------------------------------------------------------------------------------------+
|                                    PROPOSED EXECUTION ARCHITECTURE                                 |
+----------------------------------------------------------------------------------------------------+

  Host Windows 11 (Python 3.14 Orchestrator)
  - Ingests AMOVFLY trajectories from `data/processed/amovfly/`
  - Generates NS-2 formatted `.trace` files into `outputs/mve/`
  - Prepares experiment configuration JSON (`config.json`)
                                |
                                v
  WSL2 Ubuntu 24.04 LTS (Compiled NS-3.40 Engine)
  - Build location: `~/ns-allinone-3.40/ns-3.40`
  - Headless command: `wsl.exe -d Ubuntu -- bash -c "cd ~/ns-allinone-3.40/ns-3.40 && ./ns3 run ..."`
  - Reads trace directly from `/mnt/p/UROP_PROJECT_G01/outputs/mve/pair_01.trace`
  - Outputs `flowmon-results.xml` and `ns3_results.csv` into `/mnt/p/UROP_PROJECT_G01/outputs/mve/`
                                |
                                v
  Host Windows 11 (Validation & Analysis)
  - `ns3_helper.py` parses XML/CSV
  - Computes PDR, Latency, and Throughput
  - Runs Gate 1 MVE acceptance verification
+----------------------------------------------------------------------------------------------------+
```

### Installation Steps Required in Ubuntu WSL2:
1. Update package lists and install C++ build tools:
   ```bash
   sudo apt update && sudo apt install -y g++ cmake ninja-build git ccache libxml2-dev python3
   ```
2. Download and build NS-3.40:
   ```bash
   cd ~
   wget https://www.nsnam.org/release/ns-allinone-3.40.tar.bz2
   tar -xjf ns-allinone-3.40.tar.bz2
   cd ns-allinone-3.40/ns-3.40
   ./ns3 configure --enable-examples --build-profile=optimized
   ./ns3 build
   ```
3. Test execution using a standard example (`./ns3 run hello-simulator`).

---

## 7. Gate 0 Decision & Next Step Recommendation

### Gate Decision: **BLOCKED — AWAITING USER APPROVAL FOR NS-3 INSTALLATION**

- **Why Blocked:** NS-3 is not installed on the system, and installing it inside Ubuntu WSL2 involves downloading packages (`~500 MB`) and running compilation.
- **Scientific Integrity Compliance:** We report this factual blocker transparently. We will **not** fabricate simulation data or proceed to Gate 1 until a real, verified NS-3 executable is built and tested.

### Action Requested from User:
Please authorize proceeding with the installation of C++ build tools and NS-3.40 inside the Ubuntu 24.04 WSL2 environment to unblock Gate 1 (Track A Minimum Viable Experiment).
