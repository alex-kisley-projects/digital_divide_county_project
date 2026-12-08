# SHAP-based county profiles (step 09)

K-means, k = 3, on the out-of-fold SHAP vectors of the adoption model (26 features), standardized, first 8 principal components, seed 467.

SHAP values describe model associations, not causal effects. Labels are descriptive. Adjusted Rand index against the 7 Phase 2 raw-feature clusters: 0.240.

## Profiles

| shap_cluster | shap_cluster_label | n | household_share | mean_adoption_rate | priority_share | mean_total_shap | primary_lever | dominant_phase2_cluster | dominant_phase2_share |
|---|---|---|---|---|---|---|---|---|---|
| 0 | Affordability-Limited Severe | 407 | 0.0229 | 0.7261 | 0.6413 | -0.0999 | demand-side (affordability) | High-Vulnerability Multiple-Barrier | 0.654 |
| 1 | Rural Older Moderate | 1426 | 0.0838 | 0.8119 | 0.0484 | -0.0104 | supply-side (deployment) | Low-Vulnerability Older Small-Town | 0.438 |
| 2 | Well-Connected Advantaged | 1311 | 0.8933 | 0.8686 | 0.0282 | 0.0436 | none: maintain and monitor | Affluent Well-Connected Metro | 0.339 |


## Mean SHAP by feature family (adoption-rate units; negative = pulls adoption down)

| shap_cluster_label | shap_Age | shap_Disability | shap_Housing & tenure | shap_Income & education | shap_Infrastructure & speed | shap_Race & ethnicity | shap_Rurality | shap_SVI themes |
|---|---|---|---|---|---|---|---|---|
| Affordability-Limited Severe | 0.0004 | 0.0006 | 0.0002 | -0.0631 | -0.009 | -0.0096 | -0.0065 | -0.0129 |
| Rural Older Moderate | -0.0026 | 0.0004 | -0.0007 | -0.0058 | -0.0044 | 0.0032 | -0.0055 | 0.0049 |
| Well-Connected Advantaged | 0.0025 | -0.0002 | 0.0003 | 0.0242 | 0.0075 | 0.0009 | 0.009 | -0.0006 |


## Dominant features and intervention logic

| shap_cluster_label | top_features | intervention_logic |
|---|---|---|
| Affordability-Limited Severe | log_median_income -0.043, svi_minority -0.014, acs_bachelors_plus -0.013, inc_x_edu -0.008 | Demand-side: subsidies and low-cost plans, devices, plus digital skills for low-education households |
| Rural Older Moderate | svi_minority +0.005, log_pop_density -0.003, log_median_income -0.003, rucc_code -0.003 | Supply-side: deploy and upgrade infrastructure in low-density areas, with digital literacy for older residents |
| Well-Connected Advantaged | log_median_income +0.015, acs_bachelors_plus +0.007, rucc_code +0.005, log_pop_density +0.004 | No programme: monitor (adoption is high and the model sees no barrier) |


## Crosstab with Phase 2 clusters (counts)

| SHAP cluster / Phase 2 cluster id | 0 | 1 | 2 | 3 | 4 | 5 | 6 |
|---|---|---|---|---|---|---|---|
| Affordability-Limited Severe | 1 | 0 | 59 | 11 | 2 | 68 | 266 |
| Rural Older Moderate | 624 | 16 | 375 | 340 | 0 | 60 | 11 |
| Well-Connected Advantaged | 96 | 444 | 0 | 324 | 326 | 89 | 32 |
