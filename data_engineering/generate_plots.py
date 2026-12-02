"""
Publication-Quality Trajectory & Interaction Plot Generator for FANET Research.

Generates 5 comprehensive figures using real processed AMOVFLY telemetry:
1. 3D Spatial Trajectories (Local ENU)
2. Altitude Profiles over Time
3. Kinematic Speed & Velocity Profiles
4. Dynamic Inter-UAV Distance & Link Proximity
5. Battery Voltage, Current, and Power Consumption
"""

import os
import matplotlib.pyplot as plt
from mpl_toolkits.mplot3d import Axes3D
import numpy as np
import pandas as pd

# Set clean aesthetic style
plt.style.use("seaborn-v0_8-whitegrid" if "seaborn-v0_8-whitegrid" in plt.style.available else "default")
plt.rcParams.update({
    "font.size": 11,
    "axes.labelsize": 12,
    "axes.titlesize": 13,
    "xtick.labelsize": 10,
    "ytick.labelsize": 10,
    "legend.fontsize": 10,
    "figure.titlesize": 14,
    "figure.dpi": 300
})


def generate_all_plots(
    pair_sync_path: str = "data/processed/amovfly/pair_01_synchronized_trajectory.csv",
    uav1_proc_path: str = "data/processed/amovfly/UavR_P200VarAS4_5_processed.csv",
    uav2_proc_path: str = "data/processed/amovfly/UavY_P0Random_3_processed.csv",
    output_dir: str = "research/plots"
):
    os.makedirs(output_dir, exist_ok=True)
    df_pair = pd.read_csv(pair_sync_path)
    df_u1 = pd.read_csv(uav1_proc_path)
    df_u2 = pd.read_csv(uav2_proc_path)

    t_s = df_pair["time_elapsed_s"].values

    # --------------------------------------------------------------------------
    # Plot 1: 3D Trajectory Comparison (Local ENU Coordinates)
    # --------------------------------------------------------------------------
    fig = plt.figure(figsize=(10, 8))
    ax = fig.add_subplot(111, projection="3d")

    ax.plot(df_pair["uav1_x_m"], df_pair["uav1_y_m"], df_pair["uav1_z_m"],
            label="UAV Red (VAFS Route - Waypoint Following)", color="#d62728", lw=2, alpha=0.85)
    ax.plot(df_pair["uav2_x_m"], df_pair["uav2_y_m"], df_pair["uav2_z_m"],
            label="UAV Yellow (Random Search Trajectory)", color="#bcbd22", lw=2, alpha=0.85)

    # Mark Start & End
    ax.scatter([df_pair["uav1_x_m"].iloc[0]], [df_pair["uav1_y_m"].iloc[0]], [df_pair["uav1_z_m"].iloc[0]],
               color="#d62728", marker="o", s=80, label="UAV Red Takeoff")
    ax.scatter([df_pair["uav1_x_m"].iloc[-1]], [df_pair["uav1_y_m"].iloc[-1]], [df_pair["uav1_z_m"].iloc[-1]],
               color="#d62728", marker="X", s=80, label="UAV Red Landing")

    ax.scatter([df_pair["uav2_x_m"].iloc[0]], [df_pair["uav2_y_m"].iloc[0]], [df_pair["uav2_z_m"].iloc[0]],
               color="#bcbd22", marker="o", s=80, label="UAV Yellow Takeoff")
    ax.scatter([df_pair["uav2_x_m"].iloc[-1]], [df_pair["uav2_y_m"].iloc[-1]], [df_pair["uav2_z_m"].iloc[-1]],
               color="#bcbd22", marker="X", s=80, label="UAV Yellow Landing")

    ax.set_title("3D Synchronized Flight Trajectories in Local ENU Frame (AMOVFLY Real Telemetry)", pad=15)
    ax.set_xlabel("Local Easting $X$ (m)", labelpad=10)
    ax.set_ylabel("Local Northing $Y$ (m)", labelpad=10)
    ax.set_zlabel("Altitude Above Ground $Z$ (m)", labelpad=10)
    ax.legend(loc="upper left", bbox_to_anchor=(0.0, 1.0), frameon=True)
    plt.tight_layout()
    p1 = os.path.join(output_dir, "trajectory_3d_comparison.png")
    fig.savefig(p1, dpi=300)
    plt.close(fig)
    print(f"Generated {p1}")

    # --------------------------------------------------------------------------
    # Plot 2: Altitude Profiles over Time
    # --------------------------------------------------------------------------
    fig, ax = plt.subplots(figsize=(10, 5))
    ax.plot(t_s, df_pair["uav1_z_m"], color="#d62728", lw=2, label="UAV Red (VAFS)")
    ax.plot(t_s, df_pair["uav2_z_m"], color="#bcbd22", lw=2, label="UAV Yellow (Random)")
    ax.set_title("Altitude Profiles Over Time (AMOVFLY Synchronized Flight)")
    ax.set_xlabel("Time Elapsed (s)")
    ax.set_ylabel("Altitude $Z$ (m)")
    ax.axhline(0, color="gray", linestyle="--", alpha=0.6, label="Ground Level (0 m)")
    ax.legend(loc="upper right", frameon=True)
    ax.grid(True, linestyle=":", alpha=0.6)
    plt.tight_layout()
    p2 = os.path.join(output_dir, "altitude_profiles.png")
    fig.savefig(p2, dpi=300)
    plt.close(fig)
    print(f"Generated {p2}")

    # --------------------------------------------------------------------------
    # Plot 3: Speed and Velocity Profiles
    # --------------------------------------------------------------------------
    fig, (ax1, ax2) = plt.subplots(2, 1, figsize=(10, 8), sharex=True)

    # Speed
    ax1.plot(t_s, df_pair["uav1_speed_mps"], color="#d62728", lw=1.8, label="UAV Red Speed")
    ax1.plot(t_s, df_pair["uav2_speed_mps"], color="#bcbd22", lw=1.8, label="UAV Yellow Speed")
    ax1.plot(t_s, df_pair["rel_speed_mps"], color="#1f77b4", lw=1.5, linestyle="--", label="Relative Speed $\\|\\Delta v\\|$")
    ax1.set_ylabel("Speed (m/s)")
    ax1.set_title("UAV Kinematic Speed & Relative Velocity")
    ax1.legend(loc="upper right", frameon=True)
    ax1.grid(True, linestyle=":", alpha=0.6)

    # Velocity components for UAV Red
    ax2.plot(df_u1["time_elapsed_s"], df_u1["velocity_x_mps"], label="$v_x$ (East)", color="#1f77b4", lw=1.5)
    ax2.plot(df_u1["time_elapsed_s"], df_u1["velocity_y_mps"], label="$v_y$ (North)", color="#2ca02c", lw=1.5)
    ax2.plot(df_u1["time_elapsed_s"], df_u1["velocity_z_mps"], label="$v_z$ (Up)", color="#ff7f0e", lw=1.5)
    ax2.set_xlabel("Time Elapsed (s)")
    ax2.set_ylabel("UAV Red Velocity (m/s)")
    ax2.set_title("UAV Red 3-Axis Velocity Vector Components")
    ax2.legend(loc="lower right", frameon=True)
    ax2.grid(True, linestyle=":", alpha=0.6)

    plt.tight_layout()
    p3 = os.path.join(output_dir, "speed_profiles.png")
    fig.savefig(p3, dpi=300)
    plt.close(fig)
    print(f"Generated {p3}")

    # --------------------------------------------------------------------------
    # Plot 4: Inter-UAV Distance & Link Stability Analysis
    # --------------------------------------------------------------------------
    fig, ax = plt.subplots(figsize=(10, 5))
    ax.plot(t_s, df_pair["inter_uav_distance_m"], color="#9467bd", lw=2, label="Inter-UAV Distance $D_{12}(t)$")
    ax.axhline(50.0, color="#d62728", linestyle="--", lw=1.5, label="High-Throughput Boundary (50 m)")
    ax.axhline(100.0, color="#ff7f0e", linestyle=":", lw=1.5, label="Transmission Range Limit (100 m)")
    ax.set_title("Dynamic Inter-UAV Distance Over Time (FANET Cluster Link Dynamics)")
    ax.set_xlabel("Time Elapsed (s)")
    ax.set_ylabel("Distance (m)")
    ax.legend(loc="upper left", frameon=True)
    ax.grid(True, linestyle=":", alpha=0.6)
    plt.tight_layout()
    p4 = os.path.join(output_dir, "inter_uav_distance.png")
    fig.savefig(p4, dpi=300)
    plt.close(fig)
    print(f"Generated {p4}")

    # --------------------------------------------------------------------------
    # Plot 5: Battery Voltage, Power & Energy Drain
    # --------------------------------------------------------------------------
    fig, (ax1, ax2) = plt.subplots(2, 1, figsize=(10, 8), sharex=True)

    # Battery Voltage
    ax1.plot(df_u1["time_elapsed_s"], df_u1["battery_voltage_v"], color="#d62728", lw=1.8, label="UAV Red Voltage")
    ax1.plot(df_u2["time_elapsed_s"], df_u2["battery_voltage_v"], color="#bcbd22", lw=1.8, label="UAV Yellow Voltage")
    ax1.set_ylabel("Voltage (V)")
    ax1.set_title("Battery Voltage Discharge Curve (4S LiPo)")
    ax1.legend(loc="upper right", frameon=True)
    ax1.grid(True, linestyle=":", alpha=0.6)

    # Battery Power
    ax2.plot(df_u1["time_elapsed_s"], df_u1["battery_power_w"], color="#d62728", lw=1.5, alpha=0.85, label="UAV Red Power")
    ax2.plot(df_u2["time_elapsed_s"], df_u2["battery_power_w"], color="#bcbd22", lw=1.5, alpha=0.85, label="UAV Yellow Power")
    ax2.set_xlabel("Time Elapsed (s)")
    ax2.set_ylabel("Output Power (W)")
    ax2.set_title("Instantaneous Electric Power Consumption ($V \\times I$)")
    ax2.legend(loc="upper right", frameon=True)
    ax2.grid(True, linestyle=":", alpha=0.6)

    plt.tight_layout()
    p5 = os.path.join(output_dir, "battery_power_drain.png")
    fig.savefig(p5, dpi=300)
    plt.close(fig)
    print(f"Generated {p5}")


if __name__ == "__main__":
    generate_all_plots()
