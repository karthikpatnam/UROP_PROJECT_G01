"""
feature_extraction.py
=====================
Feature Extraction Module for FANET Nodes.

Extracts multi-dimensional topological, mobility, energy, and link quality 
feature vectors for each UAV node to feed into the ML QoS Prediction engine.
"""

import numpy as np

try:
    from .uav_network import FANETEnvironment, UAVNode
except (ImportError, ValueError):
    from uav_network import FANETEnvironment, UAVNode

class FeatureExtractor:
    """
    Extracts high-dimensional features per node from the FANETEnvironment.
    """
    def __init__(self, env: FANETEnvironment):
        self.env = env

    def extract_node_features(self) -> np.ndarray:
        """
        Returns feature matrix F of shape (N, num_features).
        Feature Column Index:
          0: x position (normalized)
          1: y position (normalized)
          2: z position (normalized)
          3: speed magnitude (m/s)
          4: residual energy ratio (0.0 to 1.0)
          5: node degree (number of neighbors within tx_range)
          6: average neighbor SNR (dB)
          7: relative speed / mobility level wrt neighbors
          8: historical PDR (0.0 to 1.0)
          9: average neighbor LET (s)
        """
        dist_matrix = self.env.compute_distance_matrix()
        num_nodes = len(self.env.nodes)
        features = np.zeros((num_nodes, 10), dtype=float)

        for i, node in enumerate(self.env.nodes):
            # 1-3: Position (normalized by area/altitude bounds)
            norm_x = node.position[0] / self.env.area_size
            norm_y = node.position[1] / self.env.area_size
            norm_z = node.position[2] / self.env.max_altitude
            
            # 4: Speed
            speed = node.speed
            
            # 5: Residual Energy Ratio
            energy_ratio = node.residual_energy_ratio
            
            # Identify 1-hop neighbors within transmission range
            distances_to_others = dist_matrix[i]
            neighbor_indices = np.where((distances_to_others <= node.tx_range) & (distances_to_others > 0))[0]
            node_degree = len(neighbor_indices)
            
            # 7: Average neighbor SNR, Relative Speed, and LET
            if node_degree > 0:
                snrs = [self.env.compute_snr(distances_to_others[j]) for j in neighbor_indices]
                avg_snr = float(np.mean(snrs))
                
                rel_speeds = [np.linalg.norm(node.velocity - self.env.nodes[j].velocity) for j in neighbor_indices]
                avg_rel_speed = float(np.mean(rel_speeds))

                lets = [self.env.compute_3d_kinematic_let(node, self.env.nodes[j]) for j in neighbor_indices]
                avg_let = float(np.mean(lets))
            else:
                avg_snr = 0.0
                avg_rel_speed = 0.0
                avg_let = 0.0

            # Historical PDR
            hist_pdr = node.historical_pdr

            features[i] = [
                norm_x, norm_y, norm_z,
                speed, energy_ratio,
                node_degree, avg_snr,
                avg_rel_speed, hist_pdr,
                avg_let
            ]

        return features

    @staticmethod
    def get_feature_names() -> list[str]:
        return [
            "Norm_X", "Norm_Y", "Norm_Z",
            "Speed", "Residual_Energy_Ratio",
            "Node_Degree", "Avg_Neighbor_SNR",
            "Relative_Speed", "Historical_PDR",
            "Avg_Neighbor_LET"
        ]

