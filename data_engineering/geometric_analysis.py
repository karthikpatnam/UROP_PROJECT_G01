"""
Geometric Mobility and Link Expiration Time (LET) Analysis Module.

Provides mathematically verified routines for:
1. 3D Euclidean inter-UAV distance
2. Relative velocity vector, relative speed, and radial separation velocity
3. Group mobility similarity metric
4. Exact quadratic Geometric Link Expiration Time (LET) solver
"""

import math
from typing import Tuple, Dict, Any, Optional, Union
import numpy as np


def compute_3d_distance(p1: np.ndarray, p2: np.ndarray) -> float:
    """
    Calculate 3D Euclidean distance between two positions in meters:
    d = ||p1 - p2|| = sqrt((x1-x2)^2 + (y1-y2)^2 + (z1-z2)^2)
    """
    diff = np.asarray(p1, dtype=float) - np.asarray(p2, dtype=float)
    return float(np.linalg.norm(diff))


def compute_relative_kinematics(
    p1: np.ndarray,
    v1: np.ndarray,
    p2: np.ndarray,
    v2: np.ndarray
) -> Dict[str, Any]:
    """
    Calculate relative kinematic metrics between UAV 1 and UAV 2:
    - Relative displacement: r = p1 - p2
    - Relative velocity vector: v_rel = v1 - v2
    - Relative speed magnitude: ||v_rel||
    - Radial relative velocity (separation rate): (r . v_rel) / ||r||
    
    Note: Relative speed magnitude is always >= 0, while radial relative velocity
    can be positive (diverging/separating) or negative (converging/approaching).
    """
    p1_arr = np.asarray(p1, dtype=float)
    p2_arr = np.asarray(p2, dtype=float)
    v1_arr = np.asarray(v1, dtype=float)
    v2_arr = np.asarray(v2, dtype=float)

    r = p1_arr - p2_arr
    dist = float(np.linalg.norm(r))

    v_rel = v1_arr - v2_arr
    rel_speed = float(np.linalg.norm(v_rel))

    if dist < 1e-6:
        radial_velocity = 0.0
    else:
        # Rate of change of distance d(dist)/dt
        radial_velocity = float(np.dot(r, v_rel) / dist)

    return {
        "distance_m": dist,
        "rel_velocity_vector_mps": v_rel,
        "rel_speed_mps": rel_speed,
        "radial_velocity_mps": radial_velocity,
        "is_approaching": radial_velocity < -1e-4,
        "is_diverging": radial_velocity > 1e-4
    }


def compute_mobility_similarity(
    p1: np.ndarray,
    v1: np.ndarray,
    p2: np.ndarray,
    v2: np.ndarray,
    alpha1: float = 0.4,
    alpha2: float = 0.3,
    alpha3: float = 0.3
) -> float:
    """
    Compute 3D Group Mobility Similarity Score S_ij between [0.0, 1.0].
    Combines:
      1. Spatial Proximity: 1 / (1 + dist / 100)
      2. Speed Magnitude Similarity: 1 - (|s1 - s2| / max(s1, s2))
      3. Directional Alignment (Cosine Similarity of 3D velocities): (cos + 1) / 2
    """
    dist = compute_3d_distance(p1, p2)
    spatial_score = 1.0 / (1.0 + dist / 100.0)

    s1 = float(np.linalg.norm(v1))
    s2 = float(np.linalg.norm(v2))
    max_s = max(s1, s2, 1e-5)
    speed_score = 1.0 - (abs(s1 - s2) / max_s)

    norm_v1 = s1 + 1e-5
    norm_v2 = s2 + 1e-5
    cosine_sim = np.dot(v1, v2) / (norm_v1 * norm_v2)
    dir_score = (cosine_sim + 1.0) / 2.0

    s_ij = alpha1 * spatial_score + alpha2 * speed_score + alpha3 * dir_score
    return float(np.clip(s_ij, 0.0, 1.0))


def compute_geometric_let(
    p1: np.ndarray,
    v1: np.ndarray,
    p2: np.ndarray,
    v2: np.ndarray,
    comm_range_r: float,
    tol: float = 1e-9
) -> Dict[str, Any]:
    """
    Exact quadratic Geometric Link Expiration Time (LET) solver.
    
    Given:
      Relative position r = p1 - p2
      Relative velocity v = v1 - v2
      Communication radius R > 0
      
    Solve ||r + v*t||^2 = R^2:
      a*t^2 + b*t + c = 0
      a = v . v
      b = 2(r . v)
      c = r . r - R^2
      
    Returns dictionary with:
      - is_currently_connected (bool): True if ||r|| <= R
      - let_seconds (Optional[float]): Predicted future link departure time (if connected)
      - entry_time_seconds (Optional[float]): Predicted future link entry time (if disconnected & approaching)
      - condition (str): Description of physical geometric regime
    """
    if comm_range_r <= 0:
        raise ValueError(f"Communication radius R must be strictly positive, got {comm_range_r}")

    r = np.asarray(p1, dtype=float) - np.asarray(p2, dtype=float)
    v = np.asarray(v1, dtype=float) - np.asarray(v2, dtype=float)

    dist = float(np.linalg.norm(r))
    is_connected = dist <= (comm_range_r + tol)

    a = float(np.dot(v, v))
    b = float(2.0 * np.dot(r, v))
    c = float(dist**2 - comm_range_r**2)

    # 1. Zero relative velocity regime (stationary or moving identically)
    if a < tol:
        if is_connected:
            return {
                "is_currently_connected": True,
                "let_seconds": float("inf"),
                "entry_time_seconds": None,
                "condition": "ZERO_RELATIVE_VELOCITY_STABLE_LINK"
            }
        else:
            return {
                "is_currently_connected": False,
                "let_seconds": None,
                "entry_time_seconds": None,
                "condition": "ZERO_RELATIVE_VELOCITY_DISCONNECTED"
            }

    discriminant = b**2 - 4.0 * a * c

    # 2. Currently Connected Nodes (dist <= R => c <= 0)
    if is_connected:
        # When c <= 0 and a > 0, discriminant is guaranteed to be >= b^2 >= 0
        disc_clamped = max(0.0, discriminant)
        sqrt_disc = math.sqrt(disc_clamped)
        
        # Numerically stable quadratic root (Citardauq/Muller formulation)
        # Avoids catastrophic cancellation when b > 0 by using conjugate formulation
        if b > 0:
            denom = b + sqrt_disc
            t_expire = (-2.0 * c) / denom if denom > 0 else 0.0
        else:
            t_expire = (-b + sqrt_disc) / (2.0 * a)
            
        return {
            "is_currently_connected": True,
            "let_seconds": max(0.0, float(t_expire)),
            "entry_time_seconds": None,
            "condition": "CONNECTED_LINK_DEPARTURE_PREDICTED"
        }

    # 3. Currently Disconnected Nodes (dist > R => c > 0)
    # They do NOT possess an active link; link expiration is NOT applicable.
    if discriminant < 0:
        # Relative trajectory never intersects the communication sphere
        return {
            "is_currently_connected": False,
            "let_seconds": None,
            "entry_time_seconds": None,
            "condition": "DISCONNECTED_TRAJECTORY_MISSES_RANGE_SPHERE"
        }

    sqrt_disc = math.sqrt(max(0.0, discriminant))
    # Numerically stable entry time root for approaching nodes (b < 0)
    if b < 0:
        denom = -b + sqrt_disc
        t1 = (2.0 * c) / denom if denom > 0 else (-b - sqrt_disc) / (2.0 * a)
    else:
        t1 = (-b - sqrt_disc) / (2.0 * a)

    # Check if heading towards intersection in the future
    if t1 > tol:
        t_entry = t1
        condition = "DISCONNECTED_APPROACHING_FUTURE_LINK_ENTRY"
    else:
        # Both roots in past
        t_entry = None
        condition = "DISCONNECTED_RECEDING_NO_FUTURE_LINK"

    return {
        "is_currently_connected": False,
        "let_seconds": None,
        "entry_time_seconds": t_entry,
        "condition": condition
    }
