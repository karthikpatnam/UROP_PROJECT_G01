"""
Phase 3 Empirical Experiments: Real AMOVFLY Mobility & Geometric Analysis.

Executes:
1. Geometric analysis across PAIR_01 and PAIR_02.
2. Radius sensitivity sweep across R = [10m, 25m, 50m, 75m, 100m].
3. Feature export for PAIR_01 and PAIR_02.
4. Publication-quality figure generation in research/plots/.
"""

import os
import json
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

from data_engineering.mobility_adapter import RealMobilityAdapter
from data_engineering.geometric_analysis import (
    compute_relative_kinematics,
    compute_geometric_let,
    compute_mobility_similarity
)
from data_engineering.topology import GeometricTopologyTracker
from data_engineering.feature_export import export_real_mobility_features

# Plot style
plt.style.use("seaborn-v0_8-whitegrid" if "seaborn-v0_8-whitegrid" in plt.style.available else "default")
plt.rcParams.update({
    "font.size": 11,
    "axes.labelsize": 12,
    "axes.titlesize": 13,
    "figure.dpi": 300
})


def run_experiments():
    print("=" * 70)
    print("PHASE 3: RUNNING GEOMETRIC FANET EXPERIMENTS ON REAL AMOVFLY PAIRS")
    print("=" * 70)

    output_dir = "research/plots"
    os.makedirs(output_dir, exist_ok=True)
    radii = [10.0, 25.0, 50.0, 75.0, 100.0]

    # Export features for both pairs
    print("Exporting real mobility feature datasets...")
    df_feat1, path1, prov_path = export_real_mobility_features(pair_id="PAIR_01", comm_range_r=50.0)
    df_feat2, path2, _ = export_real_mobility_features(pair_id="PAIR_02", comm_range_r=50.0)
    print(f"  PAIR_01 exported to {path1} ({len(df_feat1)} records)")
    print(f"  PAIR_02 exported to {path2} ({len(df_feat2)} records)")
    print(f"  Provenance metadata written to {prov_path}")

    # Detailed evaluation on PAIR_01
    adapter1 = RealMobilityAdapter(pair_id="PAIR_01")
    t_s = adapter1.time_array

    # 1. Kinematics series
    distances = []
    rel_speeds = []
    radial_velocities = []
    mob_similarities = []

    for idx in range(adapter1.total_steps):
        snap = adapter1.get_snapshot_at_index(idx)
        p0, p1 = snap["positions"][0], snap["positions"][1]
        v0, v1 = snap["velocities"][0], snap["velocities"][1]

        kin = compute_relative_kinematics(p0, v0, p1, v1)
        distances.append(kin["distance_m"])
        rel_speeds.append(kin["rel_speed_mps"])
        radial_velocities.append(kin["radial_velocity_mps"])
        mob_similarities.append(compute_mobility_similarity(p0, v0, p1, v1))

    distances = np.array(distances)
    rel_speeds = np.array(rel_speeds)
    radial_velocities = np.array(radial_velocities)
    mob_similarities = np.array(mob_similarities)

    # 2. Radius sensitivity evaluation
    sensitivity_results = {}
    trackers = {r: GeometricTopologyTracker(comm_range_r=r) for r in radii}
    lets_by_radius = {r: [] for r in radii}
    connected_flags_by_radius = {r: [] for r in radii}

    for idx in range(adapter1.total_steps):
        snap = adapter1.get_snapshot_at_index(idx)
        p0, p1 = snap["positions"][0], snap["positions"][1]
        v0, v1 = snap["velocities"][0], snap["velocities"][1]

        for r in radii:
            # Topology
            topo = trackers[r].evaluate_snapshot(snap["positions"], snap["timestamp"], snap["time_elapsed_s"])
            connected_flags_by_radius[r].append(topo["edge_count"] > 0)

            # LET
            let_res = compute_geometric_let(p0, v0, p1, v1, comm_range_r=r)
            if let_res["is_currently_connected"]:
                lets_by_radius[r].append(let_res["let_seconds"] if let_res["let_seconds"] != float("inf") else 60.0)
            else:
                lets_by_radius[r].append(np.nan)

    for r in radii:
        summary = trackers[r].compute_aggregate_summary()
        valid_lets = [x for x in lets_by_radius[r] if not np.isnan(x)]
        summary["mean_let_s"] = float(np.mean(valid_lets)) if valid_lets else 0.0
        summary["median_let_s"] = float(np.median(valid_lets)) if valid_lets else 0.0
        sensitivity_results[r] = summary

    print("\n--- COMMUNICATION RADIUS SENSITIVITY TABLE (PAIR_01) ---")
    print(f"{'Radius (m)':<12} {'Conn Ratio':<12} {'Conn Time (%)':<15} {'Total Churn':<14} {'Mean LET (s)':<12}")
    for r in radii:
        res = sensitivity_results[r]
        print(f"{r:<12.1f} {res['mean_connectivity_ratio']:<12.3f} {res['fraction_of_time_connected']*100:<15.1f} {res['total_link_churn']:<14} {res['mean_let_s']:<12.2f}")

    # ==============================================================================
    # Plot 1: Distance & Radial Separation Velocity
    # ==============================================================================
    fig, (ax1, ax2) = plt.subplots(2, 1, figsize=(10, 8), sharex=True)

    ax1.plot(t_s, distances, color="#1f77b4", lw=2, label="3D Inter-UAV Distance $d_{12}(t)$")
    ax1.axhline(50.0, color="#d62728", linestyle="--", lw=1.5, label="Nominal Range $R=50$m")
    ax1.axhline(75.0, color="#ff7f0e", linestyle=":", lw=1.5, label="Extended Range $R=75$m")
    ax1.set_ylabel("Distance (m)")
    ax1.set_title("Dataset: AMOVFLY (Real Flight PAIR_01) | 3D Inter-UAV Distance Over Time")
    ax1.legend(loc="upper right", frameon=True)
    ax1.grid(True, linestyle=":", alpha=0.6)

    # Radial Velocity
    ax2.plot(t_s, radial_velocities, color="#2ca02c", lw=1.5, label="Radial Relative Velocity $v_{radial}(t) = \\dot{d}_{12}$")
    ax2.axhline(0.0, color="gray", linestyle="-", alpha=0.7)
    ax2.fill_between(t_s, 0, radial_velocities, where=(radial_velocities > 0), color="#d62728", alpha=0.25, label="Diverging (Separating)")
    ax2.fill_between(t_s, 0, radial_velocities, where=(radial_velocities < 0), color="#1f77b4", alpha=0.25, label="Converging (Approaching)")
    ax2.set_xlabel("Time Elapsed (s)")
    ax2.set_ylabel("Radial Velocity (m/s)")
    ax2.set_title("Line-of-Sight Radial Separation Rate (Diverging > 0, Approaching < 0)")
    ax2.legend(loc="lower right", frameon=True)
    ax2.grid(True, linestyle=":", alpha=0.6)

    plt.tight_layout()
    p1 = os.path.join(output_dir, "phase3_distance_and_radial_velocity.png")
    fig.savefig(p1, dpi=300)
    plt.close(fig)
    print(f"Generated {p1}")

    # ==============================================================================
    # Plot 2: Geometric Link Expiration Time (LET) Over Time
    # ==============================================================================
    fig, ax = plt.subplots(figsize=(10, 5))
    ax.plot(t_s, lets_by_radius[50.0], color="#d62728", lw=1.8, label="Geometric LET ($R=50$m)")
    ax.plot(t_s, lets_by_radius[75.0], color="#ff7f0e", lw=1.8, label="Geometric LET ($R=75$m)")
    ax.plot(t_s, lets_by_radius[100.0], color="#2ca02c", lw=1.8, label="Geometric LET ($R=100$m)")
    ax.set_title("Dataset: AMOVFLY (PAIR_01) | Geometric Link Expiration Time (LET) Evolution")
    ax.set_xlabel("Time Elapsed (s)")
    ax.set_ylabel("Predicted LET (seconds)")
    ax.set_ylim(0, 60)
    ax.legend(loc="upper right", frameon=True)
    ax.grid(True, linestyle=":", alpha=0.6)
    plt.tight_layout()
    p2 = os.path.join(output_dir, "phase3_geometric_let.png")
    fig.savefig(p2, dpi=300)
    plt.close(fig)
    print(f"Generated {p2}")

    # ==============================================================================
    # Plot 3: Link State Binary Heatmap across Radii
    # ==============================================================================
    fig, ax = plt.subplots(figsize=(10, 5))
    for i, r in enumerate(radii):
        state = np.array(connected_flags_by_radius[r], dtype=int)
        ax.plot(t_s, state * 0.8 + i, lw=2, label=f"$R = {int(r)}$m ({sensitivity_results[r]['fraction_of_time_connected']*100:.1f}% connected)")

    ax.set_yticks(range(len(radii)))
    ax.set_yticklabels([f"R={int(r)}m" for r in radii])
    ax.set_xlabel("Time Elapsed (s)")
    ax.set_title("Dataset: AMOVFLY (PAIR_01) | Time-Varying Geometric Link Connectivity (d_{12} <= R)")
    ax.legend(loc="lower right", frameon=True)
    ax.grid(True, linestyle=":", alpha=0.6)
    plt.tight_layout()
    p3 = os.path.join(output_dir, "phase3_link_states_and_connectivity.png")
    fig.savefig(p3, dpi=300)
    plt.close(fig)
    print(f"Generated {p3}")

    # ==============================================================================
    # Plot 4: Sensitivity Curve (Connectivity Ratio & Churn vs Communication Radius)
    # ==============================================================================
    fig, ax1 = plt.subplots(figsize=(9, 5))
    conn_pcts = [sensitivity_results[r]["fraction_of_time_connected"] * 100 for r in radii]
    churns = [sensitivity_results[r]["total_link_churn"] for r in radii]

    color = "#1f77b4"
    ax1.set_xlabel("Experimental Communication Radius $R$ (meters)")
    ax1.set_ylabel("Connected Flight Time (%)", color=color)
    line1 = ax1.plot(radii, conn_pcts, marker="o", color=color, lw=2.5, label="Connected Time %")
    ax1.tick_params(axis="y", labelcolor=color)
    ax1.set_ylim(-5, 105)
    ax1.grid(True, linestyle=":", alpha=0.6)

    ax2 = ax1.twinx()
    color = "#d62728"
    ax2.set_ylabel("Total Link Churn (Transitions)", color=color)
    line2 = ax2.plot(radii, churns, marker="s", color=color, lw=2.5, linestyle="--", label="Link Churn")
    ax2.tick_params(axis="y", labelcolor=color)
    ax2.grid(False)

    lines = line1 + line2
    labels = [l.get_label() for l in lines]
    ax1.legend(lines, labels, loc="center right", frameon=True)
    plt.title("Dataset: AMOVFLY (PAIR_01) | Communication Range Sensitivity & Topology Dynamics")
    plt.tight_layout()
    p4 = os.path.join(output_dir, "phase3_comm_range_sensitivity.png")
    fig.savefig(p4, dpi=300)
    plt.close(fig)
    print(f"Generated {p4}")

    # Export machine-readable experiment summary JSON
    summary_path = os.path.join("data/metadata", "phase3_experiment_summary.json")
    with open(summary_path, "w", encoding="utf-8") as f:
        json.dump(sensitivity_results, f, indent=2)
    print(f"\nExperiment summary written to {summary_path}")


if __name__ == "__main__":
    run_experiments()
