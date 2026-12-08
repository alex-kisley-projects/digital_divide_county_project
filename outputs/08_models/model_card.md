# Model card: county broadband adoption and priority-county models (step 08)

Written by `scripts/08_models/08_spatial_cv_models.ipynb`, seed 467.

## Prediction targets
- `adoption_rate` (primary, regression): share of households with a broadband subscription of any type (ACS B28002_004 / B28002_001, 2018-2022).
- `broadband_gap` (alternative, regression): `fcc_avail_25_3 - adoption_rate`; 3135 counties with a value.
- `priority_intervention` (classification): `svi_overall` at or above its 75th percentile and `adoption_rate` at or below its 25th percentile; 367 of 3144 counties.

## Features
- Adoption: 26 features (svi_overall, svi_socioeconomic, svi_household, svi_minority, svi_housing_transport, log_median_income, acs_bachelors_plus, acs_disability_rate, acs_age65_plus, acs_renter_rate, acs_white_nh, acs_black_nh, acs_hispanic, rucc_code, log_pop_density, fcc_avail_25_3, fcc_avail_100_20, fcc_fiber_share, fcc_provider_count, technology_mix, ookla_dl_mbps, ookla_ul_mbps, ookla_lat_ms, inc_x_edu, rural_x_svi, age65_x_renter).
- Broadband gap: the same without `fcc_avail_25_3` (25).
- Priority classifier: without `svi_overall`, the four SVI themes and `rural_x_svi` (20).
- Never used: adoption_rate, acs_broadband_rate, acs_wired_rate, acs_cellular_only_rate, acs_no_internet_rate, acs_no_computer_rate, svi_pct_no_internet, broadband_gap, priority_intervention, affordability_index, broadband_gap_wired, affordable_price_2pct.

## Training data and as-of dates
3144 counties (50 states + DC). ACS 5-year 2018-2022; CDC/ATSDR SVI 2022; FCC BDC availability as of 2022-12-31; Ookla fixed tiles 2022 Q4; USDA RUCC 2023. Microsoft usage (October 2020) is not a model feature.

## Validation protocol
Pooled out-of-fold predictions under spatial-block CV (5 k-means blocks, the default), state-held-out CV (51 folds) and random 5-fold CV (comparison only). Median imputation and scaling are fitted inside each fold. LightGBM is tuned by nested spatial CV (inner `GroupKFold(3)` over blocks, 15 random candidates; search space as set in `config/analysis.yaml` (`search_space: lgbm`): num_leaves [7, 15, 31, 63]; max_depth [3, 5, 8, -1]; learning_rate [0.02, 0.03, 0.05, 0.08]; min_child_samples randint(10, 60); reg_alpha loguniform(0.001, 10); reg_lambda loguniform(0.001, 30); colsample_bytree uniform(0.5, 0.5); `n_estimators` = 400).

## Performance (spatial-block CV; 95% intervals from a 500-draw cluster bootstrap over states)
| Model | R2 | RMSE | MAE | Spearman | Top-10% household capture |
|---|---|---|---|---|---|
| income_only | 0.506 | 0.0508 | 0.0370 | 0.740 | 0.363 |
| ols | 0.595 | 0.0460 | 0.0326 | 0.795 | 0.353 |
| fraclogit | 0.566 | 0.0476 | 0.0331 | 0.786 | 0.345 |
| random_forest | 0.624 | 0.0443 | 0.0313 | 0.808 | 0.384 |
| lgbm_tuned | 0.629 | 0.0440 | 0.0312 | 0.810 | 0.382 |

State-held-out R2: OLS 0.626, default LightGBM 0.629; random-CV R2: OLS 0.643, default LightGBM 0.648.

Tuned LightGBM R2 0.629 (95% CI 0.584 to 0.663); tuned minus default LightGBM R2 0.008 (95% CI -0.003 to 0.018), so tuning is within noise; household capture difference vs income-only 0.019 (95% CI -0.012 to 0.050).

| Classifier | AUC-ROC | PR-AUC | F1 at prevalence | Brier | Priority capture, top 10% |
|---|---|---|---|---|---|
| income_only | 0.893 | 0.544 | 0.534 | 0.072 | 0.480 |
| logistic | 0.949 | 0.705 | 0.681 | 0.055 | 0.605 |
| random_forest | 0.948 | 0.706 | 0.673 | 0.055 | 0.619 |
| lgbm_default | 0.948 | 0.704 | 0.681 | 0.059 | 0.616 |
| lgbm_tuned | 0.942 | 0.696 | 0.676 | 0.055 | 0.629 |

AUC difference, tuned LightGBM minus income-only: 0.049 (95% CI 0.022 to 0.076). Tuned LightGBM minus logistic regression: -0.007 (95% CI -0.020 to 0.005): for the classifier, LightGBM does not beat regularized logistic regression.

## Known limitations
- Associations only: coefficients, gain and SHAP values are not causal effects; county averages hide within-county variation (no tract data).
- Sources are not simultaneous (ACS 2018-2022, BDC Dec 2022, Ookla 2022 Q4); Microsoft usage is a stale 2020 snapshot and is excluded from the features.
- Ookla values in low-sample counties (`ookla_low_sample`) and ACS estimates with high margins of error (`acs_high_moe`) are used as they are; Phase 5 re-runs without them.
- The priority label is built from SVI and adoption; the classifier's features are SVI's ACS ingredients, so its AUC is optimistic (the features rebuild `svi_overall` with random-CV R2 0.848).
- Bootstrap intervals use 51 state clusters and hold the out-of-fold predictions fixed, so they are rough and slightly narrow.
- The final models' settings were chosen on all counties; quote performance from the nested out-of-fold results only.
