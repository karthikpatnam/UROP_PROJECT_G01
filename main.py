"""
main.py
=======
Unified Execution Orchestrator for UROP Research Project:
An Efficient QoS-Aware Hybrid PSO–ML Framework for Adaptive Cluster Head Selection in FANETs.

Designed for a 3-Presenter Team Structure across 3 Organized Folders:
  STAGE 1: inputs/           (Presenter 1: Environment, 3D Gauss-Markov Mobility, 10D Features)
  STAGE 2: implementations/  (Presenter 2: ML QoS/LET Predictor, Adaptive PSO, Clustering, NS-3)
  STAGE 3: outputs/          (Presenter 3: Benchmarks vs. Papers 1-5, Publication Figures, Tables)
"""

import time
from inputs.input_system import InputSystem, FANETInputConfig
from implementations.implementation_system import ImplementationSystem
from outputs.output_system import OutputSystem

def main():
    print("=" * 90)
    print("  UROP PROJECT PRESENTATION: HYBRID PSO-ML FRAMEWORK FOR ADAPTIVE CH SELECTION IN FANETS")
    print("  Organized Architecture: [1] inputs/  -->  [2] implementations/  -->  [3] outputs/")
    print("=" * 90)
    total_start = time.time()

    # ===================================================================
    # STAGE 1: INPUT SYSTEM (PRESENTER 1)
    # ===================================================================
    print("\n>>> STAGE 1: INPUT SYSTEM & 3D FANET MODELING (PRESENTER 1)")
    config = FANETInputConfig(num_nodes=50, area_size=1000.0, max_altitude=300.0)
    input_sys = InputSystem(config=config)
    inputs = input_sys.prepare_inputs(warmup_steps=5)
    input_sys.print_input_summary(inputs)

    # ===================================================================
    # STAGE 2: IMPLEMENTATIONS & RESOURCES (PRESENTER 2)
    # ===================================================================
    print("\n>>> STAGE 2: ALGORITHMIC IMPLEMENTATIONS & RESOURCES (PRESENTER 2)")
    impl_sys = ImplementationSystem(ml_model_type="hybrid_xgboost_svr", pso_particles=30, pso_max_iter=50)

    # Phase 1: Machine Learning QoS and LET Prediction
    pred_qos, pred_lets = impl_sys.run_phase1_ml_prediction(inputs["feature_matrix"])

    # Phase 2: Dynamic Adaptive Weighting & Adaptive PSO Swarm Optimization
    best_chs, best_fitness, active_weights = impl_sys.run_phase2_adaptive_pso(
        num_nodes=inputs["num_nodes"],
        target_chs=inputs["target_chs"],
        feature_matrix=inputs["feature_matrix"],
        predicted_qos=pred_qos,
        dist_matrix=inputs["dist_matrix"],
        predicted_lets=pred_lets,
        tx_powers=inputs["tx_powers"]
    )

    # Phase 3: Group Mobility Similarity Cluster Formation
    clusters = impl_sys.run_phase3_cluster_formation(inputs["nodes"], best_chs, pred_qos)

    # Phase 3 Monitor: Event-Driven Dynamic Re-Clustering Verification
    impl_sys.simulate_event_driven_reclustering(inputs["env"], best_chs, clusters, steps=5)

    # Resources: NS-3 3D Mobility Trace Export
    trace_val = impl_sys.generate_ns3_trace_resource(inputs["env"], trace_file="outputs/traces/fanet_ns3_simulation.trace", duration=15)

    # Stage 2 Summary
    impl_sys.print_implementation_summary(best_chs, best_fitness, active_weights, clusters, trace_val)

    # ===================================================================
    # STAGE 3: OUTPUT SYSTEM & PERFORMANCE BENCHMARKS (PRESENTER 3)
    # ===================================================================
    print("\n>>> STAGE 3: OUTPUT SYSTEM & BENCHMARK EVALUATIONS (PRESENTER 3)")
    output_sys = OutputSystem(output_dir="outputs/plots")
    
    # Run full comparative benchmark experiments (50 to 1000 UAV nodes)
    results = output_sys.generate_benchmark_results(node_counts=[50, 100, 200, 400, 600, 800, 1000])
    
    # Display quantitative comparison table
    output_sys.print_comparison_table()
    
    # List generated plot artifacts
    output_sys.print_generated_artifacts_summary()

    elapsed = time.time() - total_start
    print("\n" + "=" * 90)
    print(f"  [COMPLETED] Entire 3-Stage Pipeline Executed Successfully in {elapsed:.2f} seconds.")
    print("=" * 90)

if __name__ == "__main__":
    main()
