"""
cluster_formation.py
====================
Group Mobility Similarity & Phase 3 Event-Driven Re-Clustering Module.

Associates Cluster Member (CM) nodes with elected Cluster Heads (CHs)
based on 3D spatial closeness, velocity magnitude similarity, and directional cosine alignment.
Monitors network state to trigger dynamic re-clustering ONLY when necessary.
"""

import numpy as np
# pyrefly: ignore[missing-import]
from uav_network import UAVNode, FANETEnvironment

class ClusterFormationEngine:
    """
    Formulates clusters using 3D Weighted Group Mobility Similarity Score (S_ij)
    and manages Phase 3 dynamic event-driven re-clustering triggers.
    """
    def __init__(self, alpha1: float = 0.4, alpha2: float = 0.3, alpha3: float = 0.3, beta: float = 0.5):
        self.a1 = alpha1
        self.a2 = alpha2
        self.a3 = alpha3
        self.beta = beta

    def compute_similarity_score(self, node_i: UAVNode, node_j: UAVNode) -> float:
        """
        Computes 3D group mobility similarity S_ij between node i and candidate CH node j.
        """
        # 1. Spatial Proximity
        dist = np.linalg.norm(node_j.position - node_i.position)
        spatial_score = 1.0 / (1.0 + dist / 100.0)

        # 2. Speed Magnitude Similarity
        speed_i = node_i.speed
        speed_j = node_j.speed
        max_speed = max(speed_i, speed_j, 1e-5)
        speed_score = 1.0 - (abs(speed_i - speed_j) / max_speed)

        # 3. Directional Alignment (Cosine Similarity of 3D Velocity vectors)
        vel_i = node_i.velocity
        vel_j = node_j.velocity
        norm_i = np.linalg.norm(vel_i) + 1e-5
        norm_j = np.linalg.norm(vel_j) + 1e-5
        cosine_sim = np.dot(vel_i, vel_j) / (norm_i * norm_j)
        dir_score = (cosine_sim + 1.0) / 2.0  # Normalized to [0, 1]

        # Overall Similarity Score S_ij
        S_ij = self.a1 * spatial_score + self.a2 * speed_score + self.a3 * dir_score
        return float(S_ij)

    def form_clusters(self, nodes: list[UAVNode], ch_indices: list[int], 
                      ch_fitness_scores: dict[int, float]) -> dict[int, list[int]]:
        """
        Assigns each non-CH member node to optimal Cluster Head based on combined S_ij and CH fitness.
        Returns dictionary mapping ch_id -> list of assigned member node_ids.
        """
        clusters = {ch_id: [] for ch_id in ch_indices}

        for node in nodes:
            if node.node_id in ch_indices:
                node.role = "CH"
                node.cluster_id = node.node_id
                clusters[node.node_id].append(node.node_id)
            else:
                node.role = "CM"
                best_ch = -1
                best_score = -1.0

                for ch_id in ch_indices:
                    ch_node = nodes[ch_id]
                    S_ij = self.compute_similarity_score(node, ch_node)
                    w_j = ch_fitness_scores.get(ch_id, 0.5)

                    combined_score = self.beta * S_ij + (1.0 - self.beta) * w_j

                    if combined_score > best_score:
                        best_score = combined_score
                        best_ch = ch_id

                if best_ch != -1:
                    node.cluster_id = best_ch
                    clusters[best_ch].append(node.node_id)
                else:
                    node.role = "UNASSIGNED"
                    node.cluster_id = -1

        return clusters

    def check_reclustering_triggers(self, env: FANETEnvironment, ch_indices: list[int],
                                    clusters: dict[int, list[int]],
                                    min_energy_threshold: float = 0.20,
                                    min_let_threshold: float = 3.0,
                                    max_rel_speed_threshold: float = 25.0) -> tuple[bool, str]:
        """
        Phase 3 Dynamic Re-Clustering Monitor.
        Re-clustering is triggered ONLY when:
          1. CH Residual Battery drops below 20%
          2. Predicted Link Expiration Time (LET) between CH and member drops below 3.0s
          3. Relative speed deviation exceeds 25 m/s
          4. More than 30% of cluster members drift beyond transmission range R
        """
        for ch_id in ch_indices:
            ch_node = env.nodes[ch_id]
            members = clusters.get(ch_id, [])

            # Trigger 1: Low CH Energy
            if ch_node.residual_energy_ratio < min_energy_threshold:
                return True, f"CH #{ch_id} Battery Critical ({ch_node.residual_energy_ratio*100:.1f}% < 20%)"

            out_of_range_count = 0
            for m_id in members:
                if m_id == ch_id:
                    continue
                m_node = env.nodes[m_id]
                dist = np.linalg.norm(m_node.position - ch_node.position)
                rel_speed = np.linalg.norm(m_node.velocity - ch_node.velocity)
                let = env.compute_3d_kinematic_let(ch_node, m_node)

                # Trigger 2: Short Predicted LET
                if let < min_let_threshold and dist > 50.0:
                    return True, f"Link Break Predicted between CH #{ch_id} & CM #{m_id} (LET={let:.1f}s < 3.0s)"

                # Trigger 3: Excessive Relative Mobility
                if rel_speed > max_rel_speed_threshold:
                    return True, f"Excessive Relative Speed between CH #{ch_id} & CM #{m_id} ({rel_speed:.1f}m/s > 25m/s)"

                if dist > ch_node.tx_range:
                    out_of_range_count += 1

            # Trigger 4: Coverage Loss (> 30% member disconnect)
            if len(members) > 1 and (out_of_range_count / float(len(members) - 1)) > 0.30:
                return True, f"Coverage Loss in Cluster #{ch_id} ({out_of_range_count}/{len(members)-1} CMs out of range)"

        return False, "Network Topology Stable (No Re-Clustering Required)"
