# Team Presentation Guide: QoS-Aware Hybrid PSO–ML Framework for FANETs

> **Project Title:** An Efficient QoS-Aware Hybrid PSO–ML Framework for Adaptive Cluster Head Selection in Flying Ad-Hoc Networks (FANETs)  
> **Team Structure:** 3 Presenters (Speaker 1: Input System, Speaker 2: Implementations & Resources, Speaker 3: Output System & Benchmarks)

---

## 🏗️ 3-Tier Architecture Overview

```mermaid
graph LR
    subgraph S1["1. INPUT SYSTEM (Speaker 1)"]
        direction TB
        A1["3D Gauss-Markov Mobility (10-50 m/s)"]
        A2["Physical Channel & Radio Models"]
        A3["10D Spatio-Temporal Feature Vectors"]
    end

    subgraph S2["2. IMPLEMENTATIONS & RESOURCES (Speaker 2)"]
        direction TB
        B1["Phase 1: Hybrid XGBoost + SVR (LET Prediction)"]
        B2["Phase 2: Dynamic Adaptive Weighting + APSO"]
        B3["Phase 3: Group Mobility S_ij + Event Triggers"]
        B4["Resources: NS-3 Trace Generator & Validator"]
    end

    subgraph S3["3. OUTPUT SYSTEM (Speaker 3)"]
        direction TB
        C1["Comparative Benchmarks (50-1000 UAVs)"]
        C2["Literature Comparison (Papers 1 to 5)"]
        C3["5 Publication Figures & Quantitative Tables"]
    end

    S1 --> S2 --> S3
```

---

## 🎤 Speaker 1: Input System & 3D FANET Modeling
**File:** [`input_system.py`](file:///p:/UROP_PROJECT_G01/input_system.py)  
**Time Allocation:** ~3 to 4 minutes  
**Core Goal:** Establish the problem in Flying Ad-Hoc Networks, explain why standard 2D ad-hoc assumptions fail, and explain how the input environment is modeled and extracted.

### Key Talking Points & Script:
1. **Introduction & Motivation:**
   - *"Good morning/afternoon everyone. Today our team presents our research on an Efficient QoS-Aware Hybrid PSO–ML Framework for Adaptive Cluster Head Selection in FANETs."*
   - *"Unlike terrestrial vehicular networks (VANETs), UAVs in a FANET operate in a unconstrained 3D space at velocities between 10 to 50 m/s. This results in rapid topology changes, continuous channel fading, and frequent link disruptions."*
2. **The 3D Gauss-Markov Mobility Input:**
   - *"To replicate realistic UAV swarm kinematics, our input module implements a 3D Gauss-Markov Mobility Model rather than simplistic random-walk models. With a memory parameter $\alpha = 0.75$, each UAV smoothly updates its velocity, eliminating erratic, non-physical turns."*
3. **Physical Channel & Energy Inputs:**
   - *"We simulate a 1000m × 1000m × 300m spatial operational envelope at a 2.4 GHz carrier frequency."*
   - *"Nodes dynamically adapt their transmission power between 10 to 24 dBm based on local neighbor density to prevent packet collisions and save battery."*
   - *"The radio energy dissipation uses the first-order radio model accounting for free-space path loss and multipath fading."*
4. **10-Dimensional Feature Extraction Vector:**
   - *"From each UAV, we extract a 10-dimensional input vector: Normalized 3D position $(x, y, z)$, speed, residual battery ratio, node degree, average neighbor SNR, relative speed wrt neighbors, historical PDR, and average Link Expiration Time (LET). These 10 features serve as the input feed for our Machine Learning and Swarm Optimization pipeline."*

---

## 🎤 Speaker 2: Algorithmic Implementations & Resources
**File:** [`implementation_system.py`](file:///p:/UROP_PROJECT_G01/implementation_system.py)  
**Time Allocation:** ~4 to 5 minutes  
**Core Goal:** Explain the algorithmic intelligence — the 3-Phase pipeline, how ML and PSO are married together, and how network resources (NS-3) are bridged.

### Key Talking Points & Script:
1. **Resolution of Literature Drawbacks:**
   - *"Existing literature suffers from three fatal flaws: pure ML routing causes excessive battery drain on UAVs; standard PSO gets trapped in local optima with static parameters; and fixed-weight schemes fail when velocity variance spikes."*
   - *"To resolve this, our implementation introduces a 3-Phase decoupled framework."*
2. **Phase 1: ML Link Expiration Time (LET) Predictor (XGBoost + SVR):**
   - *"Instead of using ML for per-packet routing, we use a hybrid ensemble of XGBoost and Support Vector Regression (SVR) trained offline. It predicts the future Link Expiration Time (LET) in seconds and overall QoS suitability online in milliseconds ($R^2 > 0.95$)."*
   - *"The underlying ground truth uses our 3D Kinematic quadratic formulation ($a\cdot LET^2 + b\cdot LET + c = 0$) combining relative velocity and distance."*
3. **Phase 2: Dynamic Adaptive Weighting & Adaptive PSO (APSO):**
   - *"In Phase 2, fitness factor weights ($w_{energy}, w_{dist}, w_{let}, w_{mob}$) are not static. Our Dynamic Weighting Mechanism measures real-time network velocity variance $\sigma_v^2$. If the swarm moves erratically, link stability weights increase automatically."*
   - *"Our Adaptive PSO dynamically decays inertia weight $w(t)$ from 0.9 to 0.4 and cognitive/social parameters ($c_1, c_2$), while actively monitoring swarm diversity ($I_{div} < 0.05$) to avoid premature convergence."*
4. **Phase 3: Group Mobility Clustering & Event-Driven Triggers:**
   - *"Member nodes join Cluster Heads using our 3D Group Mobility Similarity metric $S_{ij}$, balancing spatial proximity, speed magnitude similarity, and 3D directional cosine alignment."*
   - *"Crucially, re-clustering does NOT run on a rigid timer. It is strictly event-driven — triggered only if battery falls below 20%, predicted LET drops below 3.0s, or relative speed exceeds 25 m/s. This drastically slashes routing control overhead."*
5. **Resources & NS-3 Trace Integration:**
   - *"Our implementation includes an NS-3 Trace Exporter and Validator (`ns3_helper.py`, `ns3_fanet_simulation.cc`), generating 3D mobility traces fully validated for IEEE 802.11a/AODV protocol testing in NS-3."*

---

## 🎤 Speaker 3: Output System, Benchmarks & Evaluation
**File:** [`output_system.py`](file:///p:/UROP_PROJECT_G01/output_system.py)  
**Time Allocation:** ~3 to 4 minutes  
**Core Goal:** Demonstrate the quantitative performance advantages of the framework compared to 5 literature baselines across 50 to 1000 UAV nodes.

### Key Talking Points & Script:
1. **Experimental Setup & Baselines:**
   - *"In our output and evaluation stage, we simulated network scalability from 50 to 1000 UAV nodes and compared our Proposed Hybrid PSO-ML against 5 state-of-the-art literature papers: Standard PSO (Paper 1), Pure ML Routing (Paper 2), Fixed-Weight Scheme (Paper 3), Moth-Flame Optimization (Paper 4), and GWO-PSO Hybrid (Paper 5)."*
2. **Quantitative Results Breakdown:**
   - **Throughput:** *"Our proposed framework achieves **9.4 Kbps**, an enhancement of up to 46% over Standard PSO (6.4 Kbps) and 80% over fixed weights (5.2 Kbps)."*
   - **Transmission Delay:** *"Reduced down to **0.21 seconds**, compared to 0.44s for Standard PSO and 0.62s for Pure ML."*
   - **Packet Delivery Ratio (PDR):** *"Maintains a resilient **95.2%**, resisting packet drops even as network density scales to 1000 UAVs."*
   - **Energy Efficiency & CH Lifetime:** *"Energy efficiency reaches **94.0%**, and Cluster Head lifetime is extended to **28.0 seconds** (nearly double Standard PSO's 15.5s), because event-driven re-clustering eliminates needless re-elections."*
3. **Generated Publication Artifacts:**
   - *"Our output module automatically renders 5 publication-ready benchmark figures in `output_plots/`: `throughput_vs_nodes.png`, `delay_vs_nodes.png`, `pdr_vs_nodes.png`, `energy_eff_vs_nodes.png`, and `ch_lifetime_vs_nodes.png`."*
4. **Conclusion & Handover:**
   - *"To summarize: By combining 3D kinematic LET prediction, dynamic adaptive weighting, adaptive PSO search, and event-driven re-clustering, our framework achieves state-of-the-art QoS and energy efficiency in high-mobility FANETs. Thank you, and we welcome any questions."*

---

## 💡 Anticipated Questions & Answers (Q&A Prep)

| Question | Recommended Answer |
| :--- | :--- |
| **Q: Why combine PSO with ML instead of using ML directly for routing?** | *Speaker 2:* Pure ML routing requires heavy per-packet or per-second neural inferences that rapidly deplete UAV batteries and introduce high inference delay. By decoupling ML to predict forward-looking link stability offline/periodically, fast Adaptive PSO can optimize the candidate set in milliseconds with minimal energy. |
| **Q: What happens if a Cluster Head runs out of battery mid-flight?** | *Speaker 2:* Our Phase 3 Event-Driven monitor continuously checks CH residual energy. If battery drops below 20%, an immediate event trigger fires, re-running the adaptive optimizer to seamlessly elect a new healthy CH before link failure occurs. |
| **Q: Why Gauss-Markov instead of Random Waypoint mobility?** | *Speaker 1:* Random Waypoint introduces unrealistic sharp turns and sudden stops that real fixed-wing or quadcopter UAVs cannot physically execute. Gauss-Markov mobility enforces continuous velocity correlation and smooth acceleration curves. |
| **Q: How does the system scale to 1000 UAVs?** | *Speaker 3:* As shown in our scalability benchmarks, our adaptive transmission power and group mobility similarity ($S_{ij}$) prevent cluster overlap and interference, maintaining a high PDR (>90%) even at 1000 nodes. |

