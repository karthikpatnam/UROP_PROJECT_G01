"""
AMOVFLY Real UAV Data Engineering Package for FANET Clustering Research.
"""

from data_engineering.coordinate_transforms import (
    geodetic_to_ecef,
    ecef_to_geodetic,
    ecef_to_enu,
    enu_to_ecef,
    geodetic_to_enu,
    enu_to_geodetic,
    haversine_distance_m,
    euclidean_distance_3d,
)
from data_engineering.ingestion import (
    compute_file_sha256,
    verify_file_integrity,
    load_provenance,
    load_selected_flights_config,
    load_raw_flight_csv,
)
from data_engineering.preprocessing import (
    preprocess_flight_dataframe,
    STANDARDIZED_COLUMNS,
)
from data_engineering.synchronization import (
    synchronize_flight_pair,
)
from data_engineering.validation import (
    validate_trajectory_dataframe,
    validate_synchronized_pair,
)

__all__ = [
    "geodetic_to_ecef",
    "ecef_to_geodetic",
    "ecef_to_enu",
    "enu_to_ecef",
    "geodetic_to_enu",
    "enu_to_geodetic",
    "haversine_distance_m",
    "euclidean_distance_3d",
    "compute_file_sha256",
    "verify_file_integrity",
    "load_provenance",
    "load_selected_flights_config",
    "load_raw_flight_csv",
    "preprocess_flight_dataframe",
    "synchronize_flight_pair",
    "validate_trajectory_dataframe",
    "validate_synchronized_pair",
    "STANDARDIZED_COLUMNS",
]
