"""
scripts/run_phase5_gate2b_campaign.py
=====================================
Automated Execution Orchestrator for Phase 5 Gate 2B Track B Simulation Campaign.

Configuration & Protocol:
- 10 Deterministic Seeds:
    Seed 1001: Development-Only (Pilot / Reference)
    Seeds 1002 - 1010: Reserved for Final Evaluation (N=9)
- Swarm: 20 UAVs in 2 Sub-Swarms of 10 nodes (RPGM-GM model).
- Radio: IEEE 802.11p OCB (10 MHz BW, 5.890 GHz, 21 dBm Tx, QPSK 1/2, 6 Mbps).
- Routing: AODV Multi-Hop.
- Traffic: 12 Unicast CBR Telemetry Flows (8 intra-cluster, 4 inter-cluster), 256 B, 10 Hz.
- Application Staggering: staggerApps=true (50 ms inter-flow offset).
- Evaluation Window: [10.0, 295.0] s steady-state window, 300.0 s total simulation duration.
- Packet Volume: Exactly 2,900 packets per flow (34,800 packets total offered per seed).
"""

import os
import sys
import time
import json
import hashlib
import subprocess
from typing import Dict, List, Any
import numpy as np
import pandas as pd

# Ensure repository root is on sys.path
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))

from data_engineering.generate_track_b_mobility import (
    RPGMGMMobilityGenerator,
    validate_mobility_dataframe,
    export_ns2_trace_swarm20
)
from implementations.resources.ns3_helper import FlowMonitorParser


SEEDS = [1001, 1002, 1003, 1004, 1005, 1006, 1007, 1008, 1009, 1010]
DEV_SEED = 1001
EVAL_SEEDS = [1002, 1003, 1004, 1005, 1006, 1007, 1008, 1009, 1010]
OUTPUT_DIR = "outputs/phase5_gate2_swarm20"
SIM_TIME = 300.0


def compute_sha256(filepath: str) -> str:
    """Compute SHA-256 checksum of a file."""
    h = hashlib.sha256()
    with open(filepath, "rb") as f:
        while chunk := f.read(65536):
            h.update(chunk)
    return h.hexdigest()


def generate_all_mobility(seeds: List[int], output_dir: str) -> Dict[int, Dict[str, Any]]:
    """Generates and validates RPGM-GM mobility traces for all seeds."""
    print("=" * 80)
    print(f"STEP 1: GENERATING 3D RPGM-GM MOBILITY TRACES ({len(seeds)} SEEDS)")
    print("=" * 80)
    os.makedirs(output_dir, exist_ok=True)
    mobility_meta = {}

    for seed in seeds:
        tag = "[DEV]" if seed == DEV_SEED else "[EVAL]"
        print(f"\n>>> Generating Mobility for Seed {seed} {tag}...")
        t0 = time.time()
        gen = RPGMGMMobilityGenerator(seed=seed, duration=SIM_TIME, dt=0.1)
        df_long, df_wide = gen.generate()
        gen_time = time.time() - t0

        print(f"    Running automated validation suite (569,810 pair-intervals, continuous CPA)...")
        t_val = time.time()
        val_res = validate_mobility_dataframe(df_long)
        val_time = time.time() - t_val

        assert val_res["all_checks_passed"], f"Validation FAILED for Seed {seed}!"
        print(f"    [PASS] All validation checks passed in {val_time:.1f}s (Min CPA: {val_res['min_cpa_dist_m']:.3f}m >= 5.0m).")

        # Export files
        csv_long_path = os.path.join(output_dir, f"mobility_swarm20_seed{seed}_long.csv")
        csv_wide_path = os.path.join(output_dir, f"mobility_swarm20_seed{seed}.csv")
        trace_path = os.path.join(output_dir, f"mobility_swarm20_seed{seed}.trace")

        df_long.to_csv(csv_long_path, index=False)
        df_wide.to_csv(csv_wide_path, index=False)
        export_ns2_trace_swarm20(df_long, trace_path)

        hash_trace = compute_sha256(trace_path)
        hash_wide = compute_sha256(csv_wide_path)
        hash_long = compute_sha256(csv_long_path)

        mobility_meta[seed] = {
            "seed": seed,
            "role": "DEVELOPMENT" if seed == DEV_SEED else "EVALUATION",
            "generation_time_s": round(gen_time, 2),
            "validation_time_s": round(val_time, 2),
            "min_cpa_distance_m": round(val_res["min_cpa_dist_m"], 4),
            "trace_path": trace_path,
            "trace_sha256": hash_trace,
            "csv_wide_sha256": hash_wide,
            "csv_long_sha256": hash_long
        }
        print(f"    Saved NS-2 Trace: {trace_path} (SHA-256: {hash_trace[:16]}...)")

    return mobility_meta


def run_ns3_simulation(seed: int, output_dir: str) -> Dict[str, Any]:
    """Runs one 20-node NS-3 simulation in WSL2."""
    tag = "[DEV]" if seed == DEV_SEED else "[EVAL]"
    print(f"\n>>> Executing NS-3 Simulation for Seed {seed} {tag} ({SIM_TIME}s, 34,800 pkts)...")

    # Paths mapped to WSL
    wsl_trace = f"/mnt/p/UROP_PROJECT_G01/{output_dir}/mobility_swarm20_seed{seed}.trace"
    wsl_xml = f"/mnt/p/UROP_PROJECT_G01/{output_dir}/flowmon_swarm20_seed{seed}.xml"
    wsl_csv = f"/mnt/p/UROP_PROJECT_G01/{output_dir}/metrics_summary_seed{seed}.csv"
    log_path = os.path.join(output_dir, f"sim_seed{seed}.log")

    cmd = (
        f"cd /home/tony/ns-allinone-3.40/ns-3.40 && "
        f"./ns3 run 'scratch/fanet_swarm20_pilot "
        f"--simTime={SIM_TIME} "
        f"--seed={seed} "
        f"--staggerApps=true "
        f"--traceFile={wsl_trace} "
        f"--flowmonXml={wsl_xml} "
        f"--csvSummary={wsl_csv}'"
    )

    t0 = time.time()
    res = subprocess.run(
        ["wsl", "-d", "Ubuntu", "-u", "tony", "bash", "-c", cmd],
        capture_output=True,
        text=True
    )
    wall_time = time.time() - t0

    # Write log
    with open(log_path, "w", encoding="utf-8") as f:
        f.write(f"=== STDOUT ===\n{res.stdout}\n=== STDERR ===\n{res.stderr}\n")

    if res.returncode != 0:
        print(f"    [ERROR] Simulation failed for Seed {seed} with return code {res.returncode}!")
        print(f"    STDERR: {res.stderr[-500:]}")
        sys.exit(1)

    print(f"    [OK] Simulation completed in {wall_time:.1f}s.")
    return {"seed": seed, "wall_time_s": round(wall_time, 2), "log_path": log_path}


def parse_and_validate_seed_results(seed: int, output_dir: str) -> Dict[str, Any]:
    """Parses FlowMonitor XML and CSV summary for a seed."""
    xml_path = os.path.join(output_dir, f"flowmon_swarm20_seed{seed}.xml")
    csv_path = os.path.join(output_dir, f"metrics_summary_seed{seed}.csv")

    assert os.path.exists(xml_path), f"Missing FlowMonitor XML: {xml_path}"
    assert os.path.exists(csv_path), f"Missing summary CSV: {csv_path}"

    parser = FlowMonitorParser(xml_path)
    parsed = parser.parse()
    assert parsed["success"], f"FlowMonitor parsing failed for seed {seed}: {parsed.get('error')}"

    df_summary = pd.read_csv(csv_path)
    assert len(df_summary) == 12, f"Expected 12 flows in CSV, got {len(df_summary)}"
    assert (df_summary["tx_packets"] == 2900).all(), f"Offered packets per flow mismatch for seed {seed}!"

    total_tx = int(df_summary["tx_packets"].sum())
    total_rx = int(df_summary["rx_packets"].sum())
    total_lost = int(df_summary["lost_packets"].sum())
    agg_pdr = (total_rx / total_tx * 100.0) if total_tx > 0 else 0.0

    # Intra-cluster vs Inter-cluster breakdown
    intra = df_summary[df_summary["flow_type"] == "Intra-Cluster"]
    inter = df_summary[df_summary["flow_type"] == "Inter-Cluster"]

    intra_pdr = (intra["rx_packets"].sum() / intra["tx_packets"].sum() * 100.0)
    inter_pdr = (inter["rx_packets"].sum() / inter["tx_packets"].sum() * 100.0)

    mean_delay = float(df_summary[df_summary["rx_packets"] > 0]["mean_delay_ms"].mean())
    mean_jitter = float(df_summary[df_summary["rx_packets"] > 0]["mean_jitter_ms"].mean())
    mean_tput = float(df_summary["throughput_kbps"].mean())

    hash_xml = compute_sha256(xml_path)
    hash_csv = compute_sha256(csv_path)

    return {
        "seed": seed,
        "role": "DEVELOPMENT" if seed == DEV_SEED else "EVALUATION",
        "total_tx": total_tx,
        "total_rx": total_rx,
        "total_lost": total_lost,
        "agg_pdr_pct": round(agg_pdr, 2),
        "intra_pdr_pct": round(intra_pdr, 2),
        "inter_pdr_pct": round(inter_pdr, 2),
        "mean_delay_ms": round(mean_delay, 3),
        "mean_jitter_ms": round(mean_jitter, 3),
        "mean_throughput_kbps": round(mean_tput, 2),
        "xml_sha256": hash_xml,
        "csv_sha256": hash_csv
    }


def main():
    print("=" * 80)
    print("  PHASE 5 GATE 2B: 10-SEED TRACK B SIMULATION CAMPAIGN ORCHESTRATION")
    print("=" * 80)
    print(f"  Total Seeds        : 10 (Development: {DEV_SEED}, Evaluation: {EVAL_SEEDS})")
    print(f"  Output Directory   : {OUTPUT_DIR}")
    print(f"  Simulation Time    : {SIM_TIME} s")
    print("=" * 80)

    # 1. Mobility Generation & Validation
    mob_meta = generate_all_mobility(SEEDS, OUTPUT_DIR)

    # 2. Run Simulations
    print("\n" + "=" * 80)
    print("STEP 2: EXECUTING NS-3 SIMULATIONS (10 SEEDS)")
    print("=" * 80)
    sim_meta = {}
    for seed in SEEDS:
        meta = run_ns3_simulation(seed, OUTPUT_DIR)
        sim_meta[seed] = meta

    # 3. Parse & Validate Results
    print("\n" + "=" * 80)
    print("STEP 3: PARSING FLOWMONITOR METRICS & VERIFYING PROVENANCE")
    print("=" * 80)
    results = []
    for seed in SEEDS:
        res = parse_and_validate_seed_results(seed, OUTPUT_DIR)
        res["generation_time_s"] = mob_meta[seed]["generation_time_s"]
        res["validation_time_s"] = mob_meta[seed]["validation_time_s"]
        res["min_cpa_distance_m"] = mob_meta[seed]["min_cpa_distance_m"]
        res["sim_wall_time_s"] = sim_meta[seed]["wall_time_s"]
        res["trace_sha256"] = mob_meta[seed]["trace_sha256"]
        results.append(res)
        tag = "[DEV]" if seed == DEV_SEED else "[EVAL]"
        print(f"  Seed {seed} {tag:6s} | PDR: {res['agg_pdr_pct']:6.2f}% (Intra: {res['intra_pdr_pct']:6.2f}%, Inter: {res['inter_pdr_pct']:6.2f}%) | Delay: {res['mean_delay_ms']:5.2f}ms | Jitter: {res['mean_jitter_ms']:5.2f}ms | Sim Time: {res['sim_wall_time_s']}s")

    # 4. Save Comprehensive Campaign Summary
    summary_path = os.path.join(OUTPUT_DIR, "gate2b_campaign_summary.json")
    with open(summary_path, "w") as f:
        json.dump(results, f, indent=2)
    print(f"\n[OK] Saved Campaign Summary: {summary_path}")

    # 5. Statistical Distribution across Evaluation Seeds (N=9)
    df_res = pd.DataFrame(results)
    df_eval = df_res[df_res["role"] == "EVALUATION"]

    print("\n" + "=" * 80)
    print("STATISTICAL SUMMARY ACROSS N=9 EVALUATION SEEDS (1002 - 1010)")
    print("=" * 80)
    for metric, label in [
        ("agg_pdr_pct", "Aggregate PDR (%)"),
        ("intra_pdr_pct", "Intra-Cluster PDR (%)"),
        ("inter_pdr_pct", "Inter-Cluster PDR (%)"),
        ("mean_delay_ms", "Mean Latency (ms)"),
        ("mean_jitter_ms", "Mean Jitter (ms)"),
        ("mean_throughput_kbps", "Throughput (kbps)")
    ]:
        vals = df_eval[metric].values
        q25, q75 = np.percentile(vals, [25, 75])
        iqr = q75 - q25
        print(f"  {label:24s}: Mean = {np.mean(vals):6.2f} +/- {np.std(vals):5.2f} | Median = {np.median(vals):6.2f} (IQR = {iqr:5.2f}) | Min = {np.min(vals):6.2f}, Max = {np.max(vals):6.2f}")

    print("=" * 80)
    print("  PHASE 5 GATE 2B EXECUTION COMPLETE — ALL ARTIFACTS VERIFIED")
    print("=" * 80)


if __name__ == "__main__":
    main()
