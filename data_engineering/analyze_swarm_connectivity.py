"""
analyze_swarm_connectivity.py
Graph Topology, Connectivity, and Network Partition Analysis for 20-Node Swarm.
Computes neighbor degrees, connected components, and partition duration over time.
"""

import numpy as np
import pandas as pd
import scipy.sparse.csgraph as csgraph
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import os

def analyze_connectivity(csv_path: str, comm_radius: float = 100.0) -> dict:
    df_wide = pd.read_csv(csv_path)
    timestamps = df_wide["timestamp"].values
    num_steps = len(timestamps)
    num_nodes = 20

    # Extract coordinates array of shape (num_steps, num_nodes, 3)
    coords = np.zeros((num_steps, num_nodes, 3))
    for i in range(num_nodes):
        coords[:, i, 0] = df_wide[f"uav{i}_x"].values
        coords[:, i, 1] = df_wide[f"uav{i}_y"].values
        coords[:, i, 2] = df_wide[f"uav{i}_z"].values

    connected_components = np.zeros(num_steps, dtype=int)
    mean_degrees = np.zeros(num_steps)
    min_degrees = np.zeros(num_steps)
    max_degrees = np.zeros(num_steps)
    inter_group_links = np.zeros(num_steps, dtype=int)

    for s in range(num_steps):
        pos_s = coords[s] # (20, 3)
        diff = pos_s[:, np.newaxis, :] - pos_s[np.newaxis, :, :]
        dist_matrix = np.linalg.norm(diff, axis=-1)
        adj_matrix = (dist_matrix <= comm_radius).astype(int)
        np.fill_diagonal(adj_matrix, 0)

        # Connected components
        n_comp, labels = csgraph.connected_components(adj_matrix, directed=False)
        connected_components[s] = n_comp

        degrees = adj_matrix.sum(axis=1)
        mean_degrees[s] = degrees.mean()
        min_degrees[s] = degrees.min()
        max_degrees[s] = degrees.max()

        # Inter-group links between G1 (0-9) and G2 (10-19)
        g1_g2_submatrix = adj_matrix[:10, 10:]
        inter_group_links[s] = g1_g2_submatrix.sum()

    # Partition statistics
    is_partitioned = (connected_components > 1)
    partition_steps = np.sum(is_partitioned)
    partition_fraction = partition_steps / num_steps
    partition_duration_s = partition_steps * 0.1

    # Connected intervals
    results = {
        "comm_radius_m": comm_radius,
        "total_steps": num_steps,
        "duration_s": float(timestamps[-1]),
        "mean_connected_components": float(np.mean(connected_components)),
        "max_connected_components": int(np.max(connected_components)),
        "partition_fraction_pct": float(partition_fraction * 100.0),
        "partition_duration_s": float(partition_duration_s),
        "mean_node_degree": float(np.mean(mean_degrees)),
        "min_observed_degree": int(np.min(min_degrees)),
        "max_observed_degree": int(np.max(max_degrees)),
        "mean_inter_group_links": float(np.mean(inter_group_links)),
        "max_inter_group_links": int(np.max(inter_group_links)),
        "zero_inter_group_link_steps": int(np.sum(inter_group_links == 0)),
        "zero_inter_group_link_duration_s": float(np.sum(inter_group_links == 0) * 0.1)
    }

    # Plot connectivity evolution
    os.makedirs("research/plots", exist_ok=True)
    fig, (ax1, ax2, ax3) = plt.subplots(3, 1, figsize=(12, 10), sharex=True)

    ax1.plot(timestamps, connected_components, color='crimson', linewidth=1.5, label='Connected Components')
    ax1.axhline(1.0, color='black', linestyle='--', alpha=0.5, label='Fully Connected (C=1)')
    ax1.set_ylabel('Component Count')
    ax1.set_title(f'20-Node Swarm Graph Topology & Partition Dynamics (R = {comm_radius}m)')
    ax1.legend(loc='upper right')
    ax1.grid(True, alpha=0.3)

    ax2.plot(timestamps, mean_degrees, color='navy', linewidth=1.2, label='Mean Node Degree')
    ax2.fill_between(timestamps, min_degrees, max_degrees, color='blue', alpha=0.15, label='Degree Range (Min-Max)')
    ax2.set_ylabel('Node Degree')
    ax2.legend(loc='upper right')
    ax2.grid(True, alpha=0.3)

    ax3.plot(timestamps, inter_group_links, color='darkgreen', linewidth=1.2, label='Cross-Swarm Links (G1 <-> G2)')
    ax3.set_ylabel('Active Link Count')
    ax3.set_xlabel('Time (s)')
    ax3.legend(loc='upper right')
    ax3.grid(True, alpha=0.3)

    plt.tight_layout()
    plot_path = f"research/plots/phase5_gate2_connectivity_r{int(comm_radius)}_seed1001.png"
    plt.savefig(plot_path, dpi=200)
    plt.close()
    print(f"Plot saved: {plot_path}")

    return results

if __name__ == "__main__":
    csv_file = "outputs/phase5_gate2_swarm20/mobility_swarm20_seed1001.csv"
    res100 = analyze_connectivity(csv_file, comm_radius=100.0)
    print("\n=== Connectivity Analysis (R = 100m) ===")
    for k, v in res100.items():
        print(f"  {k}: {v}")

    res80 = analyze_connectivity(csv_file, comm_radius=80.0)
    print("\n=== Connectivity Analysis (R = 80m) ===")
    for k, v in res80.items():
        print(f"  {k}: {v}")
