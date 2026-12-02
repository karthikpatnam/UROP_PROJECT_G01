"""
Coordinate Transformation and Geodesy Module for FANET Mobility.

Transforms geodetic coordinates (WGS84 Latitude, Longitude, Altitude) to
a local Cartesian East-North-Up (ENU) coordinate frame in meters, and vice versa.
Uses standard ellipsoidal geodesy without naive degree arithmetic.
"""

import math
from typing import Tuple, Union
import numpy as np

# WGS84 Ellipsoid Constants (EPSG:4978 / EPSG:4326)
WGS84_A = 6378137.0  # Semi-major axis in meters
WGS84_F = 1.0 / 298.257223563  # Flattening
WGS84_B = WGS84_A * (1.0 - WGS84_F)  # Semi-minor axis in meters: 6356752.314245
WGS84_E2 = 2.0 * WGS84_F - WGS84_F ** 2  # First eccentricity squared (~0.00669437999014)
WGS84_E_PRIME2 = (WGS84_A ** 2 - WGS84_B ** 2) / (WGS84_B ** 2)  # Second eccentricity squared


def geodetic_to_ecef(
    lat_deg: Union[float, np.ndarray],
    lon_deg: Union[float, np.ndarray],
    alt_m: Union[float, np.ndarray]
) -> Tuple[Union[float, np.ndarray], Union[float, np.ndarray], Union[float, np.ndarray]]:
    """
    Convert geodetic coordinates (WGS84 Latitude, Longitude, Altitude)
    to Earth-Centered, Earth-Fixed (ECEF) Cartesian coordinates (X, Y, Z in meters).
    """
    lat_rad = np.radians(lat_deg)
    lon_rad = np.radians(lon_deg)
    sin_lat = np.sin(lat_rad)
    cos_lat = np.cos(lat_rad)
    sin_lon = np.sin(lon_rad)
    cos_lon = np.cos(lon_rad)

    # Prime vertical radius of curvature
    n = WGS84_A / np.sqrt(1.0 - WGS84_E2 * (sin_lat ** 2))

    x = (n + alt_m) * cos_lat * cos_lon
    y = (n + alt_m) * cos_lat * sin_lon
    z = (n * (1.0 - WGS84_E2) + alt_m) * sin_lat

    return x, y, z


def ecef_to_geodetic(
    x: Union[float, np.ndarray],
    y: Union[float, np.ndarray],
    z: Union[float, np.ndarray]
) -> Tuple[Union[float, np.ndarray], Union[float, np.ndarray], Union[float, np.ndarray]]:
    """
    Convert ECEF Cartesian coordinates (X, Y, Z in meters) back to WGS84 geodetic
    coordinates (Latitude in degrees, Longitude in degrees, Altitude in meters)
    using Bowring's closed-form algorithm (accurate to sub-millimeter level).
    """
    p = np.sqrt(x ** 2 + y ** 2)
    theta = np.arctan2(z * WGS84_A, p * WGS84_B)

    lat_rad = np.arctan2(
        z + WGS84_E_PRIME2 * WGS84_B * (np.sin(theta) ** 3),
        p - WGS84_E2 * WGS84_A * (np.cos(theta) ** 3)
    )
    lon_rad = np.arctan2(y, x)

    sin_lat = np.sin(lat_rad)
    n = WGS84_A / np.sqrt(1.0 - WGS84_E2 * (sin_lat ** 2))
    alt_m = p / np.cos(lat_rad) - n

    lat_deg = np.degrees(lat_rad)
    lon_deg = np.degrees(lon_rad)

    return lat_deg, lon_deg, alt_m


def ecef_to_enu(
    x: Union[float, np.ndarray],
    y: Union[float, np.ndarray],
    z: Union[float, np.ndarray],
    lat0_deg: float,
    lon0_deg: float,
    alt0_m: float
) -> Tuple[Union[float, np.ndarray], Union[float, np.ndarray], Union[float, np.ndarray]]:
    """
    Convert ECEF coordinates (X, Y, Z) to local East-North-Up (ENU) coordinates (e, n, u in meters)
    anchored at reference origin (lat0_deg, lon0_deg, alt0_m).
    """
    x0, y0, z0 = geodetic_to_ecef(lat0_deg, lon0_deg, alt0_m)
    dx = x - x0
    dy = y - y0
    dz = z - z0

    lat0_rad = np.radians(lat0_deg)
    lon0_rad = np.radians(lon0_deg)

    sin_lat0 = np.sin(lat0_rad)
    cos_lat0 = np.cos(lat0_rad)
    sin_lon0 = np.sin(lon0_rad)
    cos_lon0 = np.cos(lon0_rad)

    east = -sin_lon0 * dx + cos_lon0 * dy
    north = -sin_lat0 * cos_lon0 * dx - sin_lat0 * sin_lon0 * dy + cos_lat0 * dz
    up = cos_lat0 * cos_lon0 * dx + cos_lat0 * sin_lon0 * dy + sin_lat0 * dz

    return east, north, up


def enu_to_ecef(
    east: Union[float, np.ndarray],
    north: Union[float, np.ndarray],
    up: Union[float, np.ndarray],
    lat0_deg: float,
    lon0_deg: float,
    alt0_m: float
) -> Tuple[Union[float, np.ndarray], Union[float, np.ndarray], Union[float, np.ndarray]]:
    """
    Convert local ENU coordinates (east, north, up) back to ECEF coordinates (X, Y, Z).
    """
    x0, y0, z0 = geodetic_to_ecef(lat0_deg, lon0_deg, alt0_m)

    lat0_rad = np.radians(lat0_deg)
    lon0_rad = np.radians(lon0_deg)

    sin_lat0 = np.sin(lat0_rad)
    cos_lat0 = np.cos(lat0_rad)
    sin_lon0 = np.sin(lon0_rad)
    cos_lon0 = np.cos(lon0_rad)

    dx = -sin_lon0 * east - sin_lat0 * cos_lon0 * north + cos_lat0 * cos_lon0 * up
    dy = cos_lon0 * east - sin_lat0 * sin_lon0 * north + cos_lat0 * sin_lon0 * up
    dz = cos_lat0 * north + sin_lat0 * up

    x = x0 + dx
    y = y0 + dy
    z = z0 + dz

    return x, y, z


def geodetic_to_enu(
    lat_deg: Union[float, np.ndarray],
    lon_deg: Union[float, np.ndarray],
    alt_m: Union[float, np.ndarray],
    lat0_deg: float,
    lon0_deg: float,
    alt0_m: float
) -> Tuple[Union[float, np.ndarray], Union[float, np.ndarray], Union[float, np.ndarray]]:
    """
    High-level end-to-end transformation:
    Geodetic WGS84 (Lat, Lon, Alt) -> Local Cartesian ENU (East, North, Up) in meters.
    """
    x, y, z = geodetic_to_ecef(lat_deg, lon_deg, alt_m)
    return ecef_to_enu(x, y, z, lat0_deg, lon0_deg, alt0_m)


def enu_to_geodetic(
    east: Union[float, np.ndarray],
    north: Union[float, np.ndarray],
    up: Union[float, np.ndarray],
    lat0_deg: float,
    lon0_deg: float,
    alt0_m: float
) -> Tuple[Union[float, np.ndarray], Union[float, np.ndarray], Union[float, np.ndarray]]:
    """
    High-level inverse transformation:
    Local Cartesian ENU (East, North, Up) in meters -> Geodetic WGS84 (Lat, Lon, Alt).
    """
    x, y, z = enu_to_ecef(east, north, up, lat0_deg, lon0_deg, alt0_m)
    return ecef_to_geodetic(x, y, z)


def haversine_distance_m(lat1: float, lon1: float, lat2: float, lon2: float) -> float:
    """
    Great-circle distance between two points on the spherical Earth in meters.
    """
    r = 6371000.0  # Earth radius in meters
    phi1, phi2 = math.radians(lat1), math.radians(lat2)
    delta_phi = math.radians(lat2 - lat1)
    delta_lambda = math.radians(lon2 - lon1)

    a = math.sin(delta_phi / 2.0) ** 2 + math.cos(phi1) * math.cos(phi2) * (math.sin(delta_lambda / 2.0) ** 2)
    c = 2.0 * math.atan2(math.sqrt(a), math.sqrt(1.0 - a))
    return r * c


def euclidean_distance_3d(
    p1: Tuple[float, float, float],
    p2: Tuple[float, float, float]
) -> float:
    """
    Calculate 3D Euclidean distance between two points (x, y, z) in meters.
    """
    return math.sqrt(
        (p1[0] - p2[0]) ** 2 +
        (p1[1] - p2[1]) ** 2 +
        (p1[2] - p2[2]) ** 2
    )
