"""
Dataset Ingestion Module for AMOVFLY Real UAV Data.

Handles immutable loading of raw files, checksum validation against provenance,
and data acquisition bookkeeping.
"""

import hashlib
import json
import os
from typing import Dict, Any, Optional
import pandas as pd


def compute_file_sha256(filepath: str) -> str:
    """Compute SHA-256 hash of a file."""
    sha256 = hashlib.sha256()
    with open(filepath, "rb") as f:
        while chunk := f.read(65536):
            sha256.update(chunk)
    return sha256.hexdigest()


def verify_file_integrity(filepath: str, expected_sha256: str) -> bool:
    """Verify that file matches expected SHA-256 hash."""
    actual_hash = compute_file_sha256(filepath)
    if actual_hash.lower() != expected_sha256.lower():
        raise ValueError(
            f"Integrity check failed for {filepath}!\n"
            f"Expected SHA-256: {expected_sha256}\n"
            f"Actual SHA-256:   {actual_hash}"
        )
    return True


def load_provenance(provenance_path: str = "data/metadata/provenance.json") -> Dict[str, Any]:
    """Load provenance metadata."""
    if not os.path.exists(provenance_path):
        raise FileNotFoundError(f"Provenance file not found at: {provenance_path}")
    with open(provenance_path, "r", encoding="utf-8") as f:
        return json.load(f)


def load_selected_flights_config(config_path: str = "data/metadata/selected_flights.json") -> Dict[str, Any]:
    """Load selected flights configuration."""
    if not os.path.exists(config_path):
        raise FileNotFoundError(f"Flight selection configuration not found at: {config_path}")
    with open(config_path, "r", encoding="utf-8") as f:
        return json.load(f)


def load_raw_flight_csv(
    filepath: str,
    expected_sha256: Optional[str] = None,
    verify_checksum: bool = True
) -> pd.DataFrame:
    """
    Load raw flight CSV file while verifying its cryptographic hash.
    Ensures raw data remains immutable and unaltered.
    """
    if not os.path.exists(filepath):
        raise FileNotFoundError(f"Raw flight file does not exist: {filepath}")

    if verify_checksum:
        if expected_sha256 is None:
            # Try to lookup in provenance
            prov_file = "data/metadata/provenance.json"
            if os.path.exists(prov_file):
                prov = load_provenance(prov_file)
                base = os.path.basename(filepath)
                if base in prov.get("files", {}):
                    expected_sha256 = prov["files"][base]["sha256"]

        if expected_sha256:
            verify_file_integrity(filepath, expected_sha256)

    # Read CSV without modifying source file
    df = pd.read_csv(filepath)
    return df
