"""
fitness_evaluator.py
====================
Multi-Factor Adaptive Weighting Fitness Evaluation Module for FANET Cluster Head Selection.

Features:
  - 4 Core Factors:
      1. Residual Energy Ratio (E_res)
      2. Intra-Cluster Distance Score (D_intra)
      3. Link Expiration Time Score (LET_norm)
      4. Relative Mobility Score (M_rel)
  - Dynamic Adaptive Weighting Mechanism:
      Adjusts weights (w_energy, w_dist, w_let, w_mob) online based on real-time
      velocity variance (sigma_v^2) and network energy depletion.
"""

import numpy as np

class QoSFitnessEvaluator:
    """
    Evaluates multi-factor fitness for candidate Cluster Head subsets using dynamic adaptive weighting.
    """
    def __init__(self, base_w_energy: float = 0.25, base_w_dist: float = 0.25,
                 base_w_let: float = 0.25, base_w_mob: float = 0.25):
        self.w_energy = base_w_energy
        self.w_dist = base_w_dist
        self.w_let = base_w_let
        self.w_mob = base_w_mob

    def compute_adaptive_weights(self, feature_matrix: np.ndarray) -> dict[str, float]:
        """
        Dynamically adjusts fitness factor weights based on real-time FANET network dynamics.
        - High velocity variance -> increases w_let and w_mob (prioritizes link stability)
        - Depleted energy -> increases w_energy (prioritizes battery preservation)
        """
        speeds = feature_matrix[:, 3]
        rel_speeds = feature_matrix[:, 7]
        energies = feature_matrix[:, 4]

        vel_variance = float(np.var(speeds) + np.var(rel_speeds))
        avg_energy = float(np.mean(energies))

        # Mobility tension factor (scales with speed variance)
        mobility_factor = 1.0 + min(2.0, vel_variance / 50.0)
        # Energy tension factor (scales as average battery drops)
        energy_factor = 1.0 + (1.0 - avg_energy) * 1.5

        raw_w_energy = 0.25 * energy_factor
        raw_w_dist = 0.25
        raw_w_let = 0.25 * mobility_factor
        raw_w_mob = 0.25 * mobility_factor

        total_weight = raw_w_energy + raw_w_dist + raw_w_let + raw_w_mob

        self.w_energy = float(raw_w_energy / total_weight)
        self.w_dist = float(raw_w_dist / total_weight)
        self.w_let = float(raw_w_let / total_weight)
        self.w_mob = float(raw_w_mob / total_weight)

        return {
            "w_energy": self.w_energy,
            "w_dist": self.w_dist,
            "w_let": self.w_let,
            "w_mob": self.w_mob
        }

    def evaluate_node_fitness(self, energy_ratio: float, avg_intra_dist: float,
                              predicted_let: float, rel_speed: float,
                              max_range: float = 300.0) -> float:
        """
        Computes 4-factor adaptive fitness for a single CH node candidate:
          Factor 1 (Energy): Residual energy ratio [0, 1]
          Factor 2 (Intra-cluster Distance): Proximity score 1 / (1 + dist / R)
          Factor 3 (Link Expiration Time): Normalized LET min(1.0, predicted_let / 30.0)
          Factor 4 (Relative Mobility): Mobility stability (1 - rel_speed / 50.0)
        """
        # 1. Residual Energy Ratio
        e_score = np.clip(energy_ratio, 0.0, 1.0)

        # 2. Intra-Cluster Distance Score
        d_score = 1.0 / (1.0 + avg_intra_dist / max_range)

        # 3. Link Expiration Time (LET) Score
        let_score = np.clip(predicted_let / 30.0, 0.0, 1.0)

        # 4. Relative Mobility Score
        mob_score = np.clip(1.0 - (rel_speed / 50.0), 0.0, 1.0)

        # Weighted Sum
        fitness = (
            self.w_energy * e_score +
            self.w_dist * d_score +
            self.w_let * let_score +
            self.w_mob * mob_score
        )
        return float(fitness)

    def evaluate_swarm_particle(self, particle_ch_indices: list[int], feature_matrix: np.ndarray,
                                ml_qos_scores: np.ndarray, dist_matrix: np.ndarray,
                                predicted_lets: np.ndarray = None,
                                tx_powers: np.ndarray = None) -> float:
        """
        Evaluates candidate CH subset solution vector (PSO Particle).
        Applies Dynamic Adaptive Weighting across the 4 core fitness factors.
        """
        if len(particle_ch_indices) == 0:
            return 0.0

        # Update adaptive weights for current network snapshot
        self.compute_adaptive_weights(feature_matrix)

        total_ch_fitness = 0.0
        min_dist_to_ch = np.min(dist_matrix[:, particle_ch_indices], axis=1)

        for ch_idx in particle_ch_indices:
            energy_ratio = float(feature_matrix[ch_idx, 4])
            rel_speed = float(feature_matrix[ch_idx, 7])
            avg_intra_dist = float(np.mean(dist_matrix[ch_idx, :]))
            
            if predicted_lets is not None:
                predicted_let = float(predicted_lets[ch_idx])
            else:
                predicted_let = float(feature_matrix[ch_idx, 9]) if feature_matrix.shape[1] > 9 else 15.0

            node_fit = self.evaluate_node_fitness(
                energy_ratio=energy_ratio,
                avg_intra_dist=avg_intra_dist,
                predicted_let=predicted_let,
                rel_speed=rel_speed
            )
            
            # Incorporate ML QoS prediction bonus
            ml_bonus = 0.15 * float(ml_qos_scores[ch_idx]) if ml_qos_scores is not None else 0.0
            total_ch_fitness += (node_fit + ml_bonus)

        avg_ch_fitness = total_ch_fitness / len(particle_ch_indices)

        # Coverage / Proximity Score across all member nodes
        avg_coverage_dist = float(np.mean(min_dist_to_ch))
        proximity_score = 1.0 / (1.0 + avg_coverage_dist / 300.0)

        total_fitness = 0.70 * avg_ch_fitness + 0.30 * proximity_score
        return float(total_fitness)
