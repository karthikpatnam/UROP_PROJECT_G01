"""
outputs package
===============
Contains all performance evaluation, literature benchmarking vs Papers 1-5,
publication plots generation, and quantitative results reporting.
"""

from .performance_evaluation import PerformanceEvaluator
from .output_system import OutputSystem

__all__ = ["PerformanceEvaluator", "OutputSystem"]

