"""
pso_optimizer.py
================
Adaptive Particle Swarm Optimization (APSO) Module for Cluster Head Selection.

Features:
  - Dynamic Inertia Weight Decay w(t) from 0.9 to 0.4.
  - Swarm Diversity Monitoring & Adaptive Inertia Clamping (escapes local optima).
  - Dynamic Acceleration Coefficients: c1(t) (2.0 -> 0.5) & c2(t) (0.5 -> 2.0).
  - Multi-Factor Fitness Evaluation (Energy, Distance, ML-LET, Relative Speed).
"""

import numpy as np

try:
    from .fitness_evaluator import QoSFitnessEvaluator
except (ImportError, ValueError):
    try:
        from fitness_evaluator import QoSFitnessEvaluator
    except ImportError:
        from implementations.fitness_evaluator import QoSFitnessEvaluator

class Particle:
    """
    Represents a candidate solution in the PSO swarm.
    Position vector represents continuous selection probabilities for each UAV node.
    """
    def __init__(self, num_nodes: int, target_num_chs: int):
        self.num_nodes = num_nodes
        self.target_num_chs = target_num_chs
        self.position = np.random.uniform(0, 1, size=num_nodes)
        self.velocity = np.random.uniform(-0.1, 0.1, size=num_nodes)
        self.pbest_position = np.copy(self.position)
        self.pbest_fitness = -1.0
        self.current_fitness = -1.0

    def get_selected_ch_indices(self) -> list[int]:
        """Returns top target_num_chs node indices with highest position values."""
        top_indices = np.argsort(self.position)[-self.target_num_chs:]
        return list(top_indices)


class PSOClusterHeadOptimizer:
    """
    Adaptive Particle Swarm Optimization (APSO) Engine for FANET Cluster Head Selection.
    """
    def __init__(self, num_nodes: int, num_chs: int = 5, num_particles: int = 30, 
                 max_iter: int = 50, w_max: float = 0.9, w_min: float = 0.4,
                 c1_max: float = 2.0, c1_min: float = 0.5,
                 c2_max: float = 2.0, c2_min: float = 0.5):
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
        self.fitness_evaluator = QoSFitnessEvaluator()

    def compute_swarm_diversity(self, particles: list[Particle]) -> float:
        """
        Computes swarm diversity metric based on average distance of particles from swarm centroid.
        """
        positions = np.array([p.position for p in particles])
        centroid = np.mean(positions, axis=0)
        diversity = np.mean(np.linalg.norm(positions - centroid, axis=1))
        return float(diversity)

    def optimize(self, feature_matrix: np.ndarray, ml_qos_scores: np.ndarray, 
                 dist_matrix: np.ndarray, predicted_lets: np.ndarray = None,
                 tx_powers: np.ndarray = None) -> tuple[list[int], float, list[float]]:
        """
        Runs Adaptive PSO optimization to find the optimal set of Cluster Head indices.
        Returns: (best_ch_indices, best_fitness, convergence_history)
        """
        particles = [Particle(self.num_nodes, self.num_chs) for _ in range(self.num_particles)]
        gbest_position = None
        gbest_fitness = -1.0
        gbest_ch_indices = []
        convergence_history = []

        for iteration in range(self.max_iter):
            # Dynamic parameter calculation (Adaptive PSO)
            progress = iteration / float(self.max_iter)
            w_current = self.w_max - (self.w_max - self.w_min) * progress
            c1_current = self.c1_max - (self.c1_max - self.c1_min) * progress
            c2_current = self.c2_min + (self.c2_max - self.c2_min) * progress

            # Swarm Diversity Check (Premature Convergence Protection)
            diversity = self.compute_swarm_diversity(particles)
            if diversity < 0.05:
                w_current = min(0.9, w_current + 0.25)  # Boost inertia to promote exploration

            for p in particles:
                ch_indices = p.get_selected_ch_indices()
                fitness = self.fitness_evaluator.evaluate_swarm_particle(
                    particle_ch_indices=ch_indices,
                    feature_matrix=feature_matrix,
                    ml_qos_scores=ml_qos_scores,
                    dist_matrix=dist_matrix,
                    predicted_lets=predicted_lets,
                    tx_powers=tx_powers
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
                    gbest_ch_indices = ch_indices

            convergence_history.append(gbest_fitness)

            # Update Particle Velocities and Positions using Adaptive Parameters
            for p in particles:
                r1 = np.random.uniform(0, 1, size=self.num_nodes)
                r2 = np.random.uniform(0, 1, size=self.num_nodes)
                
                cognitive_component = c1_current * r1 * (p.pbest_position - p.position)
                social_component = c2_current * r2 * (gbest_position - p.position)
                
                p.velocity = w_current * p.velocity + cognitive_component + social_component
                p.velocity = np.clip(p.velocity, -0.2, 0.2)
                p.position = np.clip(p.position + p.velocity, 0.0, 1.0)

        return gbest_ch_indices, gbest_fitness, convergence_history

