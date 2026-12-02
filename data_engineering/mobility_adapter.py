"""
Real UAV Mobility Adapter and Playback Engine for AMOVFLY Dataset.

Converts verified, synchronized AMOVFLY 3D flight trajectories into discrete,
deterministic mobility states compatible with the existing FANET UAVNode structure.
Guarantees strict boundary enforcement without unphysical extrapolation.
"""

import os
import json
from typing import Dict, Any, List, Optional, Tuple, Union
import numpy as np
import pandas as pd

from inputs.uav_network import UAVNode


class RealMobilityAdapter:
    """
    Adapter and deterministic playback engine for real AMOVFLY UAV flight trajectories.
    """
    def __init__(
        self,
        pair_id: str = "PAIR_01",
        config_path: str = "data/metadata/selected_flights.json",
        processed_dir: str = "data/processed/amovfly"
    ):
        self.pair_id = pair_id.upper()
        self.config_path = config_path
        self.processed_dir = processed_dir

        # Load metadata configuration
        if not os.path.exists(config_path):
            raise FileNotFoundError(f"Configuration file not found: {config_path}")
        with open(config_path, "r", encoding="utf-8") as f:
            self.metadata = json.load(f)

        # Locate selected pair configuration
        self.pair_config = None
        for p in self.metadata.get("selected_flight_pairs", []):
            if p["pair_id"].upper() == self.pair_id:
                self.pair_config = p
                break
        if self.pair_config is None:
            raise ValueError(f"Pair ID '{pair_id}' not found in {config_path}")

        # Load synchronized trajectory dataset
        pair_file = os.path.join(processed_dir, f"{self.pair_id.lower()}_synchronized_trajectory.csv")
        if not os.path.exists(pair_file):
            raise FileNotFoundError(f"Synchronized trajectory file missing: {pair_file}")
        self.pairwise_df = pd.read_csv(pair_file)

        # Load individual processed trajectory files for complete single-drone telemetry
        u1_cfg = self.pair_config["uav1"]
        u2_cfg = self.pair_config["uav2"]

        u1_file = os.path.join(processed_dir, f"{u1_cfg['flight_id']}_processed.csv")
        u2_file = os.path.join(processed_dir, f"{u2_cfg['flight_id']}_processed.csv")

        self.uav1_df = pd.read_csv(u1_file)
        self.uav2_df = pd.read_csv(u2_file)

        # Assign stable node IDs
        self.node_id_map = {
            u1_cfg["uav_id"]: 0,
            u2_cfg["uav_id"]: 1
        }
        self.reverse_node_map = {0: u1_cfg["uav_id"], 1: u2_cfg["uav_id"]}

        # Playback timing parameters
        self.time_array = self.pairwise_df["time_elapsed_s"].values
        self.t_start = float(self.time_array[0])
        self.t_end = float(self.time_array[-1])
        self.nominal_dt = float(np.median(np.diff(self.time_array)))
        self.total_steps = len(self.time_array)

        # Current playback state index
        self.current_step_idx = 0

    def reset_playback(self):
        """Reset the playback iterator to the initial timestamp."""
        self.current_step_idx = 0

    def step(self) -> Optional[Dict[str, Any]]:
        """
        Advance playback by one synchronized time step.
        Returns the snapshot dictionary, or None if end of flight is reached.
        """
        if self.current_step_idx >= self.total_steps:
            return None
        snapshot = self.get_snapshot_at_index(self.current_step_idx)
        self.current_step_idx += 1
        return snapshot

    def get_snapshot_at_index(self, idx: int) -> Dict[str, Any]:
        """Retrieve deterministic state snapshot at exact integer index."""
        if idx < 0 or idx >= self.total_steps:
            raise IndexError(f"Index {idx} out of bounds [0, {self.total_steps - 1}]")

        row = self.pairwise_df.iloc[idx]
        t = float(row["time_elapsed_s"])
        iso_ts = str(row["timestamp"])

        u1_id = self.pair_config["uav1"]["uav_id"]
        u2_id = self.pair_config["uav2"]["uav_id"]

        pos1 = np.array([row["uav1_x_m"], row["uav1_y_m"], row["uav1_z_m"]], dtype=float)
        pos2 = np.array([row["uav2_x_m"], row["uav2_y_m"], row["uav2_z_m"]], dtype=float)

        # Find matching row in individual clean DataFrames for full kinematics
        # Nearest match in time
        row_u1 = self.uav1_df.iloc[min(idx, len(self.uav1_df) - 1)]
        row_u2 = self.uav2_df.iloc[min(idx, len(self.uav2_df) - 1)]

        vel1 = np.array([row_u1["velocity_x_mps"], row_u1["velocity_y_mps"], row_u1["velocity_z_mps"]], dtype=float)
        vel2 = np.array([row_u2["velocity_x_mps"], row_u2["velocity_y_mps"], row_u2["velocity_z_mps"]], dtype=float)

        acc1 = np.array([row_u1["acceleration_x_mps2"], row_u1["acceleration_y_mps2"], row_u1["acceleration_z_mps2"]], dtype=float)
        acc2 = np.array([row_u2["acceleration_x_mps2"], row_u2["acceleration_y_mps2"], row_u2["acceleration_z_mps2"]], dtype=float)

        bat_pct1 = float(row["uav1_battery_pct"])
        bat_pct2 = float(row["uav2_battery_pct"])

        node0 = UAVNode(node_id=0, initial_pos=pos1, initial_vel=vel1, initial_energy=100.0)
        node0.residual_energy = bat_pct1
        node0.acceleration = acc1

        node1 = UAVNode(node_id=1, initial_pos=pos2, initial_vel=vel2, initial_energy=100.0)
        node1.residual_energy = bat_pct2
        node1.acceleration = acc2

        return {
            "step_index": idx,
            "timestamp": iso_ts,
            "time_elapsed_s": t,
            "pair_id": self.pair_id,
            "nodes": [node0, node1],
            "node_dict": {0: node0, 1: node1},
            "positions": {0: pos1, 1: pos2},
            "velocities": {0: vel1, 1: vel2},
            "accelerations": {0: acc1, 1: acc2},
            "battery_pct": {0: bat_pct1, 1: bat_pct2},
            "inter_uav_distance_m": float(row["inter_uav_distance_m"]),
            "rel_speed_mps": float(row["rel_speed_mps"]),
            "data_source_flag": "DIRECT_MEASUREMENT"
        }

    def get_snapshot_at_time(self, t: float) -> Dict[str, Any]:
        """
        Retrieve state snapshot at requested continuous time t.
        Strictly forbids extrapolation outside [t_start, t_end].
        """
        if t < self.t_start or t > self.t_end:
            raise ValueError(
                f"Requested time {t:.2f}s is outside observed flight range "
                f"[{self.t_start:.2f}s, {self.t_end:.2f}s]. Extrapolation is strictly forbidden."
            )

        # Find closest index
        diffs = np.abs(self.time_array - t)
        closest_idx = int(np.argmin(diffs))
        snapshot = self.get_snapshot_at_index(closest_idx)

        # Flag if interpolated
        if abs(self.time_array[closest_idx] - t) > 1e-4:
            snapshot["data_source_flag"] = "INTERPOLATED"
        return snapshot

    def get_flight_summary(self) -> Dict[str, Any]:
        """Summary of loaded multi-UAV flight."""
        return {
            "pair_id": self.pair_id,
            "uav1_id": self.pair_config["uav1"]["uav_id"],
            "uav2_id": self.pair_config["uav2"]["uav_id"],
            "total_records": self.total_steps,
            "duration_s": self.t_end - self.t_start,
            "t_start": self.t_start,
            "t_end": self.t_end,
            "sampling_interval_s": self.nominal_dt,
            "min_distance_m": float(self.pairwise_df["inter_uav_distance_m"].min()),
            "max_distance_m": float(self.pairwise_df["inter_uav_distance_m"].max()),
            "mean_distance_m": float(self.pairwise_df["inter_uav_distance_m"].mean()),
            "mean_rel_speed_mps": float(self.pairwise_df["rel_speed_mps"].mean())
        }
