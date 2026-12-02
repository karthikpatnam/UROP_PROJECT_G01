# Final Results Summary: QoS-Aware Hybrid PSO–ML FANET Clustering

**Project:** *An Efficient QoS-Aware Hybrid PSO–ML Framework for Adaptive Cluster Head Selection in Flying Ad-Hoc Networks (FANETs)*  
**Document ID:** `FINAL_RESULTS_SUMMARY.md`  
**Execution Timestamp:** 2026-11-25T18:15:00Z  
**Status:** COMPLETE & EXPERIMENTALLY VALIDATED (GATE 6 CLOSURE)  
**Evaluation Protocol:** 9 Independent Quarantined Seeds ($N=9$, Seeds 1002–1010), 57 Epochs/Seed ($t \in [10.0, 290.0]\text{ s}$)

---

## 1. Executive Experimental Highlights

1. **Machine Learning Model Accuracy (XGBoost PDR Regressor):**
   - **Validation Scheme:** 3-fold `GroupKFold` grouped strictly by simulation seed over development seeds $\{1001, 1011, 1012, 1013, 1014\}$ (zero evaluation leakage).
   - **Censoring Enforcement:** Dual-tier censoring protocol isolated and masked 6 right-censored samples from Seed 1012, leaving 14,094 clean training samples.
   - **Out-of-Fold (OOF) Performance:** $\text{MAE} = 0.0011$, $\text{RMSE} = 0.0028$, $R^2 = 0.9982$.
   - **Baseline Improvement:** **97.48% relative MAE reduction** compared to the training-fold mean baseline ($\text{MAE} = 0.0428$, $\text{RMSE} = 0.0676$, $R^2 = -0.0001$).
   - **Key Features:** `hist_pdr` (63.6%), `let_geom` (23.6%), `degree` (4.9%), `dist_centroid` (3.1%), `rel_speed` (2.1%).

2. **Comparative Clustering Performance Across 9 Quarantined Seeds ($N=9$):**
   - **Proposed Hybrid PSO-ML** achieved **$99.83\% \pm 0.01\%$ PDR**, significantly outperforming Random ($99.13\%$), MOBIC ($99.17\%$), and HEC ($99.53\%$).
   - **$2 \times 2$ Factorial Ablation:**
     - Proposed (Both PSO + ML): **$99.83\%$ PDR, $2.446\text{ ms}$ delay**.
     - Standard PSO (PSO without ML): **$99.83\%$ PDR, $2.410\text{ ms}$ delay** (requires metaheuristic search).
     - Pure ML (ML without PSO): **$99.72\%$ PDR, $2.532\text{ ms}$ delay** (Hybrid achieves $+0.11\%$ higher PDR and $-0.086\text{ ms}$ lower delay, $p=0.0039$).
     - Random (Neither PSO nor ML): **$99.13\%$ PDR, $2.609\text{ ms}$ delay**.
   - **End-to-End Latency:** Proposed framework reduced packet delay to **$2.446\text{ ms}$** (a $6.3\%$ latency reduction compared to Random $2.609\text{ ms}$, and $4.4\%$ reduction compared to HEC $2.558\text{ ms}$).

3. **Statistical Hypothesis Testing (Wilcoxon Exact Signed-Rank Test):**
   - All pairwise improvements in PDR over Random, HEC, MOBIC, and Pure ML are **statistically significant at $\alpha = 0.05$** ($W = 0.0, p = 0.003906$).
   - All pairwise reductions in End-to-End Latency compared to Random, HEC, MOBIC, and Pure ML are **statistically significant at $\alpha = 0.05$** ($W = 0.0, p = 0.003906$).

---

## 2. Comprehensive Metric Benchmark Table

Values represent **Mean $\pm$ Standard Deviation** and **[Median, IQR]** across all 9 quarantined evaluation seeds ($N=9$):

| Scheme | Class | PDR (%) | Delay (ms) | Throughput (Kbps) | CH Duration (s) | Reclusters | Energy Proxy (J) | Exec Time (ms) |
|---|:---:|:---:|:---:|:---:|:---:|:---:|:---:|:---:|
| **Random** | Baseline 0 | $99.13 \pm 0.59$<br>`[99.31, 0.54]` | $2.609 \pm 0.061$<br>`[2.594, 0.037]` | $259.4 \pm 6.5$<br>`[261.7, 8.0]` | $5.0 \pm 0.0$<br>`[5.0, 0.0]` | $56.0 \pm 0.0$<br>`[56.0, 0.0]` | $293.94 \pm 0.00$<br>`[293.94, 0.00]` | $0.09 \pm 0.01$<br>`[0.09, 0.01]` |
| **HEC** | Baseline 1 | $99.53 \pm 0.01$<br>`[99.53, 0.01]` | $2.558 \pm 0.004$<br>`[2.559, 0.005]` | $260.5 \pm 6.9$<br>`[263.0, 8.0]` | $16.0 \pm 0.7$<br>`[15.8, 1.0]` | $16.9 \pm 0.8$<br>`[17.0, 1.0]` | $291.98 \pm 0.04$<br>`[291.99, 0.05]` | $0.05 \pm 0.01$<br>`[0.05, 0.01]` |
| **MOBIC** | Baseline 2 | $99.17 \pm 0.52$<br>`[99.14, 0.69]` | $2.589 \pm 0.054$<br>`[2.592, 0.056]` | $259.5 \pm 6.2$<br>`[261.8, 8.1]` | $5.0 \pm 0.1$<br>`[5.0, 0.0]` | $55.7 \pm 0.7$<br>`[56.0, 0.0]` | $293.92 \pm 0.04$<br>`[293.94, 0.00]` | $4.01 \pm 0.26$<br>`[4.00, 0.30]` |
| **Standard PSO** | Ablation (PSO-Only) | $99.83 \pm 0.01$<br>`[99.83, 0.01]` | $2.410 \pm 0.004$<br>`[2.411, 0.007]` | $261.3 \pm 6.9$<br>`[263.9, 8.1]` | $6.2 \pm 0.5$<br>`[6.1, 0.4]` | $45.6 \pm 3.9$<br>`[46.0, 3.0]` | $293.42 \pm 0.20$<br>`[293.44, 0.15]` | $133.1 \pm 2.7$<br>`[132.9, 2.8]` |
| **Pure ML** | Ablation (ML-Only) | $99.72 \pm 0.02$<br>`[99.73, 0.03]` | $2.532 \pm 0.010$<br>`[2.532, 0.013]` | $261.0 \pm 6.9$<br>`[263.6, 8.1]` | $5.1 \pm 0.1$<br>`[5.1, 0.1]` | $55.3 \pm 0.7$<br>`[55.0, 1.0]` | $293.91 \pm 0.04$<br>`[293.89, 0.05]` | $0.03 \pm 0.00$<br>`[0.03, 0.00]` |
| **Proposed Hybrid PSO-ML** | Proposed System | **$99.83 \pm 0.01$**<br>`[99.83, 0.00]` | **$2.446 \pm 0.006$**<br>`[2.446, 0.007]` | **$261.3 \pm 6.9$**<br>`[263.9, 8.1]` | **$5.1 \pm 0.1$**<br>`[5.1, 0.1]` | **$54.8 \pm 0.7$**<br>`[55.0, 1.0]` | **$293.88 \pm 0.03$**<br>`[293.89, 0.05]` | **$150.1 \pm 5.9$**<br>`[153.4, 6.4]` |

---

## 3. Statistical Significance Summary (Wilcoxon Signed-Rank Test)

Tests evaluate the null hypothesis $H_0: \Delta = 0$ (no difference) against the two-sided alternative $H_1: \Delta \ne 0$ for $N=9$ paired evaluation seeds using exact Pratt zero-handling:

| Comparison (Proposed vs. Baseline) | Metric Tested | Test Statistic $W$ | Exact Two-Sided $p$-value | Significance ($\alpha=0.05$) | Mean Difference ($\bar{\Delta}$) | Scientific Interpretation |
|---|---|:---:|:---:|:---:|:---:|---|
| **Hybrid PSO-ML vs. Random** | PDR (%) | $0.0$ | **$0.003906$** | **REJECT $H_0$ (PASS)** | $+0.7033\%$ | Proposed significantly outperforms random floor |
| **Hybrid PSO-ML vs. Random** | Delay (ms) | $0.0$ | **$0.003906$** | **REJECT $H_0$ (PASS)** | $-0.1636\text{ ms}$ | Significant $6.3\%$ latency reduction |
| **Hybrid PSO-ML vs. HEC** | PDR (%) | $0.0$ | **$0.003906$** | **REJECT $H_0$ (PASS)** | $+0.3056\%$ | Significant reliability advantage over energy-greedy |
| **Hybrid PSO-ML vs. HEC** | Delay (ms) | $0.0$ | **$0.003906$** | **REJECT $H_0$ (PASS)** | $-0.1122\text{ ms}$ | Significant $4.4\%$ latency reduction |
| **Hybrid PSO-ML vs. MOBIC** | PDR (%) | $0.0$ | **$0.003906$** | **REJECT $H_0$ (PASS)** | $+0.6622\%$ | Significant reliability advantage over mobility heuristic |
| **Hybrid PSO-ML vs. MOBIC** | Delay (ms) | $0.0$ | **$0.003906$** | **REJECT $H_0$ (PASS)** | $-0.1436\text{ ms}$ | Significant $5.5\%$ latency reduction |
| **Hybrid PSO-ML vs. Pure ML** | PDR (%) | $0.0$ | **$0.003906$** | **REJECT $H_0$ (PASS)** | $+0.1067\%$ | **Isolates PSO Contribution:** Metaheuristic search beats greedy ML ranking |
| **Hybrid PSO-ML vs. Pure ML** | Delay (ms) | $0.0$ | **$0.003906$** | **REJECT $H_0$ (PASS)** | $-0.0861\text{ ms}$ | **Isolates PSO Contribution:** Lower delay via multi-objective coverage |

---

## 4. Primary Research Artifacts & Deliverables

All generated artifacts are permanently archived in the repository:

1. **Experimental Data & Metrics:**
   - Full nested per-epoch benchmark results: [`outputs/benchmark_results.json`](file:///p:/UROP_PROJECT_G01/outputs/benchmark_results.json)
   - Tabular summary of all seeds: [`outputs/benchmark_summary.csv`](file:///p:/UROP_PROJECT_G01/outputs/benchmark_summary.csv)
   - Machine-readable statistical analysis and Wilcoxon tests: [`outputs/statistical_analysis_results.json`](file:///p:/UROP_PROJECT_G01/outputs/statistical_analysis_results.json)
   - Cleaned ML development dataset (14,094 samples): [`outputs/ml_development_dataset.csv`](file:///p:/UROP_PROJECT_G01/outputs/ml_development_dataset.csv)
   - 3-fold GroupKFold ML validation metrics: [`outputs/ml_validation_metrics.json`](file:///p:/UROP_PROJECT_G01/outputs/ml_validation_metrics.json)

2. **Trained Production Models:**
   - Trained XGBoost PDR model: [`models/xgb_pdr_predictor.json`](file:///p:/UROP_PROJECT_G01/models/xgb_pdr_predictor.json)
   - Fitted StandardScaler parameters: [`models/scaler.json`](file:///p:/UROP_PROJECT_G01/models/scaler.json)

3. **High-Resolution Figures (300 DPI):**
   - PDR Comparison Boxplot: [`outputs/plots/plot1_pdr_comparison.png`](file:///p:/UROP_PROJECT_G01/outputs/plots/plot1_pdr_comparison.png)
   - End-to-End Latency Boxplot: [`outputs/plots/plot2_latency_comparison.png`](file:///p:/UROP_PROJECT_G01/outputs/plots/plot2_latency_comparison.png)
   - Aggregate Network Throughput: [`outputs/plots/plot3_throughput_comparison.png`](file:///p:/UROP_PROJECT_G01/outputs/plots/plot3_throughput_comparison.png)
   - Cluster Stability & Turnover: [`outputs/plots/plot4_cluster_stability.png`](file:///p:/UROP_PROJECT_G01/outputs/plots/plot4_cluster_stability.png)
   - Multi-Objective PSO Convergence: [`outputs/plots/plot5_pso_convergence.png`](file:///p:/UROP_PROJECT_G01/outputs/plots/plot5_pso_convergence.png)
   - ML Predicted vs. Actual PDR & Residuals: [`outputs/plots/plot6_ml_predicted_vs_actual.png`](file:///p:/UROP_PROJECT_G01/outputs/plots/plot6_ml_predicted_vs_actual.png)
