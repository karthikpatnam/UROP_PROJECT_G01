import glob, os, sys
sys.path.insert(0, ".")
import pandas as pd
import numpy as np
from data_engineering.generate_track_b_mobility import validate_mobility_dataframe

cpa_records = []
for seed in range(1001, 1011):
    f_long = f'outputs/phase5_gate2_swarm20/mobility_swarm20_seed{seed}_long.csv'
    df = pd.read_csv(f_long)
    res = validate_mobility_dataframe(df)
    cpa_records.append({
        'seed': seed,
        'min_cpa_m': res['min_cpa_dist_m'],
        'min_cpa_time_s': res['min_cpa_timestamp_s'],
        'min_cpa_pair': res['min_cpa_pair'],
        'cpa_violations': res['cpa_violations_count'],
        'pass': res['cpa_separation_pass']
    })
    print(f"Seed {seed}: Min CPA = {res['min_cpa_dist_m']:6.3f}m at t={res['min_cpa_timestamp_s']:6.2f}s, Pair {res['min_cpa_pair']} | Violations: {res['cpa_violations_count']} | PASS: {res['cpa_separation_pass']}")

df_cpa = pd.DataFrame(cpa_records)
min_row = df_cpa.loc[df_cpa['min_cpa_m'].idxmin()]
print('='*70)
print(f"GLOBAL MINIMUM CPA: {min_row['min_cpa_m']:.4f}m in Seed {int(min_row['seed'])} at t={min_row['min_cpa_time_s']:.2f}s, Pair {min_row['min_cpa_pair']}")
print(f"All seeds satisfy 5.0m safety threshold: {df_cpa['pass'].all()}")
