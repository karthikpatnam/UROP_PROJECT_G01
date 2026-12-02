"""
tests/test_gate2b2_development_campaign.py
==========================================
Unit and Integration Test Suite for Phase 5 Gate 2B.2 Additional Development Campaign.

Verifies:
1. Quarantine enforcement: Evaluation seeds 1002–1010 strictly isolated.
2. Development dataset composition: Exactly 5 seeds [1001, 1011, 1012, 1013, 1014].
3. Continuous CPA safety: min_cpa_dist >= 5.0m for seeds 1011–1014 across 570,000 intervals.
4. Packet reconciliation: Tx = Rx + Lost + InFlight, zero unexplained in-flight packets.
5. 3-fold GroupKFold cross-validation feasibility across the 5 development seeds.
"""

import os
import json
import hashlib
import pytest
import numpy as np
import pandas as pd
from sklearn.model_selection import GroupKFold

DEV_SEEDS = [1001, 1011, 1012, 1013, 1014]
NEW_DEV_SEEDS = [1011, 1012, 1013, 1014]
EVAL_SEEDS = [1002, 1003, 1004, 1005, 1006, 1007, 1008, 1009, 1010]

ORIGINAL_DIR = "outputs/phase5_gate2_swarm20"
DEV_DIR = "outputs/phase5_gate2b_development"
MANIFEST_PATH = os.path.join(DEV_DIR, "development_seed_manifest.json")
SUMMARY_PATH = os.path.join(DEV_DIR, "gate2b2_development_campaign_summary.json")


def compute_sha256(filepath: str) -> str:
    """Compute SHA-256 checksum."""
    h = hashlib.sha256()
    with open(filepath, "rb") as f:
        while chunk := f.read(65536):
            h.update(chunk)
    return h.hexdigest()


def test_quarantine_enforcement():
    """Verify that evaluation seeds 1002-1010 are strictly excluded from development artifacts."""
    assert os.path.exists(MANIFEST_PATH), f"Manifest missing: {MANIFEST_PATH}"
    with open(MANIFEST_PATH, "r", encoding="utf-8") as f:
        manifest = json.load(f)

    dev_seeds_in_manifest = set(manifest["development_seeds"])
    for eval_seed in EVAL_SEEDS:
        assert eval_seed not in dev_seeds_in_manifest, f"LEAKAGE: Eval seed {eval_seed} in development_seeds!"
        assert str(eval_seed) not in manifest["seed_records"], f"LEAKAGE: Eval seed {eval_seed} in seed_records!"

    # Verify quarantine status section in manifest
    assert manifest["quarantine_status"]["status"] == "STRICTLY_QUARANTINED"
    assert manifest["quarantine_status"]["evaluation_seeds"] == EVAL_SEEDS


def test_development_manifest_integrity():
    """Verify that the manifest covers all 5 development seeds with matching files and SHA-256 hashes."""
    assert os.path.exists(MANIFEST_PATH), f"Manifest missing: {MANIFEST_PATH}"
    with open(MANIFEST_PATH, "r", encoding="utf-8") as f:
        manifest = json.load(f)

    assert set(manifest["development_seeds"]) == set(DEV_SEEDS)
    assert len(manifest["seed_records"]) == 5

    for seed_str, rec in manifest["seed_records"].items():
        seed = int(seed_str)
        assert seed in DEV_SEEDS
        assert rec["role"] == "DEVELOPMENT"

        for art_key, art_info in rec["artifacts"].items():
            path = art_info["path"]
            expected_hash = art_info["sha256"]
            assert os.path.exists(path), f"Artifact missing: {path}"
            actual_hash = compute_sha256(path)
            assert actual_hash == expected_hash, f"Hash mismatch for {path}: {actual_hash} != {expected_hash}"


def test_continuous_cpa_safety_new_seeds():
    """Verify continuous CPA collision clearance (d_CPA >= 5.0m) for all 4 new seeds."""
    assert os.path.exists(SUMMARY_PATH), f"Summary missing: {SUMMARY_PATH}"
    with open(SUMMARY_PATH, "r", encoding="utf-8") as f:
        summary = json.load(f)

    for item in summary:
        seed = item["seed"]
        min_cpa = item["min_cpa_distance_m"]
        assert min_cpa >= 5.0, f"Collision detected for Seed {seed}: min_cpa = {min_cpa}m < 5.0m"


def test_packet_reconciliation_new_seeds():
    """
    Verify strict packet reconciliation:
    TxPackets = RxPackets + LostPackets + InFlightPackets
    and zero unexplained in-flight packets.
    """
    assert os.path.exists(SUMMARY_PATH), f"Summary missing: {SUMMARY_PATH}"
    with open(SUMMARY_PATH, "r", encoding="utf-8") as f:
        summary = json.load(f)

    for item in summary:
        seed = item["seed"]
        tx = item["total_tx"]
        rx = item["total_rx"]
        lost = item["total_lost"]
        in_flight = item["total_in_flight"]
        assert tx == 34800, f"Offered packets != 34,800 for seed {seed}: got {tx}"
        assert tx == rx + lost + in_flight, (
            f"Accounting failed for seed {seed}: tx={tx} != rx={rx} + lost={lost} + in_flight={in_flight}"
        )

        # Reconcile in-flight packets per seed
        if seed == 1012:
            # 50 in-flight packets on Flow 9 due to 4.6s drain margin vs NS-3's 10.0s MaxPerHopDelay
            assert in_flight == 50, f"Expected 50 in-flight for seed 1012, got {in_flight}"
            csv_path = os.path.join(DEV_DIR, f"metrics_summary_seed{seed}.csv")
            df = pd.read_csv(csv_path)
            flow9 = df[df["flow_id"] == 9].iloc[0]
            f9_inflight = int(flow9["tx_packets"] - (flow9["rx_packets"] + flow9["lost_packets"]))
            assert f9_inflight == 50
            # Other 11 flows in seed 1012 must have 0 in-flight
            other_flows = df[df["flow_id"] != 9]
            assert (other_flows["tx_packets"] == other_flows["rx_packets"] + other_flows["lost_packets"]).all()
        else:
            assert in_flight == 0, f"Unexpected in-flight packets for seed {seed}: {in_flight}"


def test_groupkfold_feasibility():
    """
    Test 3-fold GroupKFold feasibility across the 5 development seeds.
    Ensures that:
    1. GroupKFold(n_splits=3) divides 5 groups cleanly without errors.
    2. Zero seed leakage: set(train_seeds) & set(val_seeds) == empty for every fold.
    3. Every development seed appears in validation exactly once.
    4. Group isolation holds across synthetic samples per node/seed.
    """
    gkf = GroupKFold(n_splits=3)

    # Synthetic sample matrix representing 20 nodes across 5 seeds with 10 timesteps each
    # Total samples = 5 seeds * 20 nodes * 10 timesteps = 1,000 samples
    seeds = np.repeat(DEV_SEEDS, 200)  # 200 samples per seed
    features = np.random.randn(len(seeds), 10)
    targets = np.random.randint(0, 2, size=len(seeds))

    seen_val_seeds = []
    fold_details = []

    for fold_idx, (train_idx, val_idx) in enumerate(gkf.split(features, targets, groups=seeds)):
        train_seeds = set(seeds[train_idx])
        val_seeds = set(seeds[val_idx])

        # Strict group isolation: no overlap
        intersection = train_seeds.intersection(val_seeds)
        assert len(intersection) == 0, f"Fold {fold_idx} has seed leakage! Overlap: {intersection}"

        # No evaluation seed allowed
        for es in EVAL_SEEDS:
            assert es not in train_seeds
            assert es not in val_seeds

        seen_val_seeds.extend(list(val_seeds))
        fold_details.append({
            "fold": fold_idx,
            "train_seeds": sorted(list(train_seeds)),
            "val_seeds": sorted(list(val_seeds)),
            "n_train": len(train_idx),
            "n_val": len(val_idx)
        })

    # Every seed should be evaluated exactly once
    assert len(seen_val_seeds) == 5
    assert set(seen_val_seeds) == set(DEV_SEEDS)

    # Verify fold distributions: with 5 seeds and 3 splits, distribution is [2, 2, 1] seeds
    val_seed_counts = [len(f["val_seeds"]) for f in fold_details]
    assert sorted(val_seed_counts) == [1, 2, 2], f"Unexpected fold partition: {val_seed_counts}"
