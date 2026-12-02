"""
fitness_evaluator.py
====================
Multi-Objective Fitness Evaluation Module for FANET Cluster Head Selection.

Implements the Phase 4.1 Frozen PSO Formulation (PHASE4_1_PSO_FORMULATION_FINAL.md):
  1. Deterministic Feasibility Pre-Filtering (Stage 1):
     - Disqualify nodes with E_res < 0.20.
     - Disqualify isolated nodes with degree k_i(R) == 0.
  2. Hard Topological Feasibility Gate (Stage 2):
     - If any node in the network is uncovered (min_{j in CH} d_ij > R), return fitness = -inf.
  3. Soft Multi-Objective Pareto Formulation:
     J(CH) = w1 * F_PDR + w2 * F_LET + w3 * F_energy - lambda * P_cap
     Frozen weights: w1 = 0.40, w2 = 0.30, w3 = 0.30, lambda = 0.10.
  4. Ablation Standard PSO Fitness (without ML):
     J_heuristic(CH) = w1 * F_LET + w2 * F_energy + w3 * F_dist - lambda * P_cap.
"""

import math
from typing import List, Dict, Any, Optional, Tuple
import numpy as np


class QoSFitnessEvaluator:
    """
    Evaluates multi-factor fitness for candidate Cluster Head subsets.
    Supports both Proposed Hybrid PSO-ML and Standard Heuristic PSO (ablation).
    """
    def __init__(self, w_pdr: float = 0.40, w_let: float = 0.30,
                 w_energy: float = 0.30, lambda_cap: float = 0.10,
                 comm_range_r: float = 300.0, t_max_let: float = 30.0,
                 min_battery_threshold: float = 0.20):
        # Frozen weights from PHASE4_1_PSO_FORMULATION_FINAL.md
        self.w_pdr = w_pdr
        self.w_let = w_let
        self.w_energy = w_energy
        self.lambda_cap = lambda_cap
        self.comm_range_r = comm_range_r
        self.t_max_let = t_max_let
        self.min_battery_threshold = min_battery_threshold

        # Legacy adaptive weights storage for backwards compatibility
        self.w_dist = 0.25
        self.w_mob = 0.25

    def pre_filter_eligible_nodes(self, feature_matrix: np.ndarray,
                                  dist_matrix: np.ndarray) -> List[int]:
        """
        Stage 1: Deterministic Feasibility Pre-Filtering.
        Disqualifies nodes with E_res < 0.20 or degree k_i(R) == 0.
        Returns list of eligible candidate CH node IDs.
        """
        num_nodes = feature_matrix.shape[0]
        eligible = []

        for i in range(num_nodes):
            # Energy ratio is at col 0 in 8-feat matrix, or col 4 in legacy 10-feat
            e_res = float(feature_matrix[i, 0] if feature_matrix.shape[1] == 8 else feature_matrix[i, 4])
            # Neighbor degree
            neighbors = np.where((dist_matrix[i] <= self.comm_range_r) & (dist_matrix[i] > 1e-4))[0]

            if e_res >= self.min_battery_threshold and len(neighbors) > 0:
                eligible.append(i)

        return eligible

    def evaluate_hybrid_pso_solution(self, ch_indices: List[int],
                                     feature_matrix: np.ndarray,
                                     dist_matrix: np.ndarray,
                                     ml_pdr_scores: np.ndarray,
                                     pairwise_let_matrix: Optional[np.ndarray] = None) -> float:
        """
        Stage 2: Rigorous Multi-Objective Evaluation for Proposed Hybrid PSO-ML.
        Returns J(CH) in [-inf, 1.0].
        """
        if len(ch_indices) == 0:
            return float("-inf")

        num_nodes = dist_matrix.shape[0]
        k_chs = len(ch_indices)
        c_max = math.ceil(1.5 * (num_nodes / float(k_chs)))

        # 1. Hard Feasibility Gate: Topological Coverage Check
        # For every node i, distance to nearest CH must be <= R
        dist_to_chs = dist_matrix[:, ch_indices]  # shape: (num_nodes, k_chs)
        min_dist_to_ch = np.min(dist_to_chs, axis=1)

        if np.any(min_dist_to_ch > self.comm_range_r):
            # Topological partition / Uncovered nodes exist
            return float("-inf")

        # 2. Hard Feasibility Gate: Battery Check on Elected CHs
        ch_energies = []
        for ch in ch_indices:
            e_res = float(feature_matrix[ch, 0] if feature_matrix.shape[1] == 8 else feature_matrix[ch, 4])
            if e_res < self.min_battery_threshold:
                return float("-inf")
            ch_energies.append(e_res)

        # 3. Cluster Membership Assignment (Voronoi nearest CH)
        cluster_assignments = np.argmin(dist_to_chs, axis=1)  # index into ch_indices
        clusters = {j: [] for j in range(k_chs)}
        for node_idx, ch_slot in enumerate(cluster_assignments):
            clusters[ch_slot].append(node_idx)

        # 4. Term 1: Delivery Reliability F_PDR
        # Mean predicted PDR of candidate CHs (or member links)
        f_pdr = float(np.mean([ml_pdr_scores[ch] for ch in ch_indices]))
        f_pdr = float(np.clip(f_pdr, 0.0, 1.0))

        # 5. Term 2: Kinematic Stability F_LET
        # Harmonic mean of Citardauq LET across cluster member links, normalized by T_max
        let_scores_per_ch = []
        for ch_slot, ch_id in enumerate(ch_indices):
            members = clusters[ch_slot]
            if len(members) <= 1:
                let_scores_per_ch.append(1.0)
                continue

            inv_lets = []
            for m in members:
                if m == ch_id:
                    continue
                if pairwise_let_matrix is not None:
                    let_val = pairwise_let_matrix[ch_id, m]
                else:
                    # Feature column approximation
                    let_val = float(feature_matrix[ch_id, 4] if feature_matrix.shape[1] == 8 else feature_matrix[ch_id, 9])
                let_clamped = max(0.1, min(float(let_val), self.t_max_let))
                inv_lets.append(1.0 / let_clamped)

            if inv_lets:
                harmonic_let = len(inv_lets) / sum(inv_lets)
                norm_let = harmonic_let / self.t_max_let
                let_scores_per_ch.append(min(1.0, norm_let))
            else:
                let_scores_per_ch.append(1.0)

        f_let = float(np.mean(let_scores_per_ch))

        # 6. Term 3: Energy Reserve F_energy
        # Worst-case residual battery ratio among elected CHs
        f_energy = float(min(ch_energies))

        # 7. Term 4: Cluster Capacity Load Penalty P_cap
        p_cap = 0.0
        for ch_slot in range(k_chs):
            cluster_size = len(clusters[ch_slot])
            if cluster_size > c_max:
                p_cap += ((cluster_size - c_max) / float(c_max)) ** 2

        # Combined Multi-Objective Fitness
        fitness = (
            self.w_pdr * f_pdr +
            self.w_let * f_let +
            self.w_energy * f_energy -
            self.lambda_cap * p_cap
        )
        return float(fitness)

    def evaluate_standard_pso_solution(self, ch_indices: List[int],
                                       feature_matrix: np.ndarray,
                                       dist_matrix: np.ndarray,
                                       pairwise_let_matrix: Optional[np.ndarray] = None) -> float:
        """
        Stage 2 Ablation: Standard Heuristic PSO (without ML).
        Replaces ML PDR with spatial proximity score F_dist.
        """
        if len(ch_indices) == 0:
            return float("-inf")

        num_nodes = dist_matrix.shape[0]
        k_chs = len(ch_indices)
        c_max = math.ceil(1.5 * (num_nodes / float(k_chs)))

        dist_to_chs = dist_matrix[:, ch_indices]
        min_dist_to_ch = np.min(dist_to_chs, axis=1)

        if np.any(min_dist_to_ch > self.comm_range_r):
            return float("-inf")

        ch_energies = []
        for ch in ch_indices:
            e_res = float(feature_matrix[ch, 0] if feature_matrix.shape[1] == 8 else feature_matrix[ch, 4])
            if e_res < self.min_battery_threshold:
                return float("-inf")
            ch_energies.append(e_res)

        cluster_assignments = np.argmin(dist_to_chs, axis=1)
        clusters = {j: [] for j in range(k_chs)}
        for node_idx, ch_slot in enumerate(cluster_assignments):
            clusters[ch_slot].append(node_idx)

        # F_dist: Spatial Proximity (1 / (1 + d / R))
        dist_scores = []
        for ch_slot, ch_id in enumerate(ch_indices):
            members = clusters[ch_slot]
            for m in members:
                dist_scores.append(1.0 / (1.0 + dist_matrix[m, ch_id] / self.comm_range_r))
        f_dist = float(np.mean(dist_scores)) if dist_scores else 0.5

        # F_LET
        let_scores_per_ch = []
        for ch_slot, ch_id in enumerate(ch_indices):
            members = clusters[ch_slot]
            if len(members) <= 1:
                let_scores_per_ch.append(1.0)
                continue
            inv_lets = []
            for m in members:
                if m == ch_id:
                    continue
                let_val = pairwise_let_matrix[ch_id, m] if pairwise_let_matrix is not None else 15.0
                let_clamped = max(0.1, min(float(let_val), self.t_max_let))
                inv_lets.append(1.0 / let_clamped)
            if inv_lets:
                harmonic_let = len(inv_lets) / sum(inv_lets)
                let_scores_per_ch.append(min(1.0, harmonic_let / self.t_max_let))
            else:
                let_scores_per_ch.append(1.0)
        f_let = float(np.mean(let_scores_per_ch))

        # F_energy
        f_energy = float(min(ch_energies))

        # P_cap
        p_cap = 0.0
        for ch_slot in range(k_chs):
            c_size = len(clusters[ch_slot])
            if c_size > c_max:
                p_cap += ((c_size - c_max) / float(c_max)) ** 2

        fitness = (
            self.w_pdr * f_dist +
            self.w_let * f_let +
            self.w_energy * f_energy -
            self.lambda_cap * p_cap
        )
        return float(fitness)

    # -------------------------------------------------------------------------
    # Legacy compatibility methods
    # -------------------------------------------------------------------------
    def compute_adaptive_weights(self, feature_matrix: np.ndarray) -> dict[str, float]:
        """Legacy helper for backwards compatibility."""
        return {
            "w_energy": self.w_energy,
            "w_dist": self.w_dist,
            "w_let": self.w_let,
            "w_mob": self.w_mob
        }

    def evaluate_node_fitness(self, energy_ratio: float, avg_intra_dist: float,
                              predicted_let: float, rel_speed: float,
                              max_range: float = 300.0) -> float:
        """Legacy single-node fitness helper."""
        e_score = np.clip(energy_ratio, 0.0, 1.0)
        d_score = 1.0 / (1.0 + avg_intra_dist / max_range)
        let_score = np.clip(predicted_let / 30.0, 0.0, 1.0)
        mob_score = np.clip(1.0 - (rel_speed / 50.0), 0.0, 1.0)

        fitness = 0.25 * e_score + 0.25 * d_score + 0.25 * let_score + 0.25 * mob_score
        return float(fitness)

    def evaluate_swarm_particle(self, particle_ch_indices: list[int], feature_matrix: np.ndarray,
                                ml_qos_scores: np.ndarray, dist_matrix: np.ndarray,
                                predicted_lets: np.ndarray = None,
                                tx_powers: np.ndarray = None) -> float:
        """Legacy particle evaluation adapter routing to evaluate_hybrid_pso_solution."""
        return self.evaluate_hybrid_pso_solution(
            ch_indices=particle_ch_indices,
            feature_matrix=feature_matrix,
            dist_matrix=dist_matrix,
            ml_pdr_scores=ml_qos_scores
        )
