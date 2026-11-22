"""
implementations package
=======================
Contains all core algorithmic implementations and resources:
  - Phase 1: ML Link Stability & QoS Predictor (Hybrid XGBoost + SVR)
  - Phase 2: Dynamic Adaptive Weighting & Adaptive PSO Swarm Optimization
  - Phase 3: Group Mobility Similarity Cluster Formation & Event-Driven Re-Clustering
  - Resources: NS-3 Simulation Script, Trace Validator, and Integration Guides
"""

from .ml_qos_predictor import MLQoSPredictor
from .fitness_evaluator import QoSFitnessEvaluator
from .pso_optimizer import PSOClusterHeadOptimizer, Particle
from .cluster_formation import ClusterFormationEngine
from .implementation_system import ImplementationSystem

__all__ = [
    "MLQoSPredictor",
    "QoSFitnessEvaluator",
    "PSOClusterHeadOptimizer",
    "Particle",
    "ClusterFormationEngine",
    "ImplementationSystem"
]

