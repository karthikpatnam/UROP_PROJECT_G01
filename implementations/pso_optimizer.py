"""
pso_optimizer.py
================
Adaptive Particle Swarm Optimization (APSO) Module for Cluster Head Selection.

Implements the two-stage optimization architecture from PHASE4_1_PSO_FORMULATION_FINAL.md:
  Stage 1: Pre-PSO Deterministic Feasibility Pruning (E_res >= 0.20, degree >= 1).
  Stage 2: Continuous Swarm Search with Dynamic Inertia w(t): 0.9 -> 0.4 and
           Acceleration Coefficients c1(t): 2.0 -> 0.5, c2(t): 0.5 -> 2.0.
  Modes Supported:
    - "hybrid_pso_ml": Proposed Scheme (ML PDR + Citardauq LET + Energy + Capacity).
    - "standard_pso": Ablation Scheme (Spatial Proximity + Citardauq LET + Energy + Capacity; Zero ML).
"""

from typing import List, Tuple, Dict, Any, Optional
import numpy as np

try:
    from .fitness_evaluator import QoSFitnessEvaluator
except (ImportError, ValueError):
    from implementations.fitness_evaluator import QoSFitnessEvaluator


class Particle:
    """
    Candidate solution vector in the PSO swarm.
    Positions represent continuous selection priority over the eligible candidate node pool.
    """
    def __init__(self, eligible_nodes: List[int], target_num_chs: int, rng: np.random.RandomState):
        self.eligible_nodes = eligible_nodes
        self.target_num_chs = min(target_num_chs, len(eligible_nodes))
        self.dim = len(eligible_nodes)
        self.position = rng.uniform(0.0, 1.0, size=self.dim)
        self.velocity = rng.uniform(-0.1, 0.1, size=self.dim)
        self.pbest_position = np.copy(self.position)
        self.pbest_fitness = float("-inf")
        self.current_fitness = float("-inf")

    def get_selected_ch_indices(self) -> List[int]:
        """Returns the top target_num_chs node IDs from eligible_nodes corresponding to highest position values."""
        if self.dim <= self.target_num_chs:
            return list(self.eligible_nodes)
        top_slots = np.argsort(self.position)[-self.target_num_chs:]
        return [self.eligible_nodes[idx] for idx in top_slots]


class PSOClusterHeadOptimizer:
    """
    Adaptive Particle Swarm Optimization (APSO) Engine for FANET Cluster Head Selection.
    """
    def __init__(self, num_nodes: int = 20, num_chs: int = 4, num_particles: int = 30,
                 max_iter: int = 50, w_max: float = 0.9, w_min: float = 0.4,
                 c1_max: float = 2.0, c1_min: float = 0.5,
                 c2_max: float = 2.0, c2_min: float = 0.5,
                 seed: int = 42):
        self.num_nodes = num_nodes
        self.num_chs = num_chs
        self.num_particles = num_particles
        self.max_iter = max_iter
        self.w_max = w_max
        self.w_min = w_min
        self.c1_max = c1_max
        self.c1_min = c1_min
        self.c2_max = c2_max
        self.c2_min = c2_min
        self.seed = seed
        self.fitness_evaluator = QoSFitnessEvaluator()

    def compute_swarm_diversity(self, particles: List[Particle]) -> float:
        """Computes swarm diversity metric based on average distance from swarm centroid."""
        if not particles:
            return 0.0
        positions = np.array([p.position for p in particles])
        centroid = np.mean(positions, axis=0)
        diversity = np.mean(np.linalg.norm(positions - centroid, axis=1))
        return float(diversity)

    def optimize(self, feature_matrix: np.ndarray, dist_matrix: np.ndarray,
                 ml_qos_scores: Optional[np.ndarray] = None,
                 pairwise_let_matrix: Optional[np.ndarray] = None,
                 mode: str = "hybrid_pso_ml",
                 predicted_lets: Optional[np.ndarray] = None,
                 tx_powers: Optional[np.ndarray] = None) -> Tuple[List[int], float, List[float]]:
        """
        Executes Adaptive PSO optimization to determine the optimal Cluster Head subset.

        Parameters:
          feature_matrix: Node feature matrix.
          dist_matrix: (N, N) pairwise distance matrix in meters.
          ml_qos_scores: Predicted PDR vector for nodes (used in hybrid_pso_ml).
          pairwise_let_matrix: (N, N) pairwise Citardauq LET matrix.
          mode: "hybrid_pso_ml" (default) or "standard_pso" (ablation).

        Returns:
          (best_ch_indices, best_fitness, convergence_history)
        """
        rng = np.random.RandomState(self.seed)

        # Stage 1: Deterministic Feasibility Pre-Filtering
        eligible_nodes = self.fitness_evaluator.pre_filter_eligible_nodes(feature_matrix, dist_matrix)
        if len(eligible_nodes) < self.num_chs:
            # Fallback if too few pass filter: take all available or top by energy
            eligible_nodes = list(range(self.num_nodes))

        # Initialize Swarm
        particles = [
            Particle(eligible_nodes, self.num_chs, rng)
            for _ in range(self.num_particles)
        ]

        gbest_position = None
        gbest_fitness = float("-inf")
        gbest_ch_indices = []
        convergence_history = []

        for iteration in range(self.max_iter):
            progress = iteration / float(self.max_iter) if self.max_iter > 1 else 1.0
            w_current = self.w_max - (self.w_max - self.w_min) * progress
            c1_current = self.c1_max - (self.c1_max - self.c1_min) * progress
            c2_current = self.c2_min + (self.c2_max - self.c2_min) * progress

            # Swarm Diversity Check (Premature Convergence Protection)
            diversity = self.compute_swarm_diversity(particles)
            if diversity < 0.05:
                w_current = min(0.90, w_current + 0.25)

            for p in particles:
                ch_indices = p.get_selected_ch_indices()

                # Stage 2: Multi-Objective Evaluation
                if mode == "hybrid_pso_ml":
                    # If ml_qos_scores is None, compute default
                    pdr_scores = ml_qos_scores if ml_qos_scores is not None else np.full(self.num_nodes, 0.90)
                    fitness = self.fitness_evaluator.evaluate_hybrid_pso_solution(
                        ch_indices=ch_indices,
                        feature_matrix=feature_matrix,
                        dist_matrix=dist_matrix,
                        ml_pdr_scores=pdr_scores,
                        pairwise_let_matrix=pairwise_let_matrix
                    )
                else:  # "standard_pso"
                    fitness = self.fitness_evaluator.evaluate_standard_pso_solution(
                        ch_indices=ch_indices,
                        feature_matrix=feature_matrix,
                        dist_matrix=dist_matrix,
                        pairwise_let_matrix=pairwise_let_matrix
                    )

                p.current_fitness = fitness

                # Update Personal Best (pbest)
                if fitness > p.pbest_fitness:
                    p.pbest_fitness = fitness
                    p.pbest_position = np.copy(p.position)

                # Update Global Best (gbest)
                if fitness > gbest_fitness:
                    gbest_fitness = fitness
                    gbest_position = np.copy(p.position)
                    gbest_ch_indices = list(ch_indices)

            convergence_history.append(float(gbest_fitness) if gbest_fitness != float("-inf") else 0.0)

            # Update Particle Velocities and Positions
            for p in particles:
                if gbest_position is not None:
                    r1 = rng.uniform(0.0, 1.0, size=p.dim)
                    r2 = rng.uniform(0.0, 1.0, size=p.dim)
                    cog = c1_current * r1 * (p.pbest_position - p.position)
                    soc = c2_current * r2 * (gbest_position - p.position)
                    p.velocity = w_current * p.velocity + cog + soc
                    p.velocity = np.clip(p.velocity, -0.2, 0.2)
                    p.position = np.clip(p.position + p.velocity, 0.0, 1.0)
                else:
                    p.position = rng.uniform(0.0, 1.0, size=p.dim)

        if not gbest_ch_indices or gbest_fitness == float("-inf"):
            # Fallback if no particle found 100% coverage: greedy fallback
            gbest_ch_indices = eligible_nodes[:self.num_chs]
            gbest_fitness = 0.50

        return gbest_ch_indices, float(gbest_fitness), convergence_history
