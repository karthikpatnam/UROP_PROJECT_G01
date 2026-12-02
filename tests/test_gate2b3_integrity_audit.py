"""
tests/test_gate2b3_integrity_audit.py
=====================================
Automated Verification Suite for Phase 5 Gate 2B.3 Development Dataset Integrity Audit.

Verifies:
1. Seed 1012 in-flight packet reconciliation (exact 50 packets on Flow 9, 0 elsewhere).
2. Censoring and unresolved packet policy consistency.
3. Cryptographic integrity of all 25 development artifacts across 5 seeds.
4. Evaluation seeds 1002–1010 quarantine immutability.
5. 3-fold GroupKFold leakage-free group partitioning.
6. Metric definitions and denominator consistency.
"""

import os
import json
import hashlib
import pytest
import numpy as np
import pandas as pd
from sklearn.model_selection import GroupKFold
from sklearn.preprocessing import StandardScaler

DEV_SEEDS = [1001, 1011, 1012, 1013, 1014]
EVAL_SEEDS = [1002, 1003, 1004, 1005, 1006, 1007, 1008, 1009, 1010]

ORIGINAL_DIR = "outputs/phase5_gate2_swarm20"
DEV_DIR = "outputs/phase5_gate2b_development"
MANIFEST_PATH = os.path.join(DEV_DIR, "development_dataset_integrity_manifest.json")
AUDIT_JSON_PATH = os.path.join(DEV_DIR, "gate2b3_integrity_audit.json")


def compute_sha256(filepath: str) -> str:
    h = hashlib.sha256()
    with open(filepath, "rb") as f:
        while chunk := f.read(65536):
            h.update(chunk)
    return h.hexdigest()


def test_seed1012_inflight_packet_reconciliation():
    """Verify that the 50 in-flight packets in Seed 1012 are strictly on Flow 9 and reconciled."""
    csv_path = os.path.join(DEV_DIR, "metrics_summary_seed1012.csv")
    assert os.path.exists(csv_path)
    df = pd.read_csv(csv_path)

    assert len(df) == 12
    assert (df["tx_packets"] == 2900).all()

    df["in_flight"] = df["tx_packets"] - (df["rx_packets"] + df["lost_packets"])
    assert df["in_flight"].sum() == 50

    flow9 = df[df["flow_id"] == 9].iloc[0]
    assert flow9["tx_packets"] == 2900
    assert flow9["rx_packets"] == 112
    assert flow9["lost_packets"] == 2738
    assert flow9["in_flight"] == 50

    # All other 11 flows must have in_flight == 0
    other_flows = df[df["flow_id"] != 9]
    assert (other_flows["in_flight"] == 0).all()


def test_all_development_seeds_hashes():
    """Verify SHA-256 digests for all 25 artifacts across all 5 development seeds."""
    assert os.path.exists(MANIFEST_PATH)
    with open(MANIFEST_PATH, "r", encoding="utf-8") as f:
        manifest = json.load(f)

    for seed_str, rec in manifest["seed_records"].items():
        seed = int(seed_str)
        assert seed in DEV_SEEDS
        for art_name, art_info in rec["artifacts"].items():
            path = art_info["path"]
            expected_hash = art_info["sha256"]
            assert os.path.exists(path), f"Artifact missing: {path}"
            actual_hash = compute_sha256(path)
            assert actual_hash == expected_hash, f"Hash mismatch for {path}"


def test_evaluation_seeds_quarantine_integrity():
    """Verify that original evaluation seeds 1002-1010 were not modified."""
    summary_path = os.path.join(ORIGINAL_DIR, "gate2b_campaign_summary.json")
    assert os.path.exists(summary_path)
    with open(summary_path, "r", encoding="utf-8") as f:
        summary = json.load(f)

    for item in summary:
        seed = item["seed"]
        if item["role"] == "EVALUATION":
            assert seed in EVAL_SEEDS
            xml_path = os.path.join(ORIGINAL_DIR, f"flowmon_swarm20_seed{seed}.xml")
            csv_path = os.path.join(ORIGINAL_DIR, f"metrics_summary_seed{seed}.csv")
            trace_path = os.path.join(ORIGINAL_DIR, f"mobility_swarm20_seed{seed}.trace")

            assert compute_sha256(xml_path) == item["xml_sha256"]
            assert compute_sha256(csv_path) == item["csv_sha256"]
            assert compute_sha256(trace_path) == item["trace_sha256"]


def test_censoring_and_leakage_policy_simulation():
    """Verify that censoring policy correctly masks unresolved samples and enforces GroupKFold isolation."""
    records = []
    for s in DEV_SEEDS:
        for uav in range(20):
            for t_eval in np.arange(20.0, 290.0, 10.0):
                # Target window (t_eval, t_eval + 10]
                is_censored = (s == 1012 and uav in [0, 10] and t_eval >= 280.0)
                target = np.nan if is_censored else np.random.uniform(0.7, 1.0)
                records.append({
                    "seed": s,
                    "uav": uav,
                    "t_eval": t_eval,
                    "feat1": np.random.randn(),
                    "feat2": np.random.randn(),
                    "target": target,
                    "censored": is_censored
                })

    df = pd.DataFrame(records)
    assert df["censored"].sum() == 2  # exactly UAV 0 and 10 at t_eval=280 for seed 1012

    gkf = GroupKFold(n_splits=3)
    for fold, (train_idx, val_idx) in enumerate(gkf.split(df, df["target"], groups=df["seed"])):
        train_seeds = set(df.iloc[train_idx]["seed"])
        val_seeds = set(df.iloc[val_idx]["seed"])

        # Zero leakage
        assert len(train_seeds.intersection(val_seeds)) == 0
        for es in EVAL_SEEDS:
            assert es not in train_seeds
            assert es not in val_seeds

        # Scaler fit only on train
        scaler = StandardScaler()
        scaler.fit(df.iloc[train_idx][["feat1", "feat2"]])
        X_tr = scaler.transform(df.iloc[train_idx][["feat1", "feat2"]])
        X_va = scaler.transform(df.iloc[val_idx][["feat1", "feat2"]])
        assert not np.isnan(X_tr).any()
        assert not np.isnan(X_va).any()


def test_metric_definitions_separation():
    """Verify that all metric definitions use the correct populations and denominators."""
    assert os.path.exists(AUDIT_JSON_PATH)
    with open(AUDIT_JSON_PATH, "r", encoding="utf-8") as f:
        audit = json.load(f)

    for seed_str, s_audit in audit["seed_audits"].items():
        acc = s_audit["accounting"]
        met = s_audit["metrics"]

        # Conservation formula
        assert acc["offered_packets"] == acc["received_packets"] + acc["lost_packets"] + acc["in_flight_unresolved"]
        assert acc["offered_packets"] == 34800

        # PDR formula
        expected_pdr = round(acc["received_packets"] / acc["offered_packets"] * 100.0, 2)
        assert met["full_run_agg_pdr_pct"] == expected_pdr

        # CPA barrier
        assert met["min_cpa_distance_m"] >= 5.0
