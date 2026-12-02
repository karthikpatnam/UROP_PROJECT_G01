# PHASE 4.1 — Statistical Analysis Plan, Hypothesis Testing & Reporting Standards

**Project:** *"An Efficient QoS-Aware Hybrid PSO–ML Framework for Adaptive Cluster Head Selection in Flying Ad-Hoc Networks (FANETs)"*  
**Document ID:** `PHASE4_1_STATISTICAL_ANALYSIS_PLAN.md`  
**Phase:** 4.1 — Scientific Design Corrections & Readiness Audit  
**Status:** **RESEARCH & DESIGN ONLY — ZERO CODE MODIFICATIONS**

---

## 1. Executive Summary & Experimental Unit Definition

A critical scientific error in network simulation studies is conflating packet-level observations ($N > 10,000$ packets) with independent experimental samples. In a single simulation run, individual packets share the same channel fading conditions, queue states, and node positions; treating them as independent degrees of freedom inflates sample size artificially, producing false $p < 0.0001$ claims.

### Strict Experimental Unit Definition:
- **The Independent Experimental Unit ($\mathcal{U}$):** Strictly defined as **one complete simulation run of a scenario executed under an independent pseudo-random generator seed ($\text{Seed}_k$)**.
- All performance metrics (PDR, Mean Delay, Throughput, CH Lifetime) are aggregated to a **single summary scalar per simulation run**.
- For $N_{\text{seeds}} = 10$, the statistical sample size is strictly **$N = 10$**, not the number of packets transmitted.

---

## 2. Seed Protocol & Paired Experimental Design

To maximize statistical power while controlling for trajectory and channel variance, all algorithm comparisons are strictly **paired by seed**:

```
+----------------------------------------------------------------------------------------------------+
|                                    PAIRED SEED EXPERIMENTAL DESIGN                                 |
+----------------------------------------------------------------------------------------------------+

  Random Seed Protocol for Scenario S_k (Seed_i \in {Seed_1, Seed_2, ..., Seed_N})
  
  For each Seed_i:
    1. Generate deterministic 3D mobility trace (.trace) using Seed_i.
    2. Configure NS-3 wireless channel fading and backoff using Seed_i.
    
    Then, execute all competitive algorithms over the IDENTICAL physical realization:
    - Run Baseline 0 (Random)   ---> Measure: Metric_Random(Seed_i)
    - Run Baseline 1 (HEC)      ---> Measure: Metric_HEC(Seed_i)
    - Run Baseline 2 (MOBIC)    ---> Measure: Metric_MOBIC(Seed_i)
    - Run Baseline 3 (Std PSO)  ---> Measure: Metric_StdPSO(Seed_i)
    - Run Proposed Hybrid       ---> Measure: Metric_Proposed(Seed_i)
    
  Compute Paired Differences:
    D_i = Metric_Proposed(Seed_i) - Metric_Baseline(Seed_i)
+----------------------------------------------------------------------------------------------------+
```

### Staged Sample Size Progression:
- **Exploratory Pilot Phase (Phase 5 MVE & Initial Tuning):** $N = 5$ independent seeds. Used for rapid debugging, verifying pipeline stability, and initial hyperparameter sweeps.
- **Confirmatory Benchmarking Phase (Final Research Paper):** $N = 10$ independent seeds per scenario. Provides sufficient statistical power for paired tests while keeping computational cost manageable for student resources.

---

## 3. Confidence Interval Estimation

For any evaluated performance metric $X$, report the sample mean $\bar{X}$, sample standard deviation $s$, and the two-sided **$95\%$ Confidence Interval** computed via Student’s $t$-distribution:

$$\text{CI}_{95\%} = \bar{X} \pm t_{\alpha/2, \nu} \cdot \frac{s}{\sqrt{N}}$$

where:
- $\nu = N - 1$ degrees of freedom.
- For $N = 10$, the critical value is $t_{0.025, 9} = \mathbf{2.262}$.
- For $N = 5$, the critical value is $t_{0.025, 4} = \mathbf{2.776}$.

---

## 4. Formal Hypothesis Testing Protocol

### 4.1 Hypotheses Definition
For each baseline $B \in \{\text{Random}, \text{HEC}, \text{MOBIC}, \text{Standard PSO}\}$:
- **Null Hypothesis ($H_0$):** There is no difference in the true mean performance between the proposed hybrid framework and baseline $B$:
  $$H_0: \mu_{\text{Proposed}} - \mu_B = 0$$
- **Alternative Hypothesis ($H_1$):** The proposed hybrid framework delivers superior performance:
  $$H_1: \mu_{\text{Proposed}} - \mu_B > 0 \quad (\text{for PDR, Throughput, CH Lifetime})$$
  $$H_1: \mu_{\text{Proposed}} - \mu_B < 0 \quad (\text{for End-to-End Delay})$$

### 4.2 Test Selection Protocol
1. **Normality Test on Differences:** Apply the **Shapiro-Wilk test** ($\alpha = 0.05$) to the vector of paired differences $\mathbf{D} = \{D_1, D_2, \dots, D_N\}$.
2. **Parametric Path (Normal Differences):** If $p_{\text{Shapiro}} \ge 0.05$, execute the **Paired Student’s t-test**:
   $$t = \frac{\bar{D}}{s_D / \sqrt{N}}, \quad \text{df} = N - 1$$
3. **Non-Parametric Path (Non-Normal Differences):** If $p_{\text{Shapiro}} < 0.05$, execute the **Wilcoxon Signed-Rank Test** (evaluates median difference of ranks without assuming normality).
4. **Significance Threshold:** $\alpha = 0.01$ ($p < 0.01$ required to reject $H_0$).

---

## 5. Multiple Comparisons Correction & Effect Size

### 5.1 Multiple Testing Correction
Because the proposed framework is evaluated against multiple baselines simultaneously, uncorrected testing inflates Family-Wise Error Rate (FWER).
- **Correction Method:** Enforce the **Benjamini-Hochberg (BH) False Discovery Rate (FDR)** procedure across all baseline comparisons for each metric:
  $$p_{(k)} \le \frac{k}{M} \cdot Q, \quad Q = 0.05, \; M = 4 \text{ baselines}$$
  This prevents spurious claims of statistical significance without the excessive conservatism of Bonferroni.

### 5.2 Effect Size Quantification (Cohen’s $d_z$)
Statistical significance ($p < 0.01$) merely confirms that an observed difference is unlikely due to random chance; it does not prove that the gain is substantial. We calculate **Cohen’s $d_z$ for paired samples**:

$$d_z = \frac{\bar{D}}{s_D}$$

#### Scientific Interpretation Guidelines:
- $|d_z| < 0.2$: Negligible effect (statistically detectable, but practically insignificant).
- $0.2 \le |d_z| < 0.5$: Small effect.
- $0.5 \le |d_z| < 0.8$: Medium effect.
- $|d_z| \ge 0.8$: **Large, publication-grade effect size**.

---

## 6. Distinguishing Significance Tiers

All reporting in presentations and draft manuscripts must distinguish three levels of evaluation:

| Tier | Evaluation Question | Verification Standard |
|---|---|---|
| **1. Statistical Significance** | Is the observed improvement reproducible across seeds? | Paired $t$-test / Wilcoxon test with Benjamini-Hochberg correction ($p < 0.01$). |
| **2. Effect Size** | How large is the improvement relative to run-to-run noise? | Cohen’s $d_z \ge 0.80$ (Standardized mean difference). |
| **3. Practical / Operational Significance** | Does the improvement matter to UAV mission operations? | Pre-defined physical thresholds: $\Delta\text{PDR} \ge +5.0\%$, $\Delta\text{Delay} \le -50\text{ ms}$, $\Delta\text{Lifetime} \ge +5.0\text{ s}$. |

---

## 7. Outlier Handling & Raw Data Retention Standards

### 7.1 Objective Outlier Handling Rules
- **No Cherry-Picking:** Modifying or deleting simulation runs that yield poor results is strictly forbidden.
- **Valid Exclusion Criteria:** A simulation run may be discarded **only if**:
  1. The NS-3 simulation process crashed or exited with a non-zero exit code.
  2. The trace file was corrupted due to a host disk I/O failure.
- If an outlier occurs under valid execution, it **must be retained** and reported. Both full-sample statistics and median/interquartile ranges must be presented.

### 7.2 Raw Data Preservation Standard
To ensure 100% peer-review reproducibility, Phase 5 execution must serialize and commit raw data files:
- `raw_simulation_runs.csv`: Contains one row per simulation run with columns `[scenario_id, seed, algorithm, pdr, mean_delay, p95_delay, throughput, ch_lifetime, energy_j, runtime_s]`.
- All statistical tests must be script-generated directly from this raw file using a version-controlled Python script (`verify_statistics.py`).
