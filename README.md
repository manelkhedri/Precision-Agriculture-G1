# Precision Agriculture — Environmental Condition Classification
### A Leakage-Free, Reproducible Machine-Learning Workflow

---

## 📌 Project Information

| | |
|---|---|
| **Institution** | École Nationale Supérieure des Technologies Avancées (ENSTA) |
| **Country** | People's Democratic Republic of Algeria |
| **Module / Project** | Precision Agriculture — Mini Project |
| **Prepared by** | KHEDRI Manel |
| **Supervised by** | BELATTAR Khadidja |
| **Academic Year** | 2026–2027 |

---

## 🎯 Objective

Develop and evaluate a **reproducible, leakage-free classification pipeline** to predict the target variable `environmental_condition` (5 classes) from multi-sensor precision-agriculture measurements, and systematically compare two candidate classifiers — **Decision Tree** and **K-Nearest Neighbors (KNN)** — across multiple preprocessing configurations (**C1–C5**) and validation strategies (**Stratified K-Fold** and **chronological TimeSeriesSplit with a 24-hour gap**).

The workflow follows the four-phase protocol defined by the project instructions:
1. **Phase 1 — Initial data preparation** (before cross-validation)
2. **Phase 2 — Temporal and spatial analysis**
3. **Phase 3 — Build the splits before learned preprocessing**
4. **Phase 4 — Preprocessing, modelling and final evaluation**

---

## 📊 Dataset Summary

| Property | Value |
|---|---|
| Raw dataset | `precision_agriculture_dataset.csv` — 15,000 rows × 32 columns |
| Cleaned dataset | `data_clean.csv` — 15,000 rows × 30 columns (after removing 3 leakage columns) |
| Target column | `environmental_condition` |
| Target classes | Optimal, Dry_Stress, Adverse, High_Humidity, Heat_Stress |
| Class distribution | Optimal 42.55%, Dry_Stress 23.71%, Adverse 22.41%, High_Humidity 7.29%, Heat_Stress 4.03% |
| Timestamp column | `timestamp` (30-minute sampling interval) |
| Temporal range | 2024-01-01 00:00:00 → 2024-11-08 11:30:00 (312.5 days) |
| Sensors | 30 distinct (`SN_001` … `SN_030`) |
| Field zones | 5 distinct (`Zone_A` … `Zone_E`) |
| Sensors × Zones | Fully crossed (30 × 5 = 150 combinations) |

---

## 🧭 Workflow Overview

### Phase 1 — Initial Data Preparation
- Preserved an immutable copy of the original dataset.
- Assigned a permanent `row_id` to every observation (kept unchanged through all downstream operations).
- Schema inspection, dtype coercion, and 118 data-quality checks (0 missing, 0 duplicates, 0 invalid values, 0 impossible values).
- Systematic leakage screening (`|Spearman|` for numeric, `Cramér's V` for categorical, threshold 0.95) removed **3 leakage columns**: `irrigation_status`, `irrigation_amount_l`, `water_flow_rate_l_min`.
- Descriptive exploration, target distribution, histograms, boxplots, correlation heatmap.
- Deterministic cleaning rules **R1–R8** documented in `cleaning_decisions.csv`.

### Phase 2 — Temporal & Spatial Analysis
- **Step 1 (Time axis):** 14,999 consecutive intervals — all exactly 30 minutes; 0 gaps; regularity ratio = 1.0000.
- **Step 2 (Spatial diagnostics):** 30 × 5 fully crossed, coordinate unique ratio ≈ 1.0000 per sensor, 100% pairwise bounding-box overlap → **no reliable "unseen-location" spatial groups exist**.
- **Step 3 (Temporal dependencies):** Strong 24-hour diurnal cycle in `air_temperature_c` and `relative_humidity_pct` (ACF ≈ 0.9, Ljung–Box p = 0.000); all series stationary (ADF p = 0.000, KPSS p = 0.10); no target drift across months (χ² p = 0.628).
- **Step 4 (Lead-lag):** Primary signal at lag = 0; past lags negligible; **192 future-directed rows flagged** and excluded; per-sensor ±6h lags not feasible due to ~15 h sensor rotation.

### Phase 3 — Build Splits (Before Any Learned Preprocessing)
- **Step 5 (Dev / Gap / Test):** chronological holdout — Development 11,952 rows, Gap 48 rows (24 h), Final Test 3,000 rows (locked).
- **Step 6 (Stratified K-Fold):** 10 folds × 3 repeats = 30 evaluations (inside Development only).
- **Step 7 (TimeSeriesSplit):** 5 chronological folds with `gap = 48` rows (inside Development only).
- **Step 8 (Spatial GroupKFold):** **NOT RUN** — per Rule 27, spatial groups were not fabricated because no reliable unseen-location groups exist. Diagnostics and formal decision documented.

### Phase 4 — Preprocessing, Modelling & Evaluation
- **Step 9:** Fold-safe preprocessing infrastructure — all data-dependent transforms (imputer, clipper, scaler, one-hot encoder) fitted strictly on training rows of each fold (train-only proof: `max |difference| = 0.00e+00`).
- **Step 10:** Temporal feature engineering — `hour_sin`, `hour_cos`, and per-sensor `lag_1` / `lag_2` features for 5 key predictors; no backfill/ffill; boundary NaNs handled fold-safely.
- **Step 11:** Full comparison grid — 2 models × 8 configs × 2 strategies = **560 fold evaluations**.
- **Step 11.3:** Aggregation, confusion matrices, comparison plots, and leakage audit.

---

## 🏆 Key Results

### Best Configuration per (Strategy, Model)

| Strategy | Model | Best Config | Accuracy | Macro-F1 | Balanced Acc |
|---|---|---|---:|---:|---:|
| Stratified | DecisionTree | C4_iqr_clip | 0.9993 | **0.9990 ± 0.0014** | 0.9989 |
| Stratified | KNN | C3_standard | 0.6149 | **0.5078 ± 0.0192** | 0.4844 |
| TimeSeries | DecisionTree | C5_temporal | 0.9979 | **0.9966 ± 0.0032** | 0.9967 |
| TimeSeries | KNN | C3_standard | 0.5914 | **0.4799 ± 0.0319** | 0.4579 |

### Head-to-Head: DecisionTree vs KNN (Best Configs)

| Metric | Stratified | TimeSeries |
|---|---:|---:|
| Macro-F1 gap (DT − KNN) | **+0.4912 (+96.7%)** | **+0.5167 (+107.7%)** |
| Accuracy gap | +0.3844 (+62.5%) | +0.4065 (+68.7%) |
| Balanced Acc gap | +0.5145 (+106.2%) | +0.5388 (+117.7%) |
| Heat_Stress F1 gap | — | **+0.7610 (+333.2%)** |

### Headline Conclusions
1. **DecisionTree consistently outperforms KNN** across all preprocessing configurations and both validation strategies (gap +96.7% to +333.2% depending on metric).
2. **DecisionTree is virtually invariant to monotonic transformations** (spread across 8 configs = 0.0003); **KNN is highly preprocessing-dependent** (spread = 0.2188, 729× larger).
3. **Scaling matters critically for KNN** (+35.6% Macro-F1 from C1 to C3_standard) and is irrelevant for DecisionTree.
4. **KNN fails on minority classes** (Heat_Stress F1 = 0.2284 vs 0.9894 for DecisionTree).
5. **DecisionTree is time-stable** (Δ Macro-F1 = 0.0024 from Stratified to TimeSeries); **KNN loses 11.6× more** (Δ = 0.0279).
6. **Rule-derived target**: `environmental_condition` is near-deterministic from sensor thresholds — documented as a dataset limitation (not leakage).

---

## 📁 Folder Structure

ENSTA_Precision_Agriculture/
│
├── README.md ← this file
├── requirements.txt ← Python dependencies
│
├── Report/
│ └── agriculture-repport.pdf ← final report
│
├── Presentation/
│ └── Precision_Agriculture_Presentation.pptx
│
├── Source_Code/
│ ├── preprocessing.ipynb ← full workflow notebook (Phases 1–4)
│ └── temporal_features.py ← standalone reproducible feature generator
│
├── Data/ ← all CSV, JSON, MD outputs from Phases 1–4
│ ├── precision_agriculture_dataset_ORIGINAL_COPY.csv
│ ├── data_clean.csv
│ ├── data_metadata.csv
│ ├── cleaning_decisions.csv
│ ├── dataset_manifest.json
│ ├── Exploratory_Data.csv
│ ├── class_distribution.csv
│ ├── data_quality_report.csv
│ ├── leakage_review.csv
│ ├── Exploratory_temporal.csv
│ ├── sensor_zone_cross_tab.csv
│ ├── spatial_diagnostics.csv
│ ├── spatial_group_decision.md
│ ├── spatial_cv_config.json
│ ├── lead_lag_analysis.csv
│ ├── dev_index.csv
│ ├── gap_index.csv
│ ├── test_index.csv
│ ├── split_summary.json
│ ├── splits_stratified.csv
│ ├── splits_stratified.json
│ ├── stratified_class_counts.csv
│ ├── stratified_cv_config.json
│ ├── splits_temporal.csv
│ ├── splits_temporal.json
│ ├── temporal_fold_summary.csv
│ ├── temporal_class_counts.csv
│ ├── temporal_cv_config.json
│ ├── preprocessing_config_registry.json
│ ├── temporal_features.csv
│ ├── temporal_feature_manifest.json
│ ├── fold_metrics.csv
│ ├── fold_predictions.csv
│ ├── compare_cv_results_prelim.csv
│ └── compare_cv_results.csv
│
└── Results/
├── Figures/ ← all generated plots (.png)
│ ├── exploratory_histograms.png
│ ├── exploratory_boxplots.png
│ ├── exploratory_correlations.png
│ ├── timestamp_checks.png
│ ├── acf_pacf.png
│ ├── seasonality_mesure.png
│ ├── date_per_hour.png
│ ├── target_drift_mesure.png
│ ├── lead_lag_plot.png
│ ├── confusion_matrix.png
│ └── cv_results_comparison.png
│
└── Tables/ ← summary comparison tables
├── Table0_README.md
├── Table1_master_comparison.csv
├── Table2_best_config_per_strategy_model.csv
├── Table3_head_to_head_DT_vs_KNN.csv
├── Table4_preprocessing_impact.csv
├── Table4b_preprocessing_pivot_macroF1.csv
├── Table4c_preprocessing_pivot_delta.csv
├── Table5_per_class_F1_best.csv
├── Table5b_confusion_analysis_best_configs.csv
├── Table6_fold_consistency.csv
├── Table7_strategy_delta.csv
├── Table8_training_time.csv
├── Table9_key_evidence_summary.csv
└── ALL_TABLES.xlsx ← all tables in one Excel workbook

---

## 🚀 Reproducing the Results

### 1. Install dependencies
```bash
pip install -r requirements.txt

jupyter notebook Source_Code/preprocessing.ipynb

python Source_Code/temporal_features.py
