"""
Geometric Network Topology and Link Dynamics Module.

Constructs timestamped geometric connectivity graphs, tracks dynamic neighbor sets,
computes connected components, and quantifies link churn across experimental
communication radii (e.g. 10m, 25m, 50m, 75m, 100m).

LABEL: GEOMETRIC CONNECTIVITY ESTIMATE
(Actual wireless connectivity depends on RF propagation, antenna patterns,
interference, channel fading, and transceiver hardware).
"""

from typing import Dict, List, Set, Tuple, Any, Optional
import numpy as np


class GeometricTopologyTracker:
    """
    Tracks time-dependent geometric network topology and link churn across a sequence
    of UAV position snapshots for a given communication radius R.
    """
    def __init__(self, comm_range_r: float):
        if comm_range_r <= 0:
            raise ValueError(f"Communication radius R must be > 0, got {comm_range_r}")
        self.r = float(comm_range_r)
        self.previous_edges: Optional[Set[Tuple[int, int]]] = None
        self.history: List[Dict[str, Any]] = []

    def evaluate_snapshot(
        self,
        positions: Dict[int, np.ndarray],
        timestamp_str: str,
        time_elapsed_s: float
    ) -> Dict[str, Any]:
        """
        Evaluate geometric connectivity graph at a single timestamp snapshot.
        
        Parameters:
        -----------
        positions : Dict[int, np.ndarray]
            Mapping of node_id -> 3D position [x, y, z] in meters.
        timestamp_str : str
            ISO-8601 UTC timestamp.
        time_elapsed_s : float
            Elapsed seconds from mission start.
            
        Returns:
        --------
        Dict[str, Any]
            Topological metrics including adjacency, edges, degree, connected components,
            isolated nodes, and link churn relative to the preceding snapshot.
        """
        node_ids = sorted(list(positions.keys()))
        n_nodes = len(node_ids)

        edges: Set[Tuple[int, int]] = set()
        neighbors: Dict[int, List[int]] = {nid: [] for nid in node_ids}
        pairwise_distances: Dict[Tuple[int, int], float] = {}

        # 1. Evaluate all pairwise 3D Euclidean distances
        for i_idx, u in enumerate(node_ids):
            for v in node_ids[i_idx + 1:]:
                dist = float(np.linalg.norm(positions[u] - positions[v]))
                pairwise_distances[(u, v)] = dist
                if dist <= self.r:
                    edges.add((u, v))
                    neighbors[u].append(v)
                    neighbors[v].append(u)

        degrees = {nid: len(neighbors[nid]) for nid in node_ids}
        isolated_nodes = [nid for nid, deg in degrees.items() if deg == 0]

        # 2. Connected Components (Breadth-First Search)
        visited = set()
        components = []
        for nid in node_ids:
            if nid not in visited:
                comp = []
                queue = [nid]
                visited.add(nid)
                while queue:
                    curr = queue.pop(0)
                    comp.append(curr)
                    for nbr in neighbors[curr]:
                        if nbr not in visited:
                            visited.add(nbr)
                            queue.append(nbr)
                components.append(sorted(comp))

        # 3. Connectivity Ratio
        max_possible_edges = (n_nodes * (n_nodes - 1)) / 2 if n_nodes > 1 else 1
        connectivity_ratio = len(edges) / max_possible_edges if max_possible_edges > 0 else 0.0

        # 4. Link Churn relative to previous snapshot
        if self.previous_edges is None:
            new_links = len(edges)
            lost_links = 0
            churn = 0
        else:
            appeared = edges - self.previous_edges
            disappeared = self.previous_edges - edges
            new_links = len(appeared)
            lost_links = len(disappeared)
            churn = new_links + lost_links

        self.previous_edges = edges.copy()

        snapshot_metrics = {
            "timestamp": timestamp_str,
            "time_elapsed_s": time_elapsed_s,
            "communication_radius_m": self.r,
            "node_count": n_nodes,
            "edge_count": len(edges),
            "edges": list(edges),
            "degrees": degrees,
            "isolated_node_count": len(isolated_nodes),
            "isolated_nodes": isolated_nodes,
            "connected_components_count": len(components),
            "connected_components": components,
            "connectivity_ratio": connectivity_ratio,
            "link_churn": churn,
            "new_links": new_links,
            "lost_links": lost_links,
            "pairwise_distances_m": {f"{u}-{v}": d for (u, v), d in pairwise_distances.items()},
            "topology_label": "GEOMETRIC CONNECTIVITY ESTIMATE"
        }

        self.history.append(snapshot_metrics)
        return snapshot_metrics

    def compute_aggregate_summary(self) -> Dict[str, Any]:
        """Compute multi-step summary metrics over the entire evaluated trajectory."""
        if not self.history:
            return {}

        edge_counts = [s["edge_count"] for s in self.history]
        churns = [s["link_churn"] for s in self.history[1:]]  # exclude initial step
        conn_ratios = [s["connectivity_ratio"] for s in self.history]
        comp_counts = [s["connected_components_count"] for s in self.history]

        total_churn = sum(churns) if churns else 0
        mean_churn = float(np.mean(churns)) if churns else 0.0

        # Link duration tracking
        # Determine continuous intervals where each link existed
        all_pairs = set()
        for s in self.history:
            for e in s["edges"]:
                all_pairs.add(tuple(e))

        link_durations = []
        for pair in all_pairs:
            active_count = sum(1 for s in self.history if list(pair) in s["edges"] or tuple(pair) in s["edges"])
            dt = self.history[1]["time_elapsed_s"] - self.history[0]["time_elapsed_s"] if len(self.history) > 1 else 0.2
            link_durations.append(active_count * dt)

        return {
            "communication_radius_m": self.r,
            "total_snapshots": len(self.history),
            "total_link_churn": total_churn,
            "mean_link_churn_per_step": mean_churn,
            "mean_connectivity_ratio": float(np.mean(conn_ratios)),
            "fraction_of_time_connected": float(np.mean(np.array(edge_counts) > 0)),
            "mean_connected_components": float(np.mean(comp_counts)),
            "mean_link_duration_s": float(np.mean(link_durations)) if link_durations else 0.0,
            "max_link_duration_s": float(np.max(link_durations)) if link_durations else 0.0,
            "topology_label": "GEOMETRIC CONNECTIVITY ESTIMATE"
        }
