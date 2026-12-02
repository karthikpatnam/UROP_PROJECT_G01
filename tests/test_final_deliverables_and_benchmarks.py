"""
tests/test_final_deliverables_and_benchmarks.py
===============================================
Comprehensive verification test suite for Phase 5 final deliverables,
benchmarks, models, plots, and research reports.
"""

import os
import json
import numpy as np
import pandas as pd
import pytest

from implementations.ml_qos_predictor import MLQoSPredictor
from implementations.fitness_evaluator import QoSFitnessEvaluator
from implementations.pso_optimizer import PSOClusterHeadOptimizer


def test_model_artifacts_exist_and_load():
    """Verify production XGBoost model and scaler exist and load correctly."""
    model_path = os.path.join("models", "xgb_pdr_predictor.json")
    scaler_path = os.path.join("models", "scaler.json")
    metrics_path = os.path.join("outputs", "ml_validation_metrics.json")

    assert os.path.exists(model_path), f"Missing model: {model_path}"
    assert os.path.exists(scaler_path), f"Missing scaler: {scaler_path}"
    assert os.path.exists(metrics_path), f"Missing metrics: {metrics_path}"

    predictor = MLQoSPredictor(model_path=model_path, scaler_path=scaler_path)
    assert predictor.is_trained, "Predictor failed to initialize in trained state."

    # Forward prediction test on 8-feature dummy matrix
    dummy_x = np.array([[0.8, 50.0, 15.0, 8, 20.0, 2.5, 18.0, 0.95]])
    pdr_pred = predictor.predict_pdr(dummy_x)
    assert len(pdr_pred) == 1
    assert 0.0 <= pdr_pred[0] <= 1.0


def test_benchmark_outputs_integrity():
    """Verify benchmark summary CSV and nested JSON contain 9 seeds and 6 algorithms."""
    csv_path = os.path.join("outputs", "benchmark_summary.csv")
    json_path = os.path.join("outputs", "benchmark_results.json")

    assert os.path.exists(csv_path), f"Missing CSV: {csv_path}"
    assert os.path.exists(json_path), f"Missing JSON: {json_path}"

    df = pd.read_csv(csv_path)
    assert len(df) == 54, f"Expected 54 rows (9 seeds x 6 algos), got {len(df)}"

    expected_seeds = {1002, 1003, 1004, 1005, 1006, 1007, 1008, 1009, 1010}
    expected_algos = {"Random", "HEC", "MOBIC", "Standard_PSO", "Pure_ML", "Hybrid_PSO_ML"}

    assert set(df["seed"].unique()) == expected_seeds
    assert set(df["algorithm"].unique()) == expected_algos

    # Assert metric ranges are physically plausible
    assert (df["pdr_pct"] >= 90.0).all() and (df["pdr_pct"] <= 100.0).all()
    assert (df["delay_ms"] >= 1.0).all() and (df["delay_ms"] <= 10.0).all()
    assert (df["mean_ch_duration_s"] >= 1.0).all()


def test_statistical_analysis_results():
    """Verify statistical analysis JSON contains exact Wilcoxon tests."""
    stat_path = os.path.join("outputs", "statistical_analysis_results.json")
    assert os.path.exists(stat_path), f"Missing stats: {stat_path}"

    with open(stat_path, "r", encoding="utf-8") as f:
        data = json.load(f)

    assert data["sample_size_n"] == 9
    assert len(data["evaluation_seeds"]) == 9
    assert "exact_wilcoxon_signed_rank_tests" in data

    w_tests = data["exact_wilcoxon_signed_rank_tests"]
    assert "Random" in w_tests
    assert "HEC" in w_tests
    assert "MOBIC" in w_tests
    assert "Standard_PSO" in w_tests
    assert "Pure_ML" in w_tests

    # Hybrid PSO-ML significantly outperforms Random on PDR
    assert w_tests["Random"]["pdr_pct"]["statistically_significant_alpha_005"] is True
    assert w_tests["Random"]["pdr_pct"]["p_value_exact"] < 0.05


def test_all_publication_plots_exist_and_non_empty():
    """Verify all 6 publication figures exist and are non-empty."""
    expected_plots = [
        "outputs/plots/plot1_pdr_comparison.png",
        "outputs/plots/plot2_latency_comparison.png",
        "outputs/plots/plot3_throughput_comparison.png",
        "outputs/plots/plot4_cluster_stability.png",
        "outputs/plots/plot5_pso_convergence.png",
        "outputs/plots/plot6_ml_predicted_vs_actual.png"
    ]
    for p in expected_plots:
        assert os.path.exists(p), f"Missing plot: {p}"
        assert os.path.getsize(p) > 10000, f"Plot file unusually small ({os.path.getsize(p)} bytes): {p}"


def test_final_research_reports_exist():
    """Verify all 3 final research documents exist and contain required content."""
    r1 = os.path.join("research", "FINAL_UROP_PROJECT_REPORT.md")
    r2 = os.path.join("research", "FINAL_RESULTS_SUMMARY.md")
    r3 = os.path.join("research", "FINAL_LIMITATIONS_AND_REPRODUCIBILITY.md")

    for doc in [r1, r2, r3]:
        assert os.path.exists(doc), f"Missing report: {doc}"
        assert os.path.getsize(doc) > 1000, f"Report too short: {doc}"

    with open(r1, "r", encoding="utf-8") as f:
        content = f.read()

    # Check that required sections exist in the 23-section master report
    for sec_num in range(1, 24):
        assert f"## {sec_num}." in content, f"Missing Section {sec_num} in FINAL_UROP_PROJECT_REPORT.md"


def test_pso_optimizer_execution_and_constraints():
    """Verify that PSOClusterHeadOptimizer returns valid, constrained CH sets."""
    opt = PSOClusterHeadOptimizer(num_nodes=20, num_chs=4, seed=42)
    feat = np.ones((20, 8))
    feat[:, 0] = 0.85
    dist = np.full((20, 20), 120.0)
    np.fill_diagonal(dist, 0.0)
    pdr_scores = np.full(20, 0.99)

    chs, fitness, conv = opt.optimize(feat, dist, ml_qos_scores=pdr_scores, mode="hybrid_pso_ml")

    assert len(chs) == 4
    assert len(set(chs)) == 4
    assert all(0 <= ch < 20 for ch in chs)
    assert fitness > 0.0
    assert len(conv) == 50
