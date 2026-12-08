# Model card: county broadband-adoption and priority models

SHAP values describe model associations, not causal effects. Written by code from measured outputs (`scripts/11_policy/11_priority_and_report.ipynb`).

## Model details
- **Task 1, regression:** predict `adoption_rate` (ACS B28002, share of households with a broadband subscription) for a county.
- **Task 2, classification:** predict `priority_intervention` (SVI at or above its 75th percentile and adoption at or below its 25th percentile; 367 of 3144 counties).
- **Algorithm:** LightGBM gradient boosting (tuned by nested spatial cross-validation), compared with: elasticnet, fraclogit, income_only, lasso, lgbm_default, logistic, ols, random_forest, ridge.
- **Features:** 26 for adoption (SVI themes, income and education, age, disability, renter share, race and ethnicity, rurality, FCC availability, fiber share, provider count, technology mix, Ookla speed and latency, engineered interactions) and 20 for the priority classifier. 12 columns that leak or duplicate the target are never used (`config/analysis.yaml`, `never_features`).
- **Seed:** 467 for every split, bootstrap and model.

## Intended use
Rank counties for digital-inclusion attention and describe why each is low (SHAP profiles). It supports a screening list for a human decision, not an automatic funding formula.

## Out-of-scope uses
Statements about causes (raising income would not raise adoption by the SHAP amount); statements about individuals or neighborhoods (county averages hide within-county differences); forecasts after 2022; Puerto Rico and territories.

## Data and as-of dates
| source | as of |
|---|---|
| CDC/ATSDR SVI | 2022 release (built on ACS 2018-2022) |
| ACS 5-year | 2018-2022 |
| FCC Broadband Data Collection (availability) | as of 2022-12-31 |
| FCC Form 477 | December 2022 |
| Ookla Speedtest tiles | 2022 Q4 (Oct-Dec 2022) |
| Microsoft Airband usage | October 2020 |
| USDA rural-urban continuum (RUCC) | 2023 codes (2020 Census base) |
| TIGER/Line counties | 2022 vintage |

Unit: 3144 US counties and county equivalents (50 states and DC), cross-sectional.

## Evaluation protocol
- **Spatial block CV (default):** 5 blocks from k-means on county coordinates (fold sizes [362, 543, 699, 701, 839]); whole blocks are held out.
- **State-held-out CV:** 51 folds, one per state.
- **Random CV** is shown only to measure how much spatial dependence inflates a score.
- **Tuning:** nested, with 3 inner folds, so the outer folds never choose settings. The SHAP and robustness refits (steps 09 and 10) reuse the final settings, which were tuned on all counties, so their scores are slightly higher than the nested scores below and are not reported as performance.
- **Uncertainty:** 95% intervals from a cluster bootstrap over the 51 states (500 draws, seed 467, out-of-fold predictions held fixed; step 08). The course asks for a bootstrap over spatial folds; five folds are too few clusters, so states are resampled (see `processing_log.md`).
- **Per-model detail** (search space, every candidate model, OLS coefficients): `outputs/08_models/model_card.md`. This card is the project-level summary and repeats its numbers.

## Performance
Regression target `adoption_rate`:

| model | protocol | R2 | RMSE | MAE | Spearman | R2 95% CI |
|---|---|---|---|---|---|---|
| income_only | spatial_block | 0.506 | 0.0508 | 0.0370 | 0.740 | 0.454 to 0.552 |
| ols | spatial_block | 0.595 | 0.0460 | 0.0326 | 0.795 | 0.523 to 0.645 |
| lgbm_default | spatial_block | 0.622 | 0.0444 | 0.0317 | 0.806 | n/a |
| lgbm_default | state_held_out | 0.629 | 0.0440 | 0.0308 | 0.814 | n/a |
| lgbm_default | random | 0.648 | 0.0429 | 0.0301 | 0.825 | n/a |
| lgbm_tuned | spatial_block | 0.629 | 0.0440 | 0.0312 | 0.810 | 0.584 to 0.663 |

Tuned LightGBM minus the income-only baseline, spatial block CV: R2 gain 0.123 (95% CI 0.091 to 0.152), Spearman gain 0.071 (95% CI 0.049 to 0.092). Tuned minus default LightGBM: R2 0.008 (95% CI -0.003 to 0.018), so tuning does not give a clear gain (the interval includes zero).
Top-10% capture of the household-weighted adoption gap: tuned LightGBM 0.382 (95% CI 0.344 to 0.424) against income-only 0.363 (95% CI 0.316 to 0.410); the difference is 0.019 (95% CI -0.012 to 0.050), so the interval includes zero: the model ranks counties better overall but does not capture a clearly larger share of the household gap in the top 10%.

Classification target `priority_intervention`, spatial block CV:

| model | AUC-ROC | PR-AUC | F1 at prevalence | Brier |
|---|---|---|---|---|
| income_only | 0.893 (95% CI 0.847 to 0.933) | 0.544 (95% CI 0.411 to 0.655) | 0.534 | 0.072 |
| logistic | 0.949 (95% CI 0.929 to 0.968) | 0.705 (95% CI 0.602 to 0.786) | 0.681 | 0.055 |
| lgbm_tuned | 0.942 (95% CI 0.913 to 0.965) | 0.696 (95% CI 0.601 to 0.774) | 0.676 | 0.055 |

Tuned LightGBM minus income-only: AUC gain 0.049 (95% CI 0.022 to 0.076). The priority label is built from SVI and adoption, and the classifier's features rebuild `svi_overall` with random-CV R2 0.85 (step 08), so its AUC is optimistic. Logistic regression does as well as tuned LightGBM (AUC 0.949 vs 0.942; paired difference lgbm_tuned minus logistic -0.007 (95% CI -0.020 to 0.005)).

## Robustness
Across 10 comparable scenarios (imputation, Microsoft, flagged counties, winsorizing) spatial-CV R2 moved by at most 0.016 and the SHAP ranking kept a Spearman correlation of at least 0.95 with the baseline. Using either Form 477 outcome (the tier code, a range code 0-5, or connections per household) is a different target and changed the SHAP ranking much more (correlations 0.47 and 0.40). 255 of the 367 priority counties stay priority in at least 80% of 16 rule variants (`outputs/10_robustness/sensitivity_appendix.html`).

## Known limitations
- **Microsoft usage is October 2020**, two years older than the other sources; it is a robustness check only, and 22 counties have no value.
- **Connecticut** (9 planning regions) has no FCC BDC availability because BDC still uses the 8 old counties.
- **Ookla speeds** rest on few tests in 200 counties (`ookla_low_sample`); speeds there are noisy.
- **ACS margins of error:** 7 counties are flagged `acs_high_moe`; every ACS rate is an estimate. The adoption outcome carries its own sampling error, so the priority rule's cut at the 25th percentile is a soft edge.
- **One national affordability price:** `affordability_index` uses 75.93 dollars a month, the FCC's 2022 reasonable comparability benchmark for 25/3 Mbps with unlimited usage (Public Notice DA 21-1588). That benchmark is a ceiling for supported carriers, not an average price. With one price the index ranks counties exactly like income, so it is excluded from the models; `affordable_price_2pct` instead gives 2% of monthly median income per county, using the FCC's 2%-of-income yardstick.
- **Cross-source conflicts:** 59 counties show Microsoft usage above FCC availability (`usage_gt_avail_flag`).
- **Tract-level availability, SVI and Ookla data were not built in this project.** Only the eight ACS demographic features were rebuilt from tracts (step 10), so aggregation bias is checked for those, not for the whole model.
- **One ACS wave:** a train-on-earlier, predict-later stability check was not done. A second, non-overlapping wave with the internet tables exists (ACS 2013-2017 5-year) but was not downloaded.
- **Primary outcome deviates from the course guideline** (ACS B28002 instead of Form 477, whose county data are range codes 0-5 and residential connection counts rounded to thousands); both Form 477 outcomes, the tier code and connections per household, are tested in step 10 and move infrastructure features up the ranking.
- **Priority classifier:** The priority label is built from SVI and adoption, and the classifier's features rebuild `svi_overall` with random-CV R2 0.85 (step 08), so its AUC is optimistic. Logistic regression does as well as tuned LightGBM (AUC 0.949 vs 0.942; paired difference lgbm_tuned minus logistic -0.007 (95% CI -0.020 to 0.005)).
- **Association, not causation:** SHAP splits a prediction among the features the model was given; correlated features share credit.

## Ethical considerations
Race and ethnicity enter the model as features because they are associated with adoption, but they do not define any tier or eligibility rule (`priority_matrix.md`). Targeting by county can miss poor households in rich counties (see the policy brief).
