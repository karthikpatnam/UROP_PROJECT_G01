"""
inputs package
==============
Contains all environment modeling, UAV node definitions, 3D Gauss-Markov mobility,
physical/channel layers, and feature extraction for FANET simulation.
"""

from .uav_network import UAVNode, GaussMarkov3DMobility, FANETEnvironment
from .feature_extraction import FeatureExtractor
from .input_system import InputSystem, FANETInputConfig

__all__ = [
    "UAVNode",
    "GaussMarkov3DMobility",
    "FANETEnvironment",
    "FeatureExtractor",
    "InputSystem",
    "FANETInputConfig"
]

