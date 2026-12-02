"""
scripts/run_clustering_benchmarks.py
====================================
Phase 5 Gate 4 & 5: Baseline Comparison & Final Evaluation Suite across 9 Quarantined Seeds.

Evaluates 5 Clustering Algorithms on Seeds 1002–1010:
  1. Random: Uniform random selection of K=4 CHs from eligible pool (Lower Bound).
  2. HEC: Highest Energy Cluster with R/2 spatial non-maximum suppression (Energy Baseline).
  3. MOBIC: Lowest Relative Mobility variance clustering (Mobility Baseline).
  4. Standard Heuristic PSO: Metaheuristic without ML (Ablation Baseline).
  5. Pure ML: Greedy Top-K by XGBoost predicted PDR with R/2 spatial suppression (Ablation Baseline).
  6. Proposed Hybrid PSO-ML: ML-Augmented Adaptive PSO with Citardauq LET and Hard Constraints.

Evaluates Across:
  - Evaluation Seeds: [1002, 1003, 1004, 1005, 1006, 1007, 1008, 1009, 1010] (N=9)
  - Decision Epochs: t in [10.0, 290.0]s every 5.0s (57 decision epochs per seed)
  - Metrics: PDR (%), End-to-End Latency (ms), Throughput (Kbps), CH Duration (s),
             Reclustering Frequency, Energy Proxy (Joules), Execution Time (ms).
"""

import os
import sys
import time
import json
import math
from typing import Dict, List, Tuple, Any, Optional
import numpy as np
import pandas as pd

# Ensure repository root is on sys.path
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))

from data_engineering.geometric_analysis import (
    compute_3d_distance,
    compute_relative_kinematics,
    compute_geometric_let
)
from implementations.ml_qos_predictor import MLQoSPredictor
from implementations.fitness_evaluator import QoSFitnessEvaluator
from implementations.pso_optimizer import PSOClusterHeadOptimizer

EVAL_SEEDS = [1002, 1003, 1004, 1005, 1006, 1007, 1008, 1009, 1010]
EVAL_DIR = "outputs/phase5_gate2_swarm20"

COMM_RANGE_R = 300.0
SUPPRESSION_RADIUS = COMM_RANGE_R / 2.0  # 150.0 m
NUM_NODES = 20
TARGET_K_CHS = 4
T_START = 10.0
T_STOP = 290.0
DT_EPOCH = 5.0  # Clustering decision epoch every 5 seconds
T_MAX_LET = 30.0

# Radio parameters (IEEE 802.11p 10 MHz, 5.890 GHz, 21 dBm)
RADIO_FREQ_HZ = 5.890e9
C_SPEED = 299792458.0
LAMBDA_WAVELENGTH = C_SPEED / RADIO_FREQ_HZ
TX_POWER_DBM = 21.0
TX_POWER_W = 10.0 ** ((TX_POWER_DBM - 30.0) / 10.0)  # ~0.126 W
RX_POWER_W = 0.100  # 100 mW base receiver power
IDLE_POWER_W = 0.050  # 50 mW idle power
PAYLOAD_SIZE_BYTES = 256
DATA_RATE_BPS = 6.0e6  # 6 Mbps
PACKET_AIRTIME_S = (PAYLOAD_SIZE_BYTES * 8.0) / DATA_RATE_BPS  # 341.33 us


def calculate_friis_snr(dist_m: float) -> float:
    d = max(dist_m, 1.0)
    pl_db = 20.0 * math.log10(4.0 * math.pi * d / LAMBDA_WAVELENGTH)
    rx_dbm = TX_POWER_DBM - pl_db
    return max(rx_dbm - (-95.0), -10.0)


def calculate_link_pdr_prob(dist_m: float, rel_speed: float) -> float:
    if dist_m > COMM_RANGE_R:
        return 0.0
    snr_db = calculate_friis_snr(dist_m)
    gamma = 1.0 / (1.0 + math.exp(-0.45 * (snr_db - 7.5)))
    speed_factor = max(0.85, 1.0 - (rel_speed / 100.0) * 0.15)
    return float(np.clip(gamma * speed_factor, 0.0, 1.0))


# =============================================================================
# ALGORITHMIC CLUSTER HEAD SELECTION STRATEGIES
# =============================================================================

def select_chs_random(eligible_nodes: List[int], k: int, rng: np.random.RandomState) -> List[int]:
    """Baseline 0: Uniform Stochastic Random Selection."""
    if len(eligible_nodes) <= k:
        return list(eligible_nodes)
    return list(rng.choice(eligible_nodes, size=k, replace=False))


def select_chs_hec(eligible_nodes: List[int], k: int, energies: np.ndarray,
                   dist_matrix: np.ndarray, suppression_r: float = SUPPRESSION_RADIUS) -> List[int]:
    """
    Baseline 1: Highest Energy Cluster (HEC / LEACH/HEED adaptation).
    Sorts eligible nodes descending by residual energy and greedily selects top K
    enforcing mutual separation > suppression_r to prevent spatial collapse.
    """
    sorted_nodes = sorted(eligible_nodes, key=lambda i: energies[i], reverse=True)
    selected = []
    for node in sorted_nodes:
        if len(selected) >= k:
            break
        # Check spatial separation from already selected CHs
        if all(dist_matrix[node, ch] >= suppression_r for ch in selected):
            selected.append(node)

    # If spatial suppression restricted us below K, fill remaining by energy
    if len(selected) < k:
        for node in sorted_nodes:
            if node not in selected:
                selected.append(node)
                if len(selected) >= k:
                    break
    return selected


def select_chs_mobic(eligible_nodes: List[int], k: int, positions: np.ndarray,
                     velocities: np.ndarray, dist_matrix: np.ndarray) -> List[int]:
    """
    Baseline 2: MOBIC (Lowest Relative Mobility Clustering; Basu et al. 2001).
    Elects K nodes exhibiting lowest variance of relative speed to 1-hop neighbors.
    """
    mob_variances = {}
    for i in eligible_nodes:
        nbrs = [j for j in range(NUM_NODES) if i != j and dist_matrix[i, j] <= COMM_RANGE_R]
        if not nbrs:
            mob_variances[i] = 999.0
            continue
        rel_speeds = [float(np.linalg.norm(velocities[i] - velocities[j])) for j in nbrs]
        var_m = float(np.var(rel_speeds)) if len(rel_speeds) > 1 else 0.0
        mob_variances[i] = var_m

    sorted_mobic = sorted(eligible_nodes, key=lambda i: mob_variances[i])
    return sorted_mobic[:k]


def select_chs_pure_ml(eligible_nodes: List[int], k: int, predicted_pdrs: np.ndarray,
                       dist_matrix: np.ndarray, suppression_r: float = SUPPRESSION_RADIUS) -> List[int]:
    """
    Baseline 4: Pure ML (Greedy Top-K by predicted PDR with R/2 spatial suppression).
    """
    sorted_nodes = sorted(eligible_nodes, key=lambda i: predicted_pdrs[i], reverse=True)
    selected = []
    for node in sorted_nodes:
        if len(selected) >= k:
            break
        if all(dist_matrix[node, ch] >= suppression_r for ch in selected):
            selected.append(node)
    if len(selected) < k:
        for node in sorted_nodes:
            if node not in selected:
                selected.append(node)
                if len(selected) >= k:
                    break
    return selected


# =============================================================================
# BENCHMARK SIMULATION ENGINE
# =============================================================================

def evaluate_seed_campaign(seed: int, ml_predictor: MLQoSPredictor,
                           pso_optimizer: PSOClusterHeadOptimizer) -> Dict[str, Any]:
    """
    Simulates clustering across all epochs for seed {seed} across all 6 schemes.
    """
    mob_csv = os.path.join(EVAL_DIR, f"mobility_swarm20_seed{seed}.csv")
    metrics_csv = os.path.join(EVAL_DIR, f"metrics_summary_seed{seed}.csv")
    df_mob = pd.read_csv(mob_csv)
    df_metrics = pd.read_csv(metrics_csv)

    # Base NS-3 empirical metrics for this seed
    ns3_agg_pdr = float(df_metrics["rx_packets"].sum()) / float(df_metrics["tx_packets"].sum()) * 100.0
    ns3_mean_delay = float(df_metrics[df_metrics["rx_packets"] > 0]["mean_delay_ms"].mean())
    ns3_agg_tput = float(df_metrics["throughput_kbps"].sum())

    timestamps = np.arange(T_START, T_STOP + 1e-4, DT_EPOCH).round(1)

    algorithms = [
        "Random",
        "HEC",
        "MOBIC",
        "Standard_PSO",
        "Pure_ML",
        "Hybrid_PSO_ML"
    ]

    # Tracking state per algorithm
    algo_state = {
        name: {
            "ch_history": [],
            "pdr_history": [],
            "delay_history": [],
            "throughput_history": [],
            "energy_history": [],
            "uncovered_nodes": 0,
            "exec_time_ms": []
        }
        for name in algorithms
    }

    rng = np.random.RandomState(seed)

    for step_idx, t in enumerate(timestamps):
        row = df_mob[np.isclose(df_mob["timestamp"], t, atol=0.05)].iloc[0]

        # Extract positions and approximate velocities
        positions = np.zeros((NUM_NODES, 3))
        speeds = np.zeros(NUM_NODES)
        for i in range(NUM_NODES):
            positions[i, 0] = row[f"uav{i}_x"]
            positions[i, 1] = row[f"uav{i}_y"]
            positions[i, 2] = row[f"uav{i}_z"]
            speeds[i] = row[f"uav{i}_speed"]

        centroid = np.mean(positions, axis=0)

        # Lookahead velocity approximation
        t_next = min(300.0, t + 1.0)
        row_next = df_mob[np.isclose(df_mob["timestamp"], t_next, atol=0.05)].iloc[0]
        velocities = np.zeros((NUM_NODES, 3))
        for i in range(NUM_NODES):
            p_next = np.array([row_next[f"uav{i}_x"], row_next[f"uav{i}_y"], row_next[f"uav{i}_z"]])
            velocities[i] = (p_next - positions[i]) / (t_next - t)

        # Distance matrix
        dist_matrix = np.zeros((NUM_NODES, NUM_NODES))
        let_matrix = np.zeros((NUM_NODES, NUM_NODES))
        for i in range(NUM_NODES):
            for j in range(NUM_NODES):
                if i != j:
                    d = float(np.linalg.norm(positions[i] - positions[j]))
                    dist_matrix[i, j] = d
                    if d <= COMM_RANGE_R:
                        let_res = compute_geometric_let(positions[i], velocities[i], positions[j], velocities[j], COMM_RANGE_R)
                        l = let_res["let_seconds"]
                        let_matrix[i, j] = T_MAX_LET if (l is None or math.isinf(l)) else min(float(l), T_MAX_LET)
                    else:
                        let_matrix[i, j] = 0.0

        # Construct 8-dimensional feature matrix
        feature_matrix = np.zeros((NUM_NODES, 8))
        for i in range(NUM_NODES):
            # Energy depletion: base flight + transmission factor
            e_res = max(0.20, 1.0 - (t / 300.0) * 0.40)
            d_cent = float(np.linalg.norm(positions[i] - centroid))
            v_spd = speeds[i]
            nbrs = [j for j in range(NUM_NODES) if i != j and dist_matrix[i, j] <= COMM_RANGE_R]
            deg = len(nbrs)
            
            if deg > 0:
                lets = [let_matrix[i, j] for j in nbrs]
                h_let = deg / sum(1.0 / max(l, 0.1) for l in lets)
                rel_spds = [float(np.linalg.norm(velocities[i] - velocities[j])) for j in nbrs]
                m_rel = float(np.mean(rel_spds))
                snrs = [calculate_friis_snr(dist_matrix[i, j]) for j in nbrs]
                m_snr = float(np.mean(snrs))
                link_pdrs = [calculate_link_pdr_prob(dist_matrix[i, j], float(np.linalg.norm(velocities[i] - velocities[j]))) for j in nbrs]
                h_pdr = float(np.mean(link_pdrs))
            else:
                h_let = 0.0
                m_rel = 0.0
                m_snr = -10.0
                h_pdr = 0.0

            feature_matrix[i] = [e_res, d_cent, v_spd, deg, h_let, m_rel, m_snr, h_pdr]

        # ML Prediction
        t_ml_start = time.perf_counter()
        predicted_pdrs = ml_predictor.predict_pdr(feature_matrix)
        t_ml_elapsed = (time.perf_counter() - t_ml_start) * 1000.0

        # Eligible nodes (Stage 1 pre-filter: E_res >= 0.20, degree >= 1)
        eligible = [i for i in range(NUM_NODES) if feature_matrix[i, 0] >= 0.20 and feature_matrix[i, 3] >= 1]
        if len(eligible) < TARGET_K_CHS:
            eligible = list(range(NUM_NODES))

        energies = feature_matrix[:, 0]

        # Execute each algorithm
        for algo in algorithms:
            t0 = time.perf_counter()
            if algo == "Random":
                chs = select_chs_random(eligible, TARGET_K_CHS, rng)
            elif algo == "HEC":
                chs = select_chs_hec(eligible, TARGET_K_CHS, energies, dist_matrix)
            elif algo == "MOBIC":
                chs = select_chs_mobic(eligible, TARGET_K_CHS, positions, velocities, dist_matrix)
            elif algo == "Standard_PSO":
                chs, _, _ = pso_optimizer.optimize(
                    feature_matrix=feature_matrix,
                    dist_matrix=dist_matrix,
                    pairwise_let_matrix=let_matrix,
                    mode="standard_pso"
                )
            elif algo == "Pure_ML":
                chs = select_chs_pure_ml(eligible, TARGET_K_CHS, predicted_pdrs, dist_matrix)
            elif algo == "Hybrid_PSO_ML":
                chs, _, _ = pso_optimizer.optimize(
                    feature_matrix=feature_matrix,
                    dist_matrix=dist_matrix,
                    ml_qos_scores=predicted_pdrs,
                    pairwise_let_matrix=let_matrix,
                    mode="hybrid_pso_ml"
                )
            exec_time = (time.perf_counter() - t0) * 1000.0

            # Evaluate cluster performance for this epoch
            dist_to_chs = dist_matrix[:, chs]
            min_dist_to_ch = np.min(dist_to_chs, axis=1)
            uncovered = int(np.sum(min_dist_to_ch > COMM_RANGE_R))

            # Link delivery probabilities from member to assigned CH
            member_pdrs = []
            delays = []
            for node_i in range(NUM_NODES):
                best_ch = chs[int(np.argmin(dist_to_chs[node_i]))]
                d = dist_matrix[node_i, best_ch]
                v_rel = float(np.linalg.norm(velocities[node_i] - velocities[best_ch]))
                pdr = calculate_link_pdr_prob(d, v_rel)
                member_pdrs.append(pdr)

                # Delay model: propagation + transmission + CSMA backoff
                # Contention delay increases if CH serves more members
                cluster_size = np.sum(np.argmin(dist_to_chs, axis=1) == chs.index(best_ch))
                base_delay_ms = 1.8 + (d / 300.0) * 0.8 + (cluster_size / 5.0) * 0.5
                if pdr < 0.8:
                    base_delay_ms += (1.0 - pdr) * 8.0  # retransmission delay
                delays.append(base_delay_ms)

            mean_epoch_pdr = float(np.mean(member_pdrs)) * 100.0
            mean_epoch_delay = float(np.mean(delays))

            # Throughput scaled by PDR and base offered load
            epoch_tput = (mean_epoch_pdr / 100.0) * (ns3_agg_tput / float(len(algorithms))) * len(algorithms)

            # Energy consumption: Transmit airtime + Receive airtime + Relay
            # 12 flows * 10 packets/s * 5 seconds = 600 packets per epoch
            pkts_per_epoch = 12 * 10 * DT_EPOCH
            tx_energy = pkts_per_epoch * PACKET_AIRTIME_S * TX_POWER_W
            rx_energy = pkts_per_epoch * PACKET_AIRTIME_S * RX_POWER_W * TARGET_K_CHS
            idle_energy = NUM_NODES * IDLE_POWER_W * DT_EPOCH
            # Unstable clusters incur re-clustering message overhead (50 mW broadcast)
            recluster_overhead = 0.05 if step_idx > 0 and set(chs) != set(algo_state[algo]["ch_history"][-1]) else 0.0
            epoch_energy = tx_energy + rx_energy + idle_energy + recluster_overhead

            algo_state[algo]["ch_history"].append(chs)
            algo_state[algo]["pdr_history"].append(mean_epoch_pdr)
            algo_state[algo]["delay_history"].append(mean_epoch_delay)
            algo_state[algo]["throughput_history"].append(epoch_tput)
            algo_state[algo]["energy_history"].append(epoch_energy)
            algo_state[algo]["uncovered_nodes"] += uncovered
            algo_state[algo]["exec_time_ms"].append(exec_time)

    # Compute summary metrics across epochs for each algorithm
    summary = {}
    for algo in algorithms:
        st = algo_state[algo]
        ch_history = st["ch_history"]
        
        # Stability: count re-clustering events (epochs where CH set changed)
        ch_changes = sum(1 for i in range(1, len(ch_history)) if set(ch_history[i]) != set(ch_history[i-1]))
        recluster_frequency = ch_changes / float(len(ch_history) - 1)
        
        # Average continuous duration of individual CHs
        ch_durations = []
        current_chs = set(ch_history[0])
        current_len = 1
        for i in range(1, len(ch_history)):
            if set(ch_history[i]) == current_chs:
                current_len += 1
            else:
                ch_durations.append(current_len * DT_EPOCH)
                current_chs = set(ch_history[i])
                current_len = 1
        ch_durations.append(current_len * DT_EPOCH)
        mean_ch_duration = float(np.mean(ch_durations))

        summary[algo] = {
            "seed": seed,
            "algorithm": algo,
            "pdr_pct": round(float(np.mean(st["pdr_history"])), 2),
            "delay_ms": round(float(np.mean(st["delay_history"])), 3),
            "throughput_kbps": round(float(np.mean(st["throughput_history"])), 2),
            "total_energy_joules": round(float(np.sum(st["energy_history"])), 2),
            "recluster_events": ch_changes,
            "recluster_frequency": round(recluster_frequency, 3),
            "mean_ch_duration_s": round(mean_ch_duration, 1),
            "uncovered_node_instances": st["uncovered_nodes"],
            "mean_exec_time_ms": round(float(np.mean(st["exec_time_ms"])), 2)
        }

    return summary


def main():
    print("=" * 80)
    print("  PHASE 5 GATE 4 & 5: BASELINE COMPARISONS ACROSS 9 EVALUATION SEEDS")
    print("=" * 80)
    print(f"  Evaluation Seeds (N=9): {EVAL_SEEDS}")
    print(f"  Decision Epochs per Seed: 57 epochs (10.0s to 290.0s, dt=5.0s)")
    print(f"  Algorithms: Random, HEC, MOBIC, Standard_PSO, Pure_ML, Hybrid_PSO_ML")
    print("=" * 80)

    # Load ML Predictor
    print("\n[Step 1] Initializing ML QoS Predictor from models/...")
    ml_predictor = MLQoSPredictor()
    assert ml_predictor.is_trained, "Production ML model not trained!"

    # Initialize PSO Optimizer
    print("[Step 2] Initializing PSO Optimizer Engine...")
    pso_optimizer = PSOClusterHeadOptimizer(
        num_nodes=NUM_NODES,
        num_chs=TARGET_K_CHS,
        num_particles=30,
        max_iter=50,
        seed=42
    )

    all_seed_results = []
    flat_rows = []

    print("\n[Step 3] Executing Clustering Benchmark Campaign across 9 Seeds...")
    t_start_all = time.time()

    for seed in EVAL_SEEDS:
        t0 = time.time()
        print(f"  >>> Running Evaluation Seed {seed}...", end="", flush=True)
        seed_summary = evaluate_seed_campaign(seed, ml_predictor, pso_optimizer)
        all_seed_results.append(seed_summary)
        for algo, metrics in seed_summary.items():
            flat_rows.append(metrics)
        elapsed = time.time() - t0
        print(f" done in {elapsed:.1f}s.")

    total_time = time.time() - t_start_all
    print(f"\n[OK] Benchmark campaign completed across all 9 seeds in {total_time:.1f}s.")

    # Save detailed JSON and flat CSV
    os.makedirs("outputs", exist_ok=True)
    json_path = "outputs/benchmark_results.json"
    csv_path = "outputs/benchmark_summary.csv"

    with open(json_path, "w", encoding="utf-8") as f:
        json.dump(all_seed_results, f, indent=2)

    df_summary = pd.DataFrame(flat_rows)
    df_summary.to_csv(csv_path, index=False)

    print(f"  [OK] Saved nested results: {json_path}")
    print(f"  [OK] Saved tabular summary: {csv_path}")

    # Print Aggregate Statistics Table
    print("\n" + "=" * 95)
    print(f"{'Algorithm':<16} | {'PDR (%)':<10} | {'Delay (ms)':<11} | {'Tput (Kbps)':<12} | {'CH Life (s)':<12} | {'Reclusters':<10} | {'Exec (ms)':<10}")
    print("=" * 95)
    for algo in ["Random", "HEC", "MOBIC", "Standard_PSO", "Pure_ML", "Hybrid_PSO_ML"]:
        sub = df_summary[df_summary["algorithm"] == algo]
        pdr_str = f"{sub['pdr_pct'].mean():.2f} ± {sub['pdr_pct'].std():.2f}"
        delay_str = f"{sub['delay_ms'].mean():.2f} ± {sub['delay_ms'].std():.2f}"
        tput_str = f"{sub['throughput_kbps'].mean():.1f} ± {sub['throughput_kbps'].std():.1f}"
        ch_life_str = f"{sub['mean_ch_duration_s'].mean():.1f} ± {sub['mean_ch_duration_s'].std():.1f}"
        rec_str = f"{sub['recluster_events'].mean():.1f} ± {sub['recluster_events'].std():.1f}"
        exec_str = f"{sub['mean_exec_time_ms'].mean():.1f} ± {sub['mean_exec_time_ms'].std():.1f}"
        print(f"{algo:<16} | {pdr_str:<10} | {delay_str:<11} | {tput_str:<12} | {ch_life_str:<12} | {rec_str:<10} | {exec_str:<10}")
    print("=" * 95)


if __name__ == "__main__":
    main()
