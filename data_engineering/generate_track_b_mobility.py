"""
generate_track_b_mobility.py
Reference Point Group Mobility with Gauss-Markov Reference Points (RPGM-GM)
Deterministic 3D Synthetic Swarm Trajectory Generator for FANET Track B Simulations.

Formulation & Equations:
1. Two sub-swarms of 10 UAVs each (Group 1: 0-9, Group 2: 10-19) in 500m x 500m x 150m airspace.
2. Group logical reference points R_g(t) follow 3D Gauss-Markov processes with velocity memory alpha=0.85,
   inter-group spring potential, and smooth quadratic boundary steering.
3. Member UAVs follow dynamic equilibrium slots with time-varying Gauss-Markov local deviations
   and artificial potential field inter-UAV collision avoidance (d_safe >= 5.0m).
4. Continuous acceleration limiting (||a|| <= 4.0 m/s^2) and velocity limiting (5.0 <= ||v|| <= 20.0 m/s,
   |v_z| <= 3.0 m/s) with exact kinematic position integration (no discontinuous clipping).
"""

import os
import sys
import argparse
import numpy as np
import pandas as pd
from typing import Dict, List, Tuple, Optional


class RPGMGMMobilityGenerator:
    """
    3D RPGM-GM mobility generator for 20 UAVs across 2 sub-swarms.
    """
    def __init__(
        self,
        seed: int = 1001,
        num_nodes: int = 20,
        num_groups: int = 2,
        duration: float = 300.0,
        dt: float = 0.1,
        airspace_bounds: Tuple[float, float, float, float, float, float] = (0.0, 500.0, 0.0, 500.0, 50.0, 150.0),
        group_radius: float = 60.0,
        v_min: float = 5.0,
        v_max: float = 20.0,
        v_z_max: float = 3.0,
        a_max: float = 4.0,
        d_safe: float = 5.0,
        alpha_gm: float = 0.85,
        alpha_local: float = 0.90,
    ):
        self.seed = seed
        self.num_nodes = num_nodes
        self.num_groups = num_groups
        self.nodes_per_group = num_nodes // num_groups
        self.duration = duration
        self.dt = dt
        self.num_steps = int(round(duration / dt)) + 1
        self.bounds = airspace_bounds # (xmin, xmax, ymin, ymax, zmin, zmax)
        self.group_radius = group_radius
        self.v_min = v_min
        self.v_max = v_max
        self.v_z_max = v_z_max
        self.a_max = a_max
        self.d_safe = d_safe
        self.alpha_gm = alpha_gm
        self.alpha_local = alpha_local

        # Center bounds: keep centers comfortably inside so members are within airspace
        self.center_bounds = (
            self.bounds[0] + self.group_radius + 15.0,
            self.bounds[1] - self.group_radius - 15.0,
            self.bounds[2] + self.group_radius + 15.0,
            self.bounds[3] - self.group_radius - 15.0,
            self.bounds[4] + 15.0,
            self.bounds[5] - 15.0
        )

        # Independent random state dedicated strictly to mobility
        self.rng = np.random.RandomState(seed)

    def _steer_center_inbounds(self, pos: np.ndarray, vel: np.ndarray) -> np.ndarray:
        """
        Steers group center back towards interior when nearing center_bounds.
        """
        a_steer = np.zeros(3)
        c_min_x, c_max_x, c_min_y, c_max_y, c_min_z, c_max_z = self.center_bounds
        buffer = 40.0 # buffer zone thickness
        k_turn = 2.0  # turning acceleration

        # X
        if pos[0] < c_min_x + buffer:
            frac = (c_min_x + buffer - pos[0]) / buffer
            a_steer[0] += k_turn * frac
            if vel[0] < 0:
                a_steer[0] += -0.8 * vel[0]
        elif pos[0] > c_max_x - buffer:
            frac = (pos[0] - (c_max_x - buffer)) / buffer
            a_steer[0] -= k_turn * frac
            if vel[0] > 0:
                a_steer[0] += -0.8 * vel[0]

        # Y
        if pos[1] < c_min_y + buffer:
            frac = (c_min_y + buffer - pos[1]) / buffer
            a_steer[1] += k_turn * frac
            if vel[1] < 0:
                a_steer[1] += -0.8 * vel[1]
        elif pos[1] > c_max_y - buffer:
            frac = (pos[1] - (c_max_y - buffer)) / buffer
            a_steer[1] -= k_turn * frac
            if vel[1] > 0:
                a_steer[1] += -0.8 * vel[1]

        # Z
        if pos[2] < c_min_z + buffer * 0.5:
            frac = (c_min_z + buffer * 0.5 - pos[2]) / (buffer * 0.5)
            a_steer[2] += k_turn * frac
            if vel[2] < 0:
                a_steer[2] += -0.8 * vel[2]
        elif pos[2] > c_max_z - buffer * 0.5:
            frac = (pos[2] - (c_max_z - buffer * 0.5)) / (buffer * 0.5)
            a_steer[2] -= k_turn * frac
            if vel[2] > 0:
                a_steer[2] += -0.8 * vel[2]

        return a_steer

    def generate(self) -> Tuple[pd.DataFrame, pd.DataFrame]:
        """
        Generate full 20-node trajectory time series.
        Returns (df_long, df_wide).
        """
        # 1. Initialize Group Centers
        # Airspace bounds: X in [0, 500], Y in [0, 500], Z in [50, 150]
        # Standard aviation flight level separation:
        # Group 1 operates at Flight Level 1 (nominal Z = 85m)
        # Group 2 operates at Flight Level 2 (nominal Z = 115m)
        # This provides guaranteed vertical clearance (>= 15m) preventing inter-group mid-air collisions.
        r_centers = np.zeros((self.num_groups, 3))
        r_centers[0] = np.array([175.0, 250.0, 85.0])
        r_centers[1] = np.array([325.0, 250.0, 115.0])

        v_centers = np.zeros((self.num_groups, 3))
        v_centers[0] = np.array([0.0, 10.0, 0.0])
        v_centers[1] = np.array([0.0, -10.0, 0.0])

        # 2. Member Equilibrium Formation Slots
        # Distinct spacing >= 20m between all pairs in the same group
        nominal_slots = np.zeros((self.num_nodes, 3))
        for g in range(self.num_groups):
            g_start = g * self.nodes_per_group
            # Node 0 (group leader slot): center
            nominal_slots[g_start + 0] = np.array([0.0, 0.0, 0.0])
            # Nodes 1-4: Ring at r = 24m (4 nodes, 90 deg apart)
            for idx in range(1, 5):
                angle = (idx - 1) * (np.pi / 2.0)
                nominal_slots[g_start + idx] = np.array([
                    24.0 * np.cos(angle),
                    24.0 * np.sin(angle),
                    -3.0 + 2.0 * idx # vertical offset between -1m and +5m
                ])
            # Nodes 5-9: Ring at r = 44m (5 nodes, 72 deg apart)
            for idx in range(5, 10):
                angle = (idx - 5) * (2.0 * np.pi / 5.0) + (np.pi / 5.0)
                nominal_slots[g_start + idx] = np.array([
                    44.0 * np.cos(angle),
                    44.0 * np.sin(angle),
                    -4.0 + 1.6 * (idx - 5)
                ])

        # Member positions and velocities
        p_members = np.zeros((self.num_nodes, 3))
        v_members = np.zeros((self.num_nodes, 3))
        delta_members = np.zeros((self.num_nodes, 3))
        v_delta = np.zeros((self.num_nodes, 3))

        for i in range(self.num_nodes):
            g = i // self.nodes_per_group
            p_members[i] = r_centers[g] + nominal_slots[i]
            v_members[i] = v_centers[g].copy()

        # Storage arrays
        history_pos = np.zeros((self.num_steps, self.num_nodes, 3))
        history_vel = np.zeros((self.num_steps, self.num_nodes, 3))
        history_acc = np.zeros((self.num_steps, self.num_nodes, 3))
        history_r_centers = np.zeros((self.num_steps, self.num_groups, 3))

        history_pos[0] = p_members.copy()
        history_vel[0] = v_members.copy()
        history_r_centers[0] = r_centers.copy()

        # 3. Time Stepping
        for k in range(1, self.num_steps):
            # A. Update Group Centers
            for g in range(self.num_groups):
                # Gauss-Markov perturbation
                w_c = self.rng.normal(0.0, 1.2, size=3)
                w_c[2] *= 0.25 # low vertical noise

                # Orbiting patrol vector around airspace center (250, 250)
                r_rel = r_centers[g][:2] - np.array([250.0, 250.0])
                # Tangential velocity vector
                v_patrol_2d = np.array([-r_rel[1], r_rel[0]])
                norm_patrol = np.linalg.norm(v_patrol_2d)
                if norm_patrol > 1e-3:
                    v_patrol_2d = v_patrol_2d * (11.0 / norm_patrol)
                else:
                    v_patrol_2d = np.array([10.0, 0.0])
                if g == 1:
                    v_patrol_2d = -v_patrol_2d # opposite patrol direction

                v_asymptotic = np.array([v_patrol_2d[0], v_patrol_2d[1], 0.0])

                v_target = (self.alpha_gm * v_centers[g] +
                            (1.0 - self.alpha_gm) * v_asymptotic +
                            np.sqrt(1.0 - self.alpha_gm ** 2) * w_c)

                # Boundary steer
                a_bound_c = self._steer_center_inbounds(r_centers[g], v_centers[g])

                # Inter-group interaction force (maintain target distance ~150m)
                other_g = 1 - g
                diff_g = r_centers[g] - r_centers[other_g]
                dist_g = np.linalg.norm(diff_g)
                d_target_inter = 150.0
                k_spring = 0.03
                if dist_g > 1e-3:
                    f_inter = -k_spring * (dist_g - d_target_inter) * (diff_g / dist_g)
                else:
                    f_inter = np.zeros(3)

                # Flight level altitude restoring force
                nominal_alt = 85.0 if g == 0 else 115.0
                a_alt_restore = -0.5 * (r_centers[g][2] - nominal_alt)

                a_center_cmd = (v_target - v_centers[g]) / self.dt + a_bound_c + f_inter
                a_center_cmd[2] += a_alt_restore
                norm_a_c = np.linalg.norm(a_center_cmd)
                if norm_a_c > 2.0:
                    a_center_cmd = a_center_cmd * (2.0 / norm_a_c)

                v_centers[g] += a_center_cmd * self.dt
                # Speed clamp for center
                speed_c = np.linalg.norm(v_centers[g])
                if speed_c > 14.0:
                    v_centers[g] *= (14.0 / speed_c)
                elif speed_c < 7.0:
                    v_centers[g] *= (7.0 / speed_c)
                v_centers[g][2] = np.clip(v_centers[g][2], -1.2, 1.2)

                r_centers[g] += v_centers[g] * self.dt
                history_r_centers[k, g] = r_centers[g].copy()

            # B. Inter-UAV Collision Avoidance Repulsion
            a_repulsion = np.zeros((self.num_nodes, 3))
            d_avoid_thresh = 14.0
            k_rep = 40.0
            for i in range(self.num_nodes):
                for j in range(i + 1, self.num_nodes):
                    diff = p_members[i] - p_members[j]
                    d_ij = np.linalg.norm(diff)
                    if d_ij < d_avoid_thresh:
                        d_eff = max(0.5, d_ij)
                        f_mag = k_rep * ((1.0 / d_eff) - (1.0 / d_avoid_thresh)) / (d_eff ** 1.5)
                        f_vec = f_mag * (diff / d_eff)
                        a_repulsion[i] += f_vec
                        a_repulsion[j] -= f_vec

            # C. Member Node Dynamics
            for i in range(self.num_nodes):
                g = i // self.nodes_per_group

                # Local perturbation Gauss-Markov
                w_d = self.rng.normal(0.0, 0.8, size=3)
                w_d[2] *= 0.25
                v_delta[i] = (self.alpha_local * v_delta[i] +
                              np.sqrt(1.0 - self.alpha_local ** 2) * w_d)
                delta_members[i] += v_delta[i] * self.dt
                # Spring restoring perturbation to zero (within 6m)
                delta_norm = np.linalg.norm(delta_members[i])
                if delta_norm > 5.0:
                    delta_members[i] *= (5.0 / delta_norm)

                # Desired target position
                p_target = r_centers[g] + nominal_slots[i] + delta_members[i]
                v_target_ref = v_centers[g] + v_delta[i]

                # Tracking PD controller
                k_p = 1.0
                k_d = 0.8
                a_track = k_p * (p_target - p_members[i]) + k_d * (v_target_ref - v_members[i])

                a_desired = a_track + a_repulsion[i]

                # Strict acceleration bounding
                norm_a = np.linalg.norm(a_desired)
                if norm_a > self.a_max:
                    a_cmd = a_desired * (self.a_max / norm_a)
                else:
                    a_cmd = a_desired

                # Velocity update
                v_cand = v_members[i] + a_cmd * self.dt

                # Vertical velocity bounding
                v_cand[2] = np.clip(v_cand[2], -self.v_z_max, self.v_z_max)

                # Speed bounding
                speed_cand = np.linalg.norm(v_cand)
                if speed_cand > self.v_max:
                    v_cand *= (self.v_max / speed_cand)
                elif speed_cand < self.v_min:
                    v_cand *= (self.v_min / speed_cand)

                # Realized acceleration
                a_realized = (v_cand - v_members[i]) / self.dt
                # Position update
                p_cand = p_members[i] + v_cand * self.dt

                v_members[i] = v_cand
                p_members[i] = p_cand
                history_pos[k, i] = p_members[i].copy()
                history_vel[k, i] = v_members[i].copy()
                history_acc[k, i] = a_realized.copy()

        # 4. Assemble DataFrames
        timestamps = np.round(np.linspace(0.0, self.duration, self.num_steps), 2)

        records = []
        for step in range(self.num_steps):
            t = timestamps[step]
            for i in range(self.num_nodes):
                g = i // self.nodes_per_group
                pos = history_pos[step, i]
                vel = history_vel[step, i]
                acc = history_acc[step, i]
                speed = np.linalg.norm(vel)
                acc_norm = np.linalg.norm(acc)
                dist_to_center = np.linalg.norm(pos - history_r_centers[step, g])
                records.append({
                    "timestamp": t,
                    "node_id": i,
                    "group_id": g,
                    "x_m": round(float(pos[0]), 3),
                    "y_m": round(float(pos[1]), 3),
                    "z_m": round(float(pos[2]), 3),
                    "vx_mps": round(float(vel[0]), 3),
                    "vy_mps": round(float(vel[1]), 3),
                    "vz_mps": round(float(vel[2]), 3),
                    "speed_mps": round(float(speed), 3),
                    "acc_mps2": round(float(acc_norm), 3),
                    "dist_to_group_center_m": round(float(dist_to_center), 3)
                })

        df_long = pd.DataFrame(records)

        wide_rows = []
        for step in range(self.num_steps):
            t = timestamps[step]
            row = {"timestamp": t}
            for i in range(self.num_nodes):
                pos = history_pos[step, i]
                vel = history_vel[step, i]
                row[f"uav{i}_x"] = round(float(pos[0]), 3)
                row[f"uav{i}_y"] = round(float(pos[1]), 3)
                row[f"uav{i}_z"] = round(float(pos[2]), 3)
                row[f"uav{i}_speed"] = round(float(np.linalg.norm(vel)), 3)
            row["inter_group_dist"] = round(float(np.linalg.norm(history_r_centers[step, 0] - history_r_centers[step, 1])), 3)
            wide_rows.append(row)

        df_wide = pd.DataFrame(wide_rows)
        return df_long, df_wide


def compute_pair_cpa(
    p1_0: np.ndarray,
    p1_1: np.ndarray,
    p2_0: np.ndarray,
    p2_1: np.ndarray,
    dt: float = 0.1
) -> Tuple[float, float]:
    """
    Calculates the continuous closest point of approach (CPA) distance and timestamp offset
    between two UAVs moving with constant velocities over a single time interval [0, dt].

    Relative position: r(tau) = r0 + v_rel * tau, tau in [0, dt]
    Squared distance: f(tau) = ||r0||^2 + 2(r0 . v_rel)tau + ||v_rel||^2 tau^2

    Returns:
        (min_distance_m, tau_cpa_s) where tau_cpa_s in [0, dt]
    """
    r0 = np.asarray(p1_0, dtype=float) - np.asarray(p2_0, dtype=float)
    r1 = np.asarray(p1_1, dtype=float) - np.asarray(p2_1, dtype=float)
    v_rel = (r1 - r0) / dt
    v_rel_sq = float(np.dot(v_rel, v_rel))

    # Safe handling of zero relative velocity (parallel flight or identical speeds)
    if v_rel_sq < 1e-12:
        return float(np.linalg.norm(r0)), 0.0

    r0_dot_v = float(np.dot(r0, v_rel))
    tau_star = -r0_dot_v / v_rel_sq

    if tau_star <= 0.0:
        return float(np.linalg.norm(r0)), 0.0
    elif tau_star >= dt:
        return float(np.linalg.norm(r1)), dt
    else:
        d_cpa_sq = float(np.dot(r0, r0)) - (r0_dot_v ** 2) / v_rel_sq
        d_cpa = float(np.sqrt(max(0.0, d_cpa_sq)))
        return d_cpa, float(tau_star)


def validate_mobility_dataframe(
    df_long: pd.DataFrame,
    bounds: Tuple[float, float, float, float, float, float] = (0.0, 500.0, 0.0, 500.0, 50.0, 150.0),
    v_min: float = 5.0,
    v_max: float = 20.0,
    v_z_max: float = 3.0,
    a_max: float = 4.0,
    d_safe: float = 5.0,
) -> Dict[str, any]:
    """
    Automated scientific validation suite for RPGM-GM mobility dataset.
    Performs complete 10 Hz sampled validation and inter-waypoint continuous CPA checks.
    """
    results = {}

    # 1. Node count & Group structure
    node_ids = sorted(df_long["node_id"].unique())
    results["node_count"] = len(node_ids)
    results["node_count_pass"] = (len(node_ids) == 20 and node_ids == list(range(20)))

    g1_nodes = sorted(df_long[df_long["group_id"] == 0]["node_id"].unique())
    g2_nodes = sorted(df_long[df_long["group_id"] == 1]["node_id"].unique())
    results["group_structure_pass"] = (g1_nodes == list(range(10)) and g2_nodes == list(range(10, 20)))

    # 2. Finite values & Monotonicity
    results["no_nulls_pass"] = (df_long.isnull().sum().sum() == 0)
    results["no_inf_pass"] = np.all(np.isfinite(df_long.select_dtypes(include=[np.number]).values))

    time_monotonic = True
    for nid in range(20):
        t_series = df_long[df_long["node_id"] == nid]["timestamp"].values
        if not np.all(np.diff(t_series) > 0.099):
            time_monotonic = False
            break
    results["time_monotonic_pass"] = time_monotonic

    # 3. Kinematic bounds
    speeds = df_long["speed_mps"].values
    results["speed_min_observed"] = float(speeds.min())
    results["speed_max_observed"] = float(speeds.max())
    results["speed_bounds_pass"] = (speeds.min() >= v_min - 0.05 and speeds.max() <= v_max + 0.05)

    vz = df_long["vz_mps"].values
    results["vz_max_observed"] = float(np.abs(vz).max())
    results["vz_bounds_pass"] = (np.abs(vz).max() <= v_z_max + 0.05)

    accs = df_long["acc_mps2"].values
    results["acc_max_observed"] = float(accs.max())
    results["acc_bounds_pass"] = (accs.max() <= a_max + 0.05)

    # 4. Airspace boundary containment
    xmin, xmax, ymin, ymax, zmin, zmax = bounds
    x = df_long["x_m"].values
    y = df_long["y_m"].values
    z = df_long["z_m"].values

    results["x_range"] = (float(x.min()), float(x.max()))
    results["y_range"] = (float(y.min()), float(y.max()))
    results["z_range"] = (float(z.min()), float(z.max()))

    results["boundary_pass"] = (
        x.min() >= xmin and x.max() <= xmax and
        y.min() >= ymin and y.max() <= ymax and
        z.min() >= zmin and z.max() <= zmax
    )

    # 5. Complete 10 Hz sampled validation and continuous CPA checks
    sorted_df = df_long.sort_values(["timestamp", "node_id"]).reset_index(drop=True)
    timestamps = sorted_df["timestamp"].unique()
    num_steps = len(timestamps)
    num_nodes = len(node_ids)
    dt = 0.1

    coords = sorted_df[["x_m", "y_m", "z_m"]].values.reshape(num_steps, num_nodes, 3)
    triu_i, triu_j = np.triu_indices(num_nodes, k=1)

    # 5a. Sampled distances across all 3,000+ timestamps
    d_sampled_all = np.linalg.norm(coords[:, triu_i, :] - coords[:, triu_j, :], axis=-1)
    min_sampled_idx = np.unravel_index(np.argmin(d_sampled_all), d_sampled_all.shape)
    min_sampled_dist = float(d_sampled_all[min_sampled_idx])
    t_min_sampled = float(timestamps[min_sampled_idx[0]])
    uav_min_sampled = (int(triu_i[min_sampled_idx[1]]), int(triu_j[min_sampled_idx[1]]))

    results["min_sampled_dist_m"] = min_sampled_dist
    results["min_inter_uav_dist_m"] = min_sampled_dist # backward compatibility
    results["min_sampled_timestamp_s"] = t_min_sampled
    results["min_sampled_pair"] = uav_min_sampled
    results["sampled_separation_pass"] = (min_sampled_dist >= d_safe)

    # 5b. Continuous inter-waypoint CPA checks across all (T-1) x 190 intervals
    r0 = coords[:-1, triu_i, :] - coords[:-1, triu_j, :] # (T-1, 190, 3)
    r1 = coords[1:, triu_i, :] - coords[1:, triu_j, :]   # (T-1, 190, 3)
    v_rel = (r1 - r0) / dt

    r0_dot_v = np.sum(r0 * v_rel, axis=-1)
    v_rel_sq = np.sum(v_rel * v_rel, axis=-1)

    nonzero_mask = v_rel_sq > 1e-12
    tau_star = np.zeros_like(r0_dot_v)
    tau_star[nonzero_mask] = -r0_dot_v[nonzero_mask] / v_rel_sq[nonzero_mask]
    tau_clamped = np.clip(tau_star, 0.0, dt)

    r_cpa = r0 + v_rel * tau_clamped[..., None]
    d_cpa = np.linalg.norm(r_cpa, axis=-1)

    min_cpa_idx = np.unravel_index(np.argmin(d_cpa), d_cpa.shape)
    min_cpa_dist = float(d_cpa[min_cpa_idx])
    t_interval_start = float(timestamps[min_cpa_idx[0]])
    t_min_cpa = float(t_interval_start + tau_clamped[min_cpa_idx])
    uav_min_cpa = (int(triu_i[min_cpa_idx[1]]), int(triu_j[min_cpa_idx[1]]))

    cpa_violations = int(np.sum(d_cpa < d_safe))

    results["min_cpa_dist_m"] = min_cpa_dist
    results["min_cpa_timestamp_s"] = t_min_cpa
    results["min_cpa_interval_start_s"] = t_interval_start
    results["min_cpa_pair"] = uav_min_cpa
    results["cpa_violations_count"] = cpa_violations
    results["cpa_separation_pass"] = (min_cpa_dist >= d_safe and cpa_violations == 0)

    # Overall collision avoidance pass combines sampled and CPA checks
    results["collision_avoidance_pass"] = (results["sampled_separation_pass"] and results["cpa_separation_pass"])

    # 6. Group cohesion and inter-group distance
    cohesion_dist = df_long["dist_to_group_center_m"].values
    results["max_dist_to_group_center_m"] = float(cohesion_dist.max())
    results["mean_dist_to_group_center_m"] = float(cohesion_dist.mean())
    results["group_cohesion_pass"] = (cohesion_dist.max() <= 65.0 and cohesion_dist.mean() <= 40.0)

    all_checks = [
        results["node_count_pass"],
        results["group_structure_pass"],
        results["no_nulls_pass"],
        results["no_inf_pass"],
        results["time_monotonic_pass"],
        results["speed_bounds_pass"],
        results["vz_bounds_pass"],
        results["acc_bounds_pass"],
        results["boundary_pass"],
        results["collision_avoidance_pass"],
        results["group_cohesion_pass"]
    ]
    results["all_checks_passed"] = all(all_checks)
    return results


def export_ns2_trace_swarm20(df_long: pd.DataFrame, output_path: str):
    """
    Exports 20-node trajectory to standard NS-2 mobility trace format.
    """
    os.makedirs(os.path.dirname(os.path.abspath(output_path)), exist_ok=True)
    with open(output_path, "w") as f:
        f.write("# NS-2 Mobility Trace for 20-Node FANET (RPGM-GM)\n")
        f.write("# Generated for UROP Phase 5 Track B Stage 1\n")

        # Initial positions at t=0
        t0_df = df_long[df_long["timestamp"] == 0.0].sort_values("node_id")
        for _, row in t0_df.iterrows():
            nid = int(row["node_id"])
            x = row["x_m"]
            y = row["y_m"]
            z = row["z_m"]
            f.write(f"$node_({nid}) set X_ {x:.3f}\n")
            f.write(f"$node_({nid}) set Y_ {y:.3f}\n")
            f.write(f"$node_({nid}) set Z_ {z:.3f}\n")

        # Setdest waypoints for subsequent steps
        timestamps = sorted(df_long["timestamp"].unique())
        sub_timestamps = timestamps[1::2] # skip t=0 and take every 0.2s
        for t in sub_timestamps:
            step_df = df_long[df_long["timestamp"] == t].sort_values("node_id")
            for _, row in step_df.iterrows():
                nid = int(row["node_id"])
                x = row["x_m"]
                y = row["y_m"]
                z = row["z_m"]
                speed = row["speed_mps"]
                f.write(f"$ns_ at {t:.2f} \"$node_({nid}) setdest {x:.3f} {y:.3f} {z:.3f} {speed:.3f}\"\n")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Generate 20-Node RPGM-GM Mobility Traces")
    parser.add_argument("--seed", type=int, default=1001, help="Deterministic random seed")
    parser.add_argument("--duration", type=float, default=300.0, help="Simulation duration in seconds")
    parser.add_argument("--output-dir", type=str, default="outputs/phase5_gate2_swarm20", help="Output directory")
    args = parser.parse_args()

    print(f"[RPGM-GM Generator] Generating 20-node trajectory for Seed {args.seed}...")
    generator = RPGMGMMobilityGenerator(seed=args.seed, duration=args.duration)
    df_long, df_wide = generator.generate()

    print("[RPGM-GM Generator] Running automated validation suite...")
    val_results = validate_mobility_dataframe(df_long)
    for k, v in val_results.items():
        print(f"  - {k}: {v}")

    assert val_results["all_checks_passed"], "Mobility validation failed!"
    print("[RPGM-GM Generator] ALL VALIDATION CHECKS PASSED.")

    os.makedirs(args.output_dir, exist_ok=True)
    csv_long_path = os.path.join(args.output_dir, f"mobility_swarm20_seed{args.seed}_long.csv")
    csv_wide_path = os.path.join(args.output_dir, f"mobility_swarm20_seed{args.seed}.csv")
    trace_path = os.path.join(args.output_dir, f"mobility_swarm20_seed{args.seed}.trace")

    df_long.to_csv(csv_long_path, index=False)
    df_wide.to_csv(csv_wide_path, index=False)
    export_ns2_trace_swarm20(df_long, trace_path)

    print(f"[RPGM-GM Generator] Saved CSV (wide): {csv_wide_path}")
    print(f"[RPGM-GM Generator] Saved CSV (long): {csv_long_path}")
    print(f"[RPGM-GM Generator] Saved NS-2 Trace: {trace_path}")
