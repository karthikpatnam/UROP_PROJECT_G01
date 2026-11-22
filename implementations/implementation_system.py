"""
implementation_system.py
========================
STAGE 2: ALGORITHMIC IMPLEMENTATIONS & NETWORK RESOURCES
Presenter 2 Focus: 3-Phase Hybrid PSO-ML Pipeline, Dynamic Weighting,
                   APSO Swarm Search, Group Mobility Clustering, and NS-3 Resources.
"""

import sys
from pathlib import Path
import numpy as np

# Ensure root directory is in sys.path
ROOT_DIR = Path(__file__).resolve().parent.parent
if str(ROOT_DIR) not in sys.path:
    sys.path.insert(0, str(ROOT_DIR))

try:
    from .ml_qos_predictor import MLQoSPredictor
    from .fitness_evaluator import QoSFitnessEvaluator
    from .pso_optimizer import PSOClusterHeadOptimizer, Particle
    from .cluster_formation import ClusterFormationEngine
    from .resources.ns3_helper import NS3TraceValidator
except (ImportError, ValueError):
    from implementations.ml_qos_predictor import MLQoSPredictor
    from implementations.fitness_evaluator import QoSFitnessEvaluator
    from implementations.pso_optimizer import PSOClusterHeadOptimizer, Particle
    from implementations.cluster_formation import ClusterFormationEngine
    try:
        from implementations.resources.ns3_helper import NS3TraceValidator
    except ImportError:
        # pyrefly: ignore[missing-import]
        from ns3_helper import NS3TraceValidator # pyright: ignore[reportMissingImports]

class ImplementationSystem:
    """
    Implementation System Orchestrator:
    Executes Phase 1 (ML QoS/LET Prediction), Phase 2 (Adaptive PSO CH Selection),
    Phase 3 (Cluster Formation & Event-Driven Re-Clustering), and provisions NS-3 trace resources.
    """
    def __init__(self, ml_model_type: str = "hybrid_xgboost_svr",
                 pso_particles: int = 30, pso_max_iter: int = 50):
        # Phase 1 Resource: ML Predictor
        self.ml_predictor = MLQoSPredictor(model_type=ml_model_type)
        
        # Phase 2 Resource: Adaptive PSO Hyperparameters
        self.pso_particles = pso_particles
        self.pso_max_iter = pso_max_iter
        
        # Phase 3 Resource: Group Mobility Cluster Formation Engine
        self.cluster_engine = ClusterFormationEngine(alpha1=0.4, alpha2=0.3, alpha3=0.3, beta=0.5)
        
        # Trace Validator Resource
        self.trace_validator = NS3TraceValidator()

    def run_phase1_ml_prediction(self, feature_matrix: np.ndarray) -> tuple[np.ndarray, np.ndarray]:
        """
        PHASE 1: Trains offline ML regressors and predicts online QoS suitability and LET.
        """
        print("\n  [Phase 1] Training & Executing Hybrid XGBoost + SVR Predictor...")
        self.ml_predictor.train_offline()
        predicted_qos, predicted_lets = self.ml_predictor.predict_qos_and_let(feature_matrix)
        return predicted_qos, predicted_lets

    def run_phase2_adaptive_pso(self, num_nodes: int, target_chs: int,
                               feature_matrix: np.ndarray, predicted_qos: np.ndarray,
                               dist_matrix: np.ndarray, predicted_lets: np.ndarray,
                               tx_powers: np.ndarray) -> tuple[list[int], float, dict]:
        """
        PHASE 2: Executes Adaptive Particle Swarm Optimization with Dynamic Adaptive Weighting.
        """
        print(f"\n  [Phase 2] Optimizing Cluster Heads via Adaptive PSO (Swarm={self.pso_particles}, Iter={self.pso_max_iter})...")
        pso = PSOClusterHeadOptimizer(
            num_nodes=num_nodes,
            num_chs=target_chs,
            num_particles=self.pso_particles,
            max_iter=self.pso_max_iter
        )

        best_ch_indices, best_fitness, conv_history = pso.optimize(
            feature_matrix=feature_matrix,
            ml_qos_scores=predicted_qos,
            dist_matrix=dist_matrix,
            predicted_lets=predicted_lets,
            tx_powers=tx_powers
        )

        active_weights = pso.fitness_evaluator.compute_adaptive_weights(feature_matrix)
        return best_ch_indices, best_fitness, active_weights

    def run_phase3_cluster_formation(self, nodes: list, best_ch_indices: list[int],
                                    predicted_qos: np.ndarray) -> dict[int, list[int]]:
        """
        PHASE 3: Forms clusters using 3D group mobility similarity S_ij.
        """
        print("\n  [Phase 3] Associating Member Nodes via 3D Mobility Similarity (S_ij)...")
        ch_fitness_scores = {ch_id: float(predicted_qos[ch_id]) for ch_id in best_ch_indices}
        clusters = self.cluster_engine.form_clusters(nodes, best_ch_indices, ch_fitness_scores)
        return clusters

    def simulate_event_driven_reclustering(self, env, best_ch_indices: list[int],
                                          clusters: dict[int, list[int]], steps: int = 5):
        """
        PHASE 3 Monitor: Simulates dynamic network steps to demonstrate event-driven re-clustering triggers.
        """
        print(f"\n  [Phase 3 Monitor] Running {steps} dynamic mobility steps to monitor Re-Clustering events...")
        trigger_log = []
        for t in range(1, steps + 1):
            env.step_mobility(dt=1.0)
            for ch_id in best_ch_indices:
                env.consume_transmission_energy(ch_id, receiver_distance=150.0, packet_size_bits=50000)

            triggered, reason = self.cluster_engine.check_reclustering_triggers(env, best_ch_indices, clusters)
            trigger_log.append((t, triggered, reason))
            status_tag = "[RE-CLUSTER TRIGGERED]" if triggered else "[STABLE]"
            print(f"    - Step {t:2d}s: {status_tag:<22} -> {reason}")
        return trigger_log

    def generate_ns3_trace_resource(self, env, trace_file: str = "fanet_ns3_simulation.trace", duration: int = 15) -> dict:
        """
        RESOURCES: Exports and validates NS-3 / NS-2 compatible 3D mobility trace file.
        """
        print(f"\n  [Resource] Exporting NS-3 3D Mobility Trace ({duration}s)...")
        env.export_ns3_trace(trace_file, duration_sec=duration)
        validator = NS3TraceValidator(trace_file)
        val_result = validator.validate()
        return val_result

    def print_implementation_summary(self, ch_indices: list[int], best_fitness: float,
                                     active_weights: dict, clusters: dict, trace_val: dict):
        """Displays a clean console breakdown of implementations and resources."""
        print("\n" + "=" * 80)
        print("  STAGE 2: IMPLEMENTATIONS & RESOURCES SUMMARY (PRESENTER 2)")
        print("=" * 80)
        print(f"  [Elected Cluster Heads] IDs: {ch_indices}")
        print(f"  [APSO Best Fitness] Score: {best_fitness:.4f}")
        print("  [Dynamic Weights (Adapted to Velocity Variance)]:")
        for k, v in active_weights.items():
            print(f"    - {k:<10}: {v:.3f}")
        print("  [Formed Clusters (S_ij Group Mobility)]:")
        for ch, members in clusters.items():
            print(f"    - CH #{ch}: {len(members)} nodes -> {members}")
        print("  [NS-3 Integration Resource]:")
        print(f"    - Trace File: {trace_val.get('file')} (Valid: {trace_val.get('valid')}, Lines: {trace_val.get('total_lines')})")
        print("=" * 80)


if __name__ == "__main__":
    # Test runner for Presenter 2 standalone demonstration
    from inputs.input_system import InputSystem
    
    input_sys = InputSystem()
    inputs = input_sys.prepare_inputs()

    impl_sys = ImplementationSystem()
    pred_qos, pred_lets = impl_sys.run_phase1_ml_prediction(inputs["feature_matrix"])
    best_chs, best_fit, weights = impl_sys.run_phase2_adaptive_pso(
        inputs["num_nodes"], inputs["target_chs"],
        inputs["feature_matrix"], pred_qos, inputs["dist_matrix"],
        pred_lets, inputs["tx_powers"]
    )
    clusters = impl_sys.run_phase3_cluster_formation(inputs["nodes"], best_chs, pred_qos)
    impl_sys.simulate_event_driven_reclustering(inputs["env"], best_chs, clusters, steps=3)
    trace_val = impl_sys.generate_ns3_trace_resource(inputs["env"], duration=10)

    impl_sys.print_implementation_summary(best_chs, best_fit, weights, clusters, trace_val)

