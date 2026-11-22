"""
input_system.py
===============
STAGE 1: INPUT SYSTEM & 3D FANET ENVIRONMENT MODELING
Presenter 1 Focus: Network Initialization, 3D Gauss-Markov Mobility,
                   Physical/Radio Channel Parameters, and 10D Feature Extraction.
"""

import sys
from pathlib import Path
from dataclasses import dataclass
import numpy as np

# Ensure root directory is in sys.path
ROOT_DIR = Path(__file__).resolve().parent.parent
if str(ROOT_DIR) not in sys.path:
    sys.path.insert(0, str(ROOT_DIR))

try:
    from .uav_network import UAVNode, GaussMarkov3DMobility, FANETEnvironment
    from .feature_extraction import FeatureExtractor
except (ImportError, ValueError):
    from inputs.uav_network import UAVNode, GaussMarkov3DMobility, FANETEnvironment
    from inputs.feature_extraction import FeatureExtractor

@dataclass
class FANETInputConfig:
    """
    Centralized configuration holding all simulation and physical layer inputs.
    """
    # 3D Spatial Domain Inputs
    num_nodes: int = 50
    area_size: float = 1000.0        # 1000m x 1000m ground area
    max_altitude: float = 300.0      # 30m to 300m flight envelope
    target_ch_ratio: float = 0.10    # 10% Cluster Head ratio

    # 3D Gauss-Markov Mobility Inputs
    mobility_alpha: float = 0.75     # Memory parameter [0, 1]
    mean_speed: float = 25.0         # Average UAV flight speed (m/s)
    speed_std: float = 5.0           # Velocity standard deviation
    bounds_margin: float = 50.0      # Boundary reflection margin (m)

    # Wireless Radio & Channel Inputs
    carrier_freq_ghz: float = 2.4    # Carrier frequency (GHz)
    bandwidth_mhz: float = 1.0       # Wireless channel bandwidth (MHz)
    baseline_tx_power_dbm: float = 21.0 # Base transmission power (dBm)
    baseline_tx_range: float = 300.0 # Base transmission range (m)

    # First-Order Radio Energy Model Inputs
    initial_energy_joules: float = 100.0 # Initial battery capacity (J)
    elec_energy_per_bit: float = 50e-9   # Circuit electronics drain (50 nJ/bit)
    fs_energy_per_bit: float = 10e-12    # Free-space amplifier (10 pJ/bit/m^2)
    mp_energy_per_bit: float = 0.0013e-12# Multipath amplifier (0.0013 pJ/bit/m^4)

    @property
    def target_num_chs(self) -> int:
        return max(1, int(self.num_nodes * self.target_ch_ratio))


class InputSystem:
    """
    Input System Orchestrator:
    Builds the 3D environment, initializes UAV nodes, runs warm-up mobility,
    and extracts the initial 10-dimensional feature matrix.
    """
    def __init__(self, config: FANETInputConfig = None):
        self.config = config or FANETInputConfig()
        self.env = FANETEnvironment(
            num_nodes=self.config.num_nodes,
            area_size=self.config.area_size,
            max_altitude=self.config.max_altitude,
            tx_power_dbm=self.config.baseline_tx_power_dbm,
            carrier_freq_ghz=self.config.carrier_freq_ghz,
            bandwidth_mhz=self.config.bandwidth_mhz
        )
        self.feature_extractor = FeatureExtractor(self.env)

    def prepare_inputs(self, warmup_steps: int = 5) -> dict:
        """
        Executes mobility warm-up steps and returns structured input matrices.
        """
        for _ in range(warmup_steps):
            self.env.step_mobility(dt=1.0)

        feature_matrix = self.feature_extractor.extract_node_features()
        dist_matrix = self.env.compute_distance_matrix()
        let_matrix = self.env.compute_let_matrix()
        tx_powers = np.array([node.tx_power_dbm for node in self.env.nodes])

        return {
            "config": self.config,
            "env": self.env,
            "nodes": self.env.nodes,
            "num_nodes": self.config.num_nodes,
            "target_chs": self.config.target_num_chs,
            "feature_matrix": feature_matrix,
            "dist_matrix": dist_matrix,
            "let_matrix": let_matrix,
            "tx_powers": tx_powers,
            "feature_names": FeatureExtractor.get_feature_names()
        }

    def print_input_summary(self, inputs: dict):
        """Displays a clean console breakdown of system inputs for presentation."""
        print("=" * 80)
        print("  STAGE 1: INPUT SYSTEM SUMMARY (PRESENTER 1)")
        print("=" * 80)
        cfg = inputs["config"]
        print(f"  [Domain] Area: {cfg.area_size}m x {cfg.area_size}m x {cfg.max_altitude}m")
        print(f"  [Swarm] Total UAV Nodes: {cfg.num_nodes} | Target CHs: {inputs['target_chs']} ({cfg.target_ch_ratio*100:.0f}%)")
        print(f"  [Mobility] Gauss-Markov 3D (alpha={cfg.mobility_alpha}, mean_speed={cfg.mean_speed} m/s)")
        print(f"  [Radio] Carrier: {cfg.carrier_freq_ghz} GHz | Bandwidth: {cfg.bandwidth_mhz} MHz | Base Tx: {cfg.baseline_tx_power_dbm} dBm")
        print(f"  [Feature Matrix] Shape: {inputs['feature_matrix'].shape} (10 Features per UAV)")
        print("\n  Sample Extracted Node Input (UAV Node #0):")
        feat_names = inputs["feature_names"]
        sample_feats = inputs["feature_matrix"][0]
        for name, val in zip(feat_names, sample_feats):
            print(f"    - {name:<20}: {val:.3f}")
        print("=" * 80)


if __name__ == "__main__":
    # Test runner for Presenter 1 standalone demonstration
    input_sys = InputSystem()
    inputs = input_sys.prepare_inputs()
    input_sys.print_input_summary(inputs)

