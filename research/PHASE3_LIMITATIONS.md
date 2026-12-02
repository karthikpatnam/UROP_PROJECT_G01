# PHASE 3 — Scientific Limitations and Boundary Conditions

## 1. Overview

In adherence to rigorous scientific integrity, this document explicitly details the experimental boundaries, empirical constraints, and methodological limitations of incorporating the real-world **AMOVFLY UAV Dataset** into the FANET clustering research project:

> *"An Efficient QoS-Aware Hybrid PSO–ML Framework for Adaptive Cluster Head Selection in Flying Ad-Hoc Networks (FANETs)"*

---

## 2. Nine Foundational Experimental Limitations

### 1. Two-UAV Concurrency Constraint
- **Observation:** Each verified flight in the AMOVFLY dataset records at most two simultaneously operating drones (`UavR` and `UavY`). The third UAV slot (`Uav3`) in `Multi-Uav_infosheet.csv` is unpopulated across all trials.
- **Scientific Impact:** The real dataset provides dual-node interaction trajectories (pairwise distance, relative velocity, pairwise geometric LET). It does **not** represent a physical 50-node or 100-node drone swarm.
- **Prohibited Claim:** We strictly avoid claiming physical swarm-scale validation based on two aircraft.

### 2. Scalability Validation Boundary for Cluster Head Selection
- **Observation:** In a 2-node ad-hoc topology, Cluster Head (CH) election is trivial (either Node 0 or Node 1 acts as CH, or both form a peer-to-peer link).
- **Scientific Impact:** While AMOVFLY delivers empirical 3D flight physics and LiPo battery discharge rates for individual aircraft and links, large-scale multi-cluster formation and multi-hop routing benchmarks must be evaluated using validated network simulation or synthetic swarm superposition models.

### 3. Geometric Distance vs True Wireless RF Connectivity
- **Observation:** In Phase 3 geometric analysis, a link is defined as $d_{ij} \le R$, tested across experimental radii ($10\text{m}, 25\text{m}, 50\text{m}, 75\text{m}, 100\text{m}$).
- **Scientific Impact:** Real-world wireless propagation in low-altitude FANETs is subject to multipath fading, ground bounce reflection, antenna pattern orientation (polarization mismatch during banking maneuvers), airframe shadowing, Doppler shift, and co-channel interference.
- **Labeling Standard:** All distance-based connectivity graphs are strictly labeled:
  $$\textbf{GEOMETRIC CONNECTIVITY ESTIMATE}$$
  They must not be misconstrued as empirical physical-layer radio measurements.

### 4. Geometric LET vs Physical Link Expiration
- **Observation:** Geometric Link Expiration Time (LET) is an analytical extrapolation solving $\|\mathbf{r} + \mathbf{v} t\|^2 = R^2$ under the assumption of instantaneous linear motion:
  $$\mathbf{v}(t + \tau) \approx \mathbf{v}(t)$$
- **Scientific Impact:** Real multirotor drones continuously maneuver with non-zero angular rates and accelerations ($\|\mathbf{a}\| \le 32.4\text{ m/s}^2$ observed in AMOVFLY). Consequently, geometric LET represents an instantaneous kinematic horizon, not a guaranteed hardware connection lifetime.

### 5. Absence of Measured Network QoS Metrics
- **Observation:** The AMOVFLY telemetry logs autopilot states (IMU, GPS, barometer, power), but does **not** include IEEE 802.11p/802.11a/Zigbee MAC packet traces, end-to-end packet delivery ratio (PDR), latency, jitter, or Received Signal Strength Indicator (RSSI).
- **Scientific Impact:** No packet-level QoS metrics can be reported as "real measurements" from AMOVFLY. Downstream QoS prediction models must obtain ground-truth communication metrics via network simulators (e.g., NS-3) driven by real mobility traces.

### 6. Aircraft Propulsion Energy vs Transceiver Communication Energy
- **Observation:** The battery telemetry in AMOVFLY records motor propulsion power (average $228\text{ W}$, peak $461\text{ W}$ for lift and forward flight).
- **Scientific Impact:** Wireless transceiver energy (typically $100\text{ mW}$ to $2\text{ W}$ for Wi-Fi / 802.11p radio cards) is orders of magnitude smaller than motor propulsion energy.
- **Methodological Rule:** The aircraft's residual battery ratio dictates node mission lifetime and flight capability, whereas transceiver radio consumption models (e.g., first-order radio model $E_{\text{elec}} + \epsilon_{\text{amp}} d^2$) govern packet-forwarding overhead. These two energy domains must remain distinct.

### 7. Trajectory Resampling and Interpolation Uncertainty
- **Observation:** In Phase 2 synchronization, simultaneous flights were aligned to a uniform $0.200\text{ s}$ temporal grid. While the native sampling rate is $5.0\text{ Hz}$ ($\Delta t \approx 0.2\text{ s}$), occasional autopilot logging jitter introduces timing variations ($0.13\text{ s} - 0.40\text{ s}$).
- **Scientific Impact:** Resampled points between discrete GPS fixes are linear or spline interpolations. They are marked with `data_source_flag = INTERPOLATED` to preserve scientific transparency.

### 8. Environmental and Operational Flight Envelope Boundaries
- **Observation:** AMOVFLY flights were conducted under specific meteorological conditions (clear or cloudy, ambient temperatures $9^\circ\text{C} - 12^\circ\text{C}$, wind speeds $0 - 6\text{ m/s}$, maximum speed $\approx 8.6\text{ m/s}$, altitude $\le 41\text{ m}$).
- **Scientific Impact:** The observed kinematic and discharge profiles reflect quadrotor/hexacopter flight dynamics in a suburban field arena and should not be extrapolated to fixed-wing UAVs, high-altitude operations ($> 300\text{ m}$), or extreme gale-force wind environments without recalibration.

### 9. Separation of Real Trajectory Playback and Synthetic Swarm Evaluation
- **Methodological Standard:** In all publications and presentations arising from this project:
  - Real 2-UAV trajectory analysis must be reported as **Real-World Empirical Telemetry**.
  - Large-scale ($N \ge 10$) clustering and routing evaluations must be explicitly designated as **Simulation / Superposition Modeling**.
  - Under no circumstances will synthetic nodes be passed off as physical UAV observations.
