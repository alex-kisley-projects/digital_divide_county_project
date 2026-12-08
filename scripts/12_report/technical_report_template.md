# Mapping and explaining the digital divide across U.S. counties

*Technical report, IST 467 course project. County-level data for 2022, {n_counties} counties (50 states and DC). Generated on {today} by `scripts/12_report/12_report_figures.ipynb`; every number is read from `outputs/12_report/key_numbers.json`, which names the output file it came from.*

## Summary for a general audience

**What we asked.** Where in the United States do households go without a home internet subscription, who is most affected, and which counties should come first for help?

**What we found.**
- In the typical county, {median_adoption} of households have a broadband subscription. In the lowest county it is {min_adoption}. Low adoption is concentrated in the South, along the Mississippi Delta, in the Southwest and along the Texas border (Figure {fig_adoption_map}).
- Metro counties are ahead of rural ones: the typical metro county has {ur_adopt_metro} of households connected against {ur_adopt_nonmetro} in non-metro counties, and in the typical metro county 100/20 Mbps service reaches {ur_a100} percentage points more of the homes.
- In the priority counties, the adoption model links low adoption more to income and education than to access. On average it links low income and education to {lever_demand_pts} points lower predicted adoption there, and weaker access (infrastructure and rurality) to {lever_supply_pts} points. Access still counts: it lowers predicted adoption by at least half a point in {n_supply_barrier} of the {n_priority} priority counties. These are patterns in a model, not measured barriers, and the role of access may be understated (Section 6).
- {n_priority} counties are among the most socially vulnerable and the least connected at the same time. Inside them, {h4_rate_priority} of households have no broadband subscription, against {h4_rate_other} in the other counties: a household there is {h4_ratio_other} times as likely to be unconnected as one in the other counties.
- **A county list will not reach most people.** These counties are {h4_counties} of all counties but hold only {h4_divide} of the nation's unconnected households; {metro_share_divide} of unconnected households live in metro counties. Los Angeles County alone has about {la_no_bb} households without a subscription.

**What we recommend.** Lead with affordability (low-cost plans, devices, digital-skills help) in most priority counties, pair every new network build with an affordable plan, keep construction money for the small group of counties where the model links low adoption mainly to access, and use income-based eligibility to reach city households that a county list misses (Section 7).

**How sure are we.** These are patterns, not proof of cause. Raising incomes would not raise adoption by a set amount just because the two move together. County averages hide neighborhoods, some data are older or thin, and the list of priority counties shifts when the rule changes (Section 8).

## 1. Introduction, objectives and research questions

Broadband at home is now how people apply for jobs, see a doctor, do homework and reach public services. Federal programs (the FCC's maps, the BEAD infrastructure program, digital-equity grants) need to know where service is missing, where it is present but not used, and why. This project builds a reproducible county-level dataset that joins federal availability data, private speed and usage data and social-vulnerability data, and uses it to describe, explain and prioritize the digital divide.

The six objectives of the project outline (Obj1 data infrastructure, Obj2 measures, Obj3 geographic patterns, Obj4 associations, Obj5 priority counties, Obj6 validation) map onto six research questions:

| RQ | Question | Answered in | Status |
|---|---|---|---|
| RQ1 | State of availability, adoption, performance, affordability | 5.1 | answered; affordability measured against one national benchmark price and the 2%-of-income yardstick |
| RQ2 | Variation by geography and urban-rural class | 5.2 | answered at county level; RQ2.5 (within-county) partly, from ACS tracts only |
| RQ3 | Social vulnerability and demographic associations | 5.3 | answered; RQ3.5 (within-county) partly, eight ACS features only |
| RQ4 | Consistency across data sources | 5.4 | answered at county level; RQ4.4 (within-county) not answered, because tract-level FCC and Ookla data were not built |
| RQ5 | Priority counties | 5.5 | answered; RQ5.4 (priority tracts) not answered, because tract-level SVI and availability were not built |
| RQ6 | Robustness | 5.6 | answered; RQ6.2 boundary choices not tested (one county set); RQ6.4 (aggregation bias) partly; the temporal stability check was not run |

The outline states six hypotheses. Their verdicts, with the number behind each, are in the table at the end of Section 5 and in the matching subsections. {HYP_INTRO}

## 2. Data and sources

The unit is the county (or county equivalent): {n_counties} counties in the 50 states and DC ({n_states} state codes), defined by the SVI 2022 and TIGER 2022 county set. Eight sources were joined onto the TIGER base map with left joins on the five-digit FIPS code, each join checked to be one-to-one, so every county row was kept. Values are present for every county in SVI, ACS adoption, the Form 477 tier codes and RUCC; for {present_bdc} of counties in the BDC availability data ({n_present_bdc} counties), {present_ookla} in Ookla ({n_present_ookla}), {present_ms} in Microsoft ({n_present_ms}) and {present_f477_conn} for the Form 477 connection counts ({n_present_f477_conn}). The final table has {n_final_columns} columns (`processed_data/final/county_digital_divide.parquet`). All variables are defined in `documentation/data_dictionary.md`; every decision is in `documentation/processing_log.md`; the match and missing-value tables are in the quality report, `outputs/quality_report.html`.

**As-of dates.** The sources describe different periods, so one anchor year (2022) was chosen and each source aligned as closely as it allows:

{ASOF_TABLE}

**Temporal mismatches, stated plainly.**
- **Microsoft usage is from October 2020**, two years older than the FCC availability data (December 2022). It is used only as a robustness check and in the cross-source comparison (`usage_gap`), never as a same-period outcome.
- **ACS 2018-2022 is a five-year average**, centered on 2020, while availability is a December 2022 snapshot. Adoption therefore lags availability; a county that gained service in 2022 still shows its earlier adoption.
- RUCC 2023 codes rest on the 2020 Census.

**Coverage.** Values are present for {key_vars_complete_share} of counties on all eight key variables (the outline's target is 95%). Missing values are kept with their reason, never filled across sources: {n_fcc_missing} Connecticut planning regions have no FCC BDC data (BDC still uses the old counties); {n_ms_missing} counties have no Microsoft value; {n_ookla_missing} counties have no Ookla speed tile; {n_f477_withheld} counties have withheld Form 477 connection counts. Flags: {n_ookla_low_sample} counties with fewer than {low_sample_cut} Ookla tests (`ookla_low_sample`); {n_high_moe} counties with high ACS sampling error (`acs_high_moe`: the coefficient of variation, (MOE / 1.645) / estimate, is above {moe_cv_cut} for the broadband rate or for median income, or income is missing); and {n_usage_gt_avail} counties where Microsoft usage exceeds FCC availability (`usage_gt_avail_flag`).

**Derived measures (Obj2).**
- `adoption_rate`: ACS B28002, households with a broadband subscription of any type / all households.
- Two availability-adoption gaps. `broadband_gap` (the "any type" gap) is FCC 25/3 availability (wired and licensed fixed wireless) minus `adoption_rate`, which includes cellular-only plans. `broadband_gap_wired` is the same availability minus `acs_wired_rate`, the share of households with a wired subscription: a nearly like-for-like comparison of wired service offered with wired service taken (the availability side also counts licensed fixed wireless, which adds {lfw_add_median} points of availability in the median county).
- `speed_ratio`: Ookla download / {speed_benchmark} Mbps.
- `affordability_index`: median household income / a year of service at {price_benchmark} a month. That price is the FCC's 2022 reasonable-comparability benchmark for 25/3 Mbps with unlimited data (FCC Public Notice DA 21-1588), a rate ceiling for subsidized carriers built from the FCC's Urban Rate Survey, not an average price. `affordable_price_2pct` is 2% of monthly median household income. The 2% figure comes from the FCC's 2016 Lifeline order, which uses it for low-income households' disposable income as a yardstick for tracking change rather than a fixed line of what is affordable; here it is applied to each county's median income.
- `technology_mix`: number of terrestrial technologies reaching at least 5% of locations.
- The composite `digital_vulnerability_score` (Section 4) and the rule flag `priority_intervention` (Section 5.5).

## 3. Methods

Each step has a project notebook in `scripts/` that runs top to bottom on the real data; this report reads only their saved outputs.

- **Modeling frame (Phase 0).** Explanation first, ranking second (`documentation/modeling_frame.md`). Every split, bootstrap, model and SHAP computation uses seed {seed}; settings and feature lists are in `config/analysis.yaml`.
- **Exploratory analysis (Phase 1).** Distributions and missingness; Spearman screening with Holm correction; Kruskal-Wallis tests with Dunn post-hoc tests and effect sizes (epsilon squared, Cliff's delta); metro minus non-metro medians with stratified bootstrap intervals; global Moran's I and Local Moran's I (LISA) on Queen contiguity weights, computed in an equal-area projection (EPSG:5070).
- **County archetypes (Phase 2).** K-means on standardized SVI, connectivity, density and demographic features (k = {n_clusters}, a trade-off explained in Section 5.5), compared with Gaussian mixtures and Ward clustering and checked by bootstrap stability.
- **Prediction (Phase 3).** {n_reg_models} models for `adoption_rate` (income-only baseline, OLS, fractional logit, ridge, lasso, elastic net, random forest, LightGBM default and tuned) and for the priority class. Because neighboring counties are similar (Moran's I = {moran_adopt}), ordinary random cross-validation would overstate accuracy. The default test holds out whole spatial blocks ({cv_spatial_folds} blocks from k-means on county coordinates): the median held-out county lies {km_spatial} km from the nearest county the model was trained on. Contrary to the usual framing, holding out one state at a time ({n_states} folds) is the *less* strict test here: a held-out county's nearest training county is usually just across the state line (median {km_state} km), so the model sees close neighbors of every test county. LightGBM is tuned by nested cross-validation ({cv_inner_folds} inner folds), so the folds that score a model never chose its settings. Intervals come from a cluster bootstrap over the {n_states} states, DC counted as a state (the course asks for spatial folds, but {cv_spatial_folds} folds are too few clusters; Section 8). Because priority-setting is a ranking task, we also report the share of the national household adoption gap held by the top 10% of counties (top-k capture).
- **Explanation (Phase 4).** TreeSHAP values computed on held-out spatial folds (each county explained by a model that did not see its block), grouped into feature families; state-bootstrap intervals for the ranking; dependence plots, interaction values and accumulated local effects (ALE: the average change in the prediction as one feature moves through small intervals of its observed values, which avoids the unrealistic feature combinations a partial dependence plot can create); SHAP-based county profiles; separate models for the cross-source discrepancies `usage_gap` and `speed_ratio`. SHAP values describe what the model associates with its prediction, not causal effects.
- **Robustness (Phase 5).** Imputation strategies (complete case, median, MICE) and a stress test; Microsoft as a feature; two Form 477 outcomes (the subscription tier code, and connections per household); exclusion of flagged counties; winsorizing; {n_variants} variants of the priority rule; cross-source correlations; a logit for the usage-above-availability flag; and a partial tract-level check of aggregation bias.
- **Policy translation (Phase 6).** The composite index, the H4 concentration test, intervention tiers from each priority county's SHAP values, the model card and the policy brief.

## 4. Composite index: `digital_vulnerability_score`

**Construction.** Four components, each turned into a percentile rank oriented so that higher means more vulnerable: SVI overall; 1 minus adoption; 1 minus FCC 100/20 availability; reversed Ookla download speed. The score is their equal-weight mean, so social vulnerability carries 25% and the three connectivity deficits 75%. This differs from the course guide's definition (overall SVI plus `broadband_gap`); the difference and its effect are below and in Section 8.

**Validation.**
- *Internal consistency:* Cronbach's alpha {dvs_alpha} for the four components and {dvs_alpha_conn} for the three connectivity deficits alone. A principal component analysis finds two dimensions (connectivity, {dvs_pc1} of the variance; social vulnerability, {dvs_pc2}): the index deliberately combines two ideas, which is why alpha is moderate.
- *External validation:* two indicators from other sources, not used in the index, move with it in the expected direction: Spearman {dvs_ext_ms} with Microsoft usage and {dvs_ext_f477} with the Form 477 subscription tier.
- *Convergent checks:* the score also tracks median income ({dvs_conv_inc}), the share of households without a computer ({dvs_conv_nocomp}), the cellular-only share ({dvs_conv_cell}) and the bachelor's share ({dvs_conv_edu}). These come from the same ACS survey as adoption or overlap with SVI's own inputs, so they show consistency, not independent validity.
- *Leave one out:* dropping any one component keeps a rank correlation of at least {dvs_loo_min} with the full score.
- *Weights:* under random weights the ranking keeps a mean Spearman correlation of {dvs_w_mean_rho} with the equal-weight ranking (worst case {dvs_w_min_rho}), and on average {dvs_top10_keep} of the top decile stays in the top decile. The median county's 90% rank interval is {dvs_rank_width} places wide, so **deciles, not exact ranks, should be published**. Among the weighting schemes, two equal pillars (SVI 50%, connectivity 50%) moves the ranking most (Spearman {dvs_two_pillar_rho}).
- *The course guide's definition:* built as the guide defines it, z(SVI overall) + z(`broadband_gap`) with equal weights, the index ranks counties almost independently of the project index (Spearman {dvs_guide_rho}; {dvs_guide_top10} of the top decile shared); with the wired gap instead, Spearman {dvs_guide_wired_rho} ({dvs_guide_wired_top10} shared). A likely reason is that the gap is large where wired service is widely offered but subscriptions lag, which is not where social vulnerability concentrates, while the project index scores low adoption and low availability as separate deficits. The four-part index is kept as the headline because it measures vulnerability on both the supply and the use side.
- *Use:* the score separates the rule's priority counties well (AUC {dvs_auc_rule}), but this is partly circular, because two of the four components are the rule's own columns.

The highest-scoring county is {DVS_TOP_NAME}. The running example, Cuyahoga County, OH, scores {dvs_cuyahoga} (rank {dvs_cuyahoga_rank} of {n_counties}). Figure {fig_dvs_decile_map} maps the deciles.

![Figure {fig_dvs_decile_map}: composite index deciles]({img_dvs_decile_map})

*Figure {fig_dvs_decile_map}. Composite digital vulnerability score by national decile (10 = most vulnerable). Source: `county_scores.parquet` (step 11).*

## 5. Results

### 5.1 RQ1: the state of the divide

- **Availability (RQ1.1).** In the median county, wired or licensed fixed-wireless service reaches {median_avail_25_3} of residential locations at 25/3 Mbps, {median_avail_100_20} at 100/20 Mbps, {median_avail_250_25} at 250/25 Mbps and {median_avail_1000_100} at gigabit speed. Of the {n_counties_fcc} counties with BDC data, {share_avail_25_3_ge90} have 25/3 service at 90% or more of locations, {share_avail_100_20_ge90} have 100/20 and {share_avail_250_25_ge90} have 250/25. Counted by locations rather than counties, {units_avail_25_3} of all residential locations can get 25/3, {units_avail_100_20} 100/20 and {units_avail_250_25} 250/25: the shortfall is concentrated in the many small counties.
- **Adoption (RQ1.2).** Median adoption is {median_adoption}; one county in ten is below {p10_adoption} (Figure {fig_adoption_map}).
- **The two availability-adoption gaps (RQ1.2).** The any-type gap (availability minus adoption of any type) has a median of {median_gap} percentage points; one county in ten has a gap above {p90_gap} points. It is negative in {n_gap_negative} counties, mainly because the ACS counts cellular-only and satellite plans that the FCC wired grouping leaves out. The wired gap compares nearly like with like (Figure {fig_wired_gap_map}): the median county has wired subscriptions in {median_wired_rate} of households, the gap has a median of {median_gap_wired} points (one county in ten above {p90_gap_wired}), and it is negative in only {n_gap_wired_negative} counties. The two gaps rank counties similarly (Spearman {gap_any_wired_rho}). The any-type gap shows how far wired availability is from all subscriptions; the wired gap shows how much wired service is offered but not taken up.
- **Performance (RQ1.3).** Median Ookla download speed is {median_dl} Mbps, upload {median_ul} Mbps and latency {median_lat} ms; one county in ten measures below {p10_dl} Mbps.
- **Affordability (RQ1.4).** Median county household income is {median_income}; 2% of it is {affordable_2pct_median} a month. The FCC benchmark of {price_benchmark} a month, a price ceiling rather than what households pay on average, takes {bill_share_median} of the median county's income and exceeds the 2% yardstick in {n_price_above_2pct} of {n_price_counties} counties ({share_price_above_2pct}). With one national price, `affordability_index` ranks counties exactly like income, so it adds no information of its own and is not used in the models or the clustering.
- **Technology and competition (RQ1.5).** The median county has {median_providers} residential fixed providers; {share_tech_mix_4plus} of counties have four or five terrestrial technologies reaching at least 5% of locations; fiber reaches {median_fiber} of locations in the median county.

![Figure {fig_adoption_map}: adoption map]({img_adoption_map})

*Figure {fig_adoption_map}. Share of households with a broadband subscription, ACS 2018-2022. Source: project dataset (step 04).*

![Figure {fig_wired_gap_map}: wired availability minus wired subscriptions]({img_wired_gap_map})

*Figure {fig_wired_gap_map}. FCC 25/3 availability (wired and licensed fixed wireless) minus the share of households with a wired subscription, in percentage points. Orange: wired service offered but not taken up; purple: more wired subscriptions than the availability measure. Connecticut has no BDC data.*

### 5.2 RQ2: geography and urban-rural differences

- **Urban-rural (RQ2.1).** The metro minus non-metro difference in median adoption is {ur_adopt} percentage points (95% CI {ur_adopt_lo} to {ur_adopt_hi}). Gaps in supply are larger: {ur_a25} points at 25/3 Mbps (95% CI {ur_a25_lo} to {ur_a25_hi}), {ur_a100} points at 100/20 Mbps (95% CI {ur_a100_lo} to {ur_a100_hi}), and {ur_dl} Mbps in measured download speed (95% CI {ur_dl_lo} to {ur_dl_hi}) (Figure {fig_urban_rural_gap}). Availability here uses the project's BDC grouping (wired and licensed fixed wireless). Rurality class explains a moderate share of the variation in adoption (Kruskal-Wallis epsilon squared {kw_adopt_rucc_eps2}). RUCC distinguishes metro, non-metro adjacent and non-metro remote counties, not "suburban" (Section 8).
- **States and regions (RQ2.2).** The South has the lowest median adoption ({south_adoption}) and holds {south_priority} of the {n_priority} priority counties ({south_pct_priority} of its counties); the Northeast has the highest ({northeast_adoption}) and none. The states with the lowest county median adoption are {STATE_LOW} ({state_low1} and {state_low2}); the highest is {STATE_HIGH} ({state_high1}). By the any-type gap (state median of county gaps), {STATE_GAP_HIGH} has the largest ({state_gap_high} points: service offered but not taken up) and {STATE_GAP_LOW} the most negative ({state_gap_low} points), where reported adoption exceeds the FCC's wired grouping.
- **Within versus between states (RQ2.4).** {within_state_adopt} of the variation in county adoption lies within states, not between them, so state averages hide most of the divide.
- **Spatial clusters (RQ2.3).** Adoption is strongly clustered in space (global Moran's I {moran_adopt}, permutation p ≤ {moran_p_max}, the smallest value the permutation test can give; availability {moran_a25}, the any-type gap {moran_gap}, speed {moran_dl}). At p < 0.05, LISA finds {lisa_ll_adopt} low-low counties (low adoption surrounded by low adoption) and {lisa_hh_adopt} high-high counties (Figure {fig_lisa_adoption_map}). That cut-off does not allow for testing every county at once: with a false discovery rate correction (Benjamini-Hochberg, 5%), {lisa_fdr_adopt} of the {lisa_sig_adopt} significant counties remain, among them {lisa_ll_fdr} low-low and {lisa_hh_fdr} high-high counties. {ll_in_svi_q4} of the low-low counties are in the most vulnerable SVI quartile; put the other way, low-low clusters make up {lisa_ll_share_svi_q4} of that quartile but {lisa_ll_share_svi_q1} of the least vulnerable one (map: `outputs/06_eda/lisa_adoption_svi_map.png`).
- **Within counties (RQ2.5, partial).** Rebuilding adoption for {n_tracts} census tracts from the ACS shows that {within_county_adopt} of tract-level variation lies within counties ({within_county_noise_removed} after removing survey noise). Tract-level FCC availability and Ookla speeds were not built in this project, so within-county availability gaps were measured only from the BDC urban/rural split (Section 5.6, H6).

![Figure {fig_urban_rural_gap}: urban-rural gap]({img_urban_rural_gap})

*Figure {fig_urban_rural_gap}. Metro minus non-metro medians with 95% bootstrap intervals. Source: `outputs/06_eda/urban_rural_gap.csv`.*

![Figure {fig_lisa_adoption_map}: LISA map]({img_lisa_adoption_map})

*Figure {fig_lisa_adoption_map}. Local Moran's I clusters of adoption at p < 0.05, not corrected for multiple testing ({lisa_fdr_adopt} of the {lisa_sig_adopt} significant counties remain under a false discovery rate correction). Source: `processed_data/analysis/lisa_clusters.parquet`.*

### 5.3 RQ3: what is associated with low adoption

- **SVI and outcomes (RQ3.1, H1).** Counties with higher SVI have lower adoption: Spearman rho {h1_adopt_all} (95% CI {h1_adopt_all_lo} to {h1_adopt_all_hi}). The association holds inside each rurality class (metro {h1_adopt_metro}, non-metro adjacent {h1_adopt_adj}, non-metro remote {h1_adopt_remote}; every interval below zero). For availability the picture splits: lower with higher SVI outside metros (adjacent {h1_a25_adj}, remote {h1_a25_remote}) but slightly *higher* in metro counties ({h1_a25_metro}, 95% CI {h1_a25_metro_lo} to {h1_a25_metro_hi}). Measured speed is not lower in high-SVI counties (metro {h1_dl_metro}, remote {h1_dl_remote}). These are moderate to weak associations.
- **Which factors matter most (RQ3.2, RQ3.3).** In OLS with all {n_features} standardized features, one standard deviation higher log income goes with {ols_inc_pp} points higher adoption (p {ols_inc_p}) and one SD more bachelor's degrees with {ols_edu_pp} points (p {ols_edu_p}), holding the other features fixed, including availability. All OLS p-values use HC3 standard errors, which stay valid when the error variance differs across counties. SVI overall adds nothing once its parts are in the model ({ols_svi_pp} points, p = {ols_svi_p}); its variance inflation factor of {ols_svi_vif} shows it is almost a combination of the other features, so its coefficient cannot be read on its own. In the SHAP analysis of the tuned LightGBM model (Figure {fig_shap_importance}), the income and education family carries {shap_share_inc} of total mean |SHAP|, infrastructure and speed {shap_share_infra}, rurality {shap_share_rur}, the SVI themes {shap_share_svi} and race and ethnicity {shap_share_race}. Median income contributes on average {shap_inc_pp} points (absolute) to a county's prediction (95% interval {shap_inc_pp_lo} to {shap_inc_pp_hi}); FCC 25/3 availability ranks {shap_a25_rank} of {n_features}. These shares describe what the model relies on to predict adoption, not causal effects.
- **Which SVI theme (RQ3.2).** Among the four themes, minority status matters most to the model: `svi_minority` ranks {rank_minority} of {n_features} features by mean |SHAP| (95% rank interval {rank_minority_lo} to {rank_minority_hi}). Housing and transport ranks {rank_ht}, socioeconomic status {rank_soc} and household composition {rank_hh}, low because income and education already carry most of their information. The minority theme is not a stand-alone effect: it summarizes the race and ethnicity shares that sit in the same model (variance inflation factor {vif_minority}), and in OLS, holding those shares and income fixed, its coefficient turns positive ({ols_minority_pp} points per SD, p {ols_minority_p}). Its SHAP importance reflects the race and income mix it summarizes.
- **Race, disability and tenure after controlling for availability (RQ3.3).** The race and ethnicity shares and the share of all remaining groups (American Indian and Alaska Native, Asian, multiracial and others) sum to one. Each race coefficient therefore compares that group with the remaining groups left out of the model, holding the other shares fixed; it is not the effect of that share alone. The white non-Hispanic share also has a variance inflation factor of {vif_white}, so these coefficients are imprecise. Read that way (points of adoption per SD, availability included): white non-Hispanic share {ols_white_pp} (p {ols_white_p}), Hispanic share {ols_hisp_pp} (p {ols_hisp_p}), Black non-Hispanic share {ols_black_pp} (p {ols_black_p}), relative to the remaining groups; disability rate {ols_dis_pp} (p {ols_dis_p}); renter share {ols_renter_pp} (p {ols_renter_p}). Once income, education and availability are held fixed, disability and tenure show no clear association. These p-values treat counties as independent, but the OLS residuals are still spatially clustered (Moran's I {ols_resid_moran}), so they are too small: results near p = 0.01, such as the Hispanic share and the minority theme, are suggestive, not findings.
- **Size and shape of the effects.** The accumulated local effect of education is {ale_edu_per10} points of adoption per 10 points of bachelor's share. The income effect is not linear: moving median income from $50,000 to $60,000 is associated with {ale_inc_50_60} more points of adoption, from $90,000 to $100,000 with only {ale_inc_90_100}; income's SHAP value turns from negative to positive near {shap_inc_zero}. These describe the fitted model, not what a program would achieve.
- **Across urban-rural classes (RQ3.4).** The SVI-adoption association is strongest in non-metro adjacent counties and weakest in metro counties (rho values above); rurality itself keeps an independent association in OLS ({ols_rucc_pp} points per SD of the RUCC code, p {ols_rucc_p}).

![Figure {fig_shap_importance}: SHAP importance]({img_shap_importance})

*Figure {fig_shap_importance}. Mean absolute SHAP value per feature (left, with 95% bootstrap interval over states) and share per feature family (right). SHAP values describe model associations, not causal effects.*

**Model performance (Figure {fig_model_performance}).** Under spatial-block cross-validation the tuned LightGBM explains R² = {ci_r2_lgbm} of the variation in adoption (95% CI {ci_r2_lgbm_lo} to {ci_r2_lgbm_hi}), against {ci_r2_inc} for income alone (95% CI {ci_r2_inc_lo} to {ci_r2_inc_hi}) and {r2_ols} for OLS: a gain of {ci_r2_gain} over income alone (95% CI {ci_r2_gain_lo} to {ci_r2_gain_hi}). Tuning itself adds little: tuned minus default LightGBM is {tune_gain} in R² (95% CI {tune_gain_lo} to {tune_gain_hi}), within noise. Rank agreement with observed adoption is Spearman {ci_rho_lgbm}. Random cross-validation is optimistic (default LightGBM {r2_lgbm_default_random} against {r2_lgbm_default} under spatial blocks); holding out whole states gives {r2_lgbm_default_state_held_out}, slightly higher than spatial blocks, as expected for the test that is less strict here (Section 3). For the priority class, the tuned LightGBM reaches AUC {auc_lgbm} (95% CI {auc_lgbm_lo} to {auc_lgbm_hi}) against {auc_inc} for income alone, a gain of {auc_gain} (95% CI {auc_gain_lo} to {auc_gain_hi}). This AUC is optimistic: the priority label is built from SVI and adoption, and the classifier's features rebuild SVI (R² {svi_rebuild_r2}), so the score partly measures how well the model re-derives the rule. Plain logistic regression does as well ({auc_logit}; LightGBM minus logistic {auc_vs_logit}, 95% CI {auc_vs_logit_lo} to {auc_vs_logit_hi}).

**Top-k capture (Figure {fig_topk_capture}).** Ranked by predicted households without broadband, the top 10% of counties hold {ci_cap_lgbm} of the national household adoption gap under the LightGBM ranking (95% CI {ci_cap_lgbm_lo} to {ci_cap_lgbm_hi}) and {ci_cap_inc} under the income-only ranking. The difference, {ci_cap_gain} percentage points (95% CI {ci_cap_gain_lo} to {ci_cap_gain_hi}), includes zero: **the model ranks counties better overall, but does not capture a clearly larger share of the gap in the top 10%**. Income alone is a strong screening rule.

![Figure {fig_model_performance}: model performance]({img_model_performance})

*Figure {fig_model_performance}. Out-of-fold R² and AUC by model and validation protocol, with 95% intervals for the headline models. Source: `outputs/08_models/model_performance.csv`, `model_performance_ci.csv`.*

![Figure {fig_topk_capture}: top-k capture]({img_topk_capture})

*Figure {fig_topk_capture}. Share of the national household adoption gap held by the highest-ranked counties. Source: out-of-fold predictions (step 08).*

### 5.4 RQ4: do the data sources agree?

- **Alignment (RQ4.1).** FCC 25/3 availability and Ookla download speed agree moderately (Spearman {cs_fo}, 95% CI {cs_fo_lo} to {cs_fo_hi}); FCC availability and Microsoft usage {cs_fm}; Ookla and Microsoft {cs_om}. Agreement is much weaker in remote counties ({cs_fo_remote}) than in metro counties ({cs_fo_metro}) (Figure {fig_cross_source}).
- **Where usage exceeds availability (RQ4.2, RQ4.3).** The {n_usage_gt_avail} counties where Microsoft's 2020 usage exceeds FCC 2022 availability are associated with rurality (odds ratio {or_rucc} per SD of the RUCC code, 95% CI {or_rucc_lo} to {or_rucc_hi}) and with the SVI minority-status theme ({or_minority}, 95% CI {or_minority_lo} to {or_minority_hi}), not with SVI overall ({or_svi}, 95% CI {or_svi_lo} to {or_svi_hi}). With so few flagged counties the intervals are wide.
- **Explaining the discrepancies (RQ4.2).** A model of `usage_gap` explains R² = {r2_usage_gap} under spatial CV; its strongest features are {TOP_USAGE_GAP}. A model of `speed_ratio` without any Ookla column explains {r2_speed_ratio}.
- **SVI against ACS.** The quality report compares SVI's no-internet share with the ACS no-internet rate (Spearman {svi_acs_rho}). This is a transcription check, not independent validation: SVI 2022 is built from the same ACS 2018-2022 tables.
- **H2.** The availability-usage gap is larger in low-income counties (bottom vs top income quartile: {h2_inc_diff} points, Cliff's delta {h2_inc_delta}, a medium effect) and in non-metro counties ({h2_rur_diff} points, delta {h2_rur_delta}, small), but not in high-SVI counties ({h2_svi_diff} points, delta {h2_svi_delta}, p = {h2_svi_p}). The gap mixes 2020 usage with 2022 availability.
- **H3.** H3 compares FCC advertised speeds with measured speeds. The BDC county summary files used here hold availability shares; the location-level BDC files, which carry maximum advertised speeds, were not downloaded, so **H3 was not tested as stated**. A proxy is reported for information: the percentile rank of FCC 100/20 availability minus the percentile rank of Ookla speed (positive = better on paper than measured). Remote counties are more often better on paper than measured ({h3_share_remote} of remote counties against {h3_share_metro} of metro counties; Cliff's delta {h3_delta_rural}, small). High-SVI counties show the opposite (delta {h3_delta_svi}).

![Figure {fig_cross_source}: cross-source agreement]({img_cross_source})

*Figure {fig_cross_source}. Spearman rank correlation between pairs of broadband measures, overall and by county group, with 95% bootstrap intervals. Source: `outputs/10_robustness/cross_source_correlations.csv` (step 10).*

### 5.5 RQ5: which counties come first

- **The rule (RQ5.1).** A county is a priority when its SVI is at or above the 75th percentile ({cut_svi}) and its adoption at or below the 25th percentile ({cut_adoption}). {n_priority} counties meet both, almost twice the {expected_overlap} expected if vulnerability and adoption were unrelated.
- **Archetypes (RQ5.2).** K-means finds {n_clusters} county types (Figures {fig_cluster_map} and {fig_cluster_profiles}). The number of types is a trade-off, and the indices disagree: k = 3 has the best silhouette ({sil_k3}, against {sil_k7} at k = 7), Calinski-Harabasz index ({ch_k3}, against {ch_k7}) and bootstrap stability ({stab_k3}); k = 7 has the lowest Davies-Bouldin index ({db_k7}, against {db_k3} at k = 3) and the highest stability among k = 5 to 10 ({stab_k7}), and it separates profiles that k = 3 and 4 merge, which RQ5.2 needs. Priority status was not used to choose k. A label describes the typical member of a cluster, not every county in it: Nome Census Area, AK, sits in the "{NOME_LABEL}" cluster with {nome_hispanic} Hispanic residents. Two of the clusters, {PRI_CLUSTER_NAMES}, hold {priority_in_priority_clusters} of the priority counties. The taxonomy is one useful partition, not a natural one: agreement with other algorithms is low at k = 7 (adjusted Rand index, 1 for identical partitions and 0 for chance agreement: {ari_gmm} with a Gaussian mixture, {ari_ward} with Ward clustering, below the course's 0.7 benchmark), while at k = 3 and 4 a diagonal Gaussian mixture agrees with K-means at {ari_diag_k3} and {ari_diag_k4}. On average a county's K-means cluster is confirmed by only {cluster_consensus} of four cross-checks (weighted K-means, Gaussian mixture, Ward, bootstrap stability of at least 0.5; `cluster_consensus`), although single-algorithm assignments are stable under resampling (mean stability {stab_mean}).
- **Intervention tiers.** Summing each priority county's SHAP values into three levers (income and education; access, meaning infrastructure and rurality; needs, meaning age, disability and housing) gives the priority matrix (Figure {fig_priority_tier_map}, `outputs/11_policy/priority_matrix.md`). A tier name says what the model links the county's low predicted adoption to; it is not a measured barrier:

| Tier (model-based) | Counties | Households without broadband | Suggested logic |
|---|---|---|---|
| Affordability + access | {tier_afford_access} | {tier_afford_access_hh} | subsidy and affordable plans with targeted deployment |
| Affordability-limited | {tier_afford} | {tier_afford_hh} | demand-side subsidy, income-adjusted pricing, devices, skills |
| Multiple-barrier | {tier_multi} | {tier_multi_hh} | integrated pilot, evaluated before scaling |
| Infrastructure-poor rural | {tier_infra} | {tier_infra_hh} | supply-side deployment with price protection |
| No dominant barrier | {tier_none} | {tier_none_hh} | examine each county individually |
| Rural-elderly | {tier_elderly} | {tier_elderly_hh} | deployment plus age-appropriate digital literacy |
| Needs-led (metro) | {tier_needs} | {tier_needs_hh} | literacy, accessibility and device support |

A further {n_watch} "watch" counties are not rule priorities but are priorities under at least half of the alternative rules. SHAP-based profiles are weak (silhouette {sil_shap_k3}; the first principal component holds {shap_pc1_share} of the SHAP variation), so the tiers describe positions along mostly one income-led gradient rather than sharply separated types.

![Figure {fig_cluster_map}: cluster map]({img_cluster_map})

*Figure {fig_cluster_map}. County archetypes from K-means. Source: `processed_data/analysis/county_clusters.parquet` (step 07).*

![Figure {fig_cluster_profiles}: cluster profiles]({img_cluster_profiles})

*Figure {fig_cluster_profiles}. Median of each feature by archetype, in real units; color shows distance from the national median.*

![Figure {fig_priority_tier_map}: priority tiers]({img_priority_tier_map})

*Figure {fig_priority_tier_map}. Priority counties by model-based intervention tier; hatched counties are watch counties. SHAP values describe model associations, not causal effects.*

- **H4: concentration. Not supported as stated.** H4 expects a small set of counties to hold a disproportionate share of the divide. The {n_priority} priority counties are {h4_counties} of counties and {h4_households} of households, and hold {h4_divide} of households without a subscription (95% CI {h4_divide_lo} to {h4_divide_hi}): less than their share of counties. By contrast, the {n_priority} counties with the most unconnected households, the same number of counties, hold {h4_top367_divide} of the divide (Figure {fig_h4_concentration}). Per household, the priority counties have {h4_enrich} times the national non-adoption rate (95% CI {h4_enrich_lo} to {h4_enrich_hi}), or {h4_ratio_other} times the rate in the other counties; that follows from the selection rule, which picks counties with bottom-quartile adoption, so it describes the list and is not support for H4. Non-adoption across households is only moderately unequal (Gini {gini_nonadoption}).
- **H5: robustness of the list (RQ5.3).** Overlap between two lists is measured by the Jaccard index: the counties on both lists divided by the counties on either (1 = identical). This report counts the list as robust to a choice when the Jaccard index with the baseline is at least {h5_jaccard_cut}. *Weighting: not supported.* Household-weighted percentiles give a list with Jaccard {jac_hh_weighted}, and the Form 477 outcome gives {jac_f477}. *Imputation: not tested.* The rule's two inputs have {n_rule_missing} missing values, so no imputation choice can change the list. The variants that replace observed adoption with model-predicted adoption give Jaccard {jac_pred_min} to {jac_pred_max} with the baseline (and agree with each other at {jac_imputation_min} or more), but they test prediction, not imputation. *A stable core:* {n_robust} of the {n_priority} counties are priorities in at least 80% of {n_variants} rule variants (Figure {fig_sensitivity}c); {n_likely} more counties are priorities in 50-79% and {n_occasional} in fewer than half.

![Figure {fig_h4_concentration}: H4 concentration]({img_h4_concentration})

*Figure {fig_h4_concentration}. Concentration of households without a subscription (left) and two ways to pick {n_priority} counties (right). Source: `outputs/11_policy/h4_concentration_curve.csv`, `h4_group_shares.csv` (step 11).*

### 5.6 RQ6: robustness

- **Missing data (RQ6.1, RQ6.2).** Only {n_missing_feature} counties miss any model feature. Complete-case, median and MICE imputation change R² by at most a few thousandths; across all {n_scenarios} scenarios except the two Form 477 outcomes, R² moves by at most {sens_max_dr2} and the SHAP ranking keeps a rank correlation of at least {sens_min_rho} with the baseline (thresholds for a material change: {mat_r2} and {mat_rho}) (Figure {fig_sensitivity}).
- **Flagged counties (RQ6.3).** Dropping the {n_ookla_low_sample} low-sample Ookla counties raises R² from {sens_r2_base} to {sens_r2_no_lowsample}, but the baseline already scores {sens_r2_no_lowsample_same} on the same counties: they are harder to predict, they do not distort the model.
- **The outcome choice.** Both Form 477 outcomes change the results materially. With the subscription tier code, which agrees only moderately with ACS adoption (Spearman {f477_acs_rho}), the SHAP ranking changes (rank correlation {sens_f477_rho}) and infrastructure features move to the top. With connections per household (residential connections × 1,000 ÷ ACS households, the course guide's route for connection counts), {f477c_n} counties have counts; {f477c_capped} rates are capped at 1 and {f477c_flagged} counties are flagged because rounding the counts to thousands dominates the rate. This rate agrees less with ACS adoption (Spearman {f477c_rho}; {f477c_rho_unflagged} without the flagged counties), the model explains R² = {f477c_r2} of it, and its SHAP ranking correlates with the ACS model's at {f477c_shap_rho}. On the counties with connection data, the ACS-trained ranking captures {cap_acs_on_acs} of the ACS household gap in its top 10%, clearly more than the tier-trained ({cap_tier_on_acs}) and connections-trained ({cap_conn_on_acs}) rankings. On the two Form 477 gaps the rankings are close: on the connections gap the connections-trained ranking captures {cap_conn_on_conn} against {cap_acs_on_conn} for the ACS ranking, and on the tier gap the tier-trained ranking captures {cap_tier_on_tier} against {cap_acs_on_tier}. These differences are small and have no interval, and among counties without the rounding flag the order on the tier gap reverses (tier-trained {cap_tier_on_tier_unfl}, ACS-trained {cap_acs_on_tier_unfl}). Scoring every ranking on the ACS gap alone therefore favors the ACS outcome; on the Form 477 gaps no ranking is clearly better. Adding Microsoft usage as a feature makes it the number {ms_rank_added} feature but barely changes accuracy.
- **H6 and aggregation (RQ6.4, partial).** Tract data exist here only for the ACS features. {within_county_adopt} of tract-level variation in adoption lies within counties, {within_county_noise_removed} after removing survey noise. A tract-level model and the county model rank income and education first and second; their SHAP rankings correlate at {tract_county_rank_rho}, and the disability rate changes sign between levels (SHAP direction {dis_dir_county} at county level, {dis_dir_tract} at tract level). Within-county spread grows only weakly with county size (Spearman {tract_size_rho}). Metro counties with a rural part ({mixed_metro_n} counties) have a larger urban-rural gap in 100/20 availability than other metro counties: median {mixed_metro_gap} against {other_metro_gap} points on the project's BDC grouping (wired and licensed fixed wireless), and {mixed_metro_gap_terr} against {other_metro_gap_terr} points with any terrestrial technology. That part of H6 is weak: a difference of {mixed_metro_diff} points between two medians, with no interval.
- **Boundary choices (RQ6.2).** Not tested: the project uses one county set, TIGER 2022 with the Connecticut planning regions, so results under other boundaries (old Connecticut counties, tracts aggregated differently) are unknown.
- **Temporal stability.** Not run. The project downloaded {n_acs_vintages} ACS wave (2018-2022). A second, non-overlapping wave exists: the ACS computer and internet tables were first published for all counties in the 2013-2017 5-year release (U.S. Census Bureau, 2013-2017 table changes), so training on 2013-2017 and predicting 2018-2022 is possible and is left for later work.

![Figure {fig_sensitivity}: sensitivity]({img_sensitivity})

*Figure {fig_sensitivity}. Change in R² and SHAP rank agreement per scenario (a, b) and overlap of each alternative priority rule with the baseline list (c). SHAP values describe model associations, not causal effects.*

### 5.7 Hypothesis verdicts

| Hypothesis | Verdict | The number behind it |
|---|---|---|
| H1: higher SVI, lower availability, adoption and performance, controlling for urban-rural class | **{V_H1}** | Adoption: rho {h1_adopt_metro} to {h1_adopt_adj} in every rurality class, all intervals below 0. Availability: lower outside metros ({h1_a25_remote}) but higher in metros ({h1_a25_metro}). Speed: not lower ({h1_dl_metro} in metros) |
| H2: availability-usage gap larger in high-SVI, low-income and rural counties | **{V_H2}** | Low income: delta {h2_inc_delta} (medium); rural: {h2_rur_delta} (small); high SVI: {h2_svi_delta}, p = {h2_svi_p} (no difference) |
| H3: FCC availability exceeds measured performance more in rural and high-SVI counties | **{V_H3}** | Proxy, remote vs metro: Cliff's delta {h3_delta_rural} (small); high vs low SVI: {h3_delta_svi} (opposite direction) |
| H4: worst-on-both counties hold a disproportionate share of the divide | **{V_H4}** | {h4_counties} of counties hold {h4_divide} of unconnected households; the {n_priority} counties with the most unconnected households hold {h4_top367_divide}. The higher per-household rate ({h4_enrich} times the national rate) follows from the selection rule |
| H5: priority list robust to imputation and weighting | **{V_H5}** | Household weighting Jaccard {jac_hh_weighted}; rule inputs have {n_rule_missing} missing values; {n_robust} of {n_priority} counties robust across {n_variants} variants |
| H6: county aggregation masks within-county heterogeneity, especially in large mixed metro counties | **{V_H6}** | {within_county_adopt} of tract adoption variation within counties ({within_county_noise_removed} without survey noise); size link weak (rho {tract_size_rho}); mixed metro gap {mixed_metro_gap} vs {other_metro_gap} points (a difference of {mixed_metro_diff}, no interval) |

## 6. Interpretation and what is new

1. **In the model, demand weighs more than supply, but both count.** In the priority counties the model links low income and education to {lever_demand_pts} points lower predicted adoption on average, and weaker access to {lever_supply_pts} points; only {tier_infra} counties are mainly access-linked, but access lowers predicted adoption by at least half a point in {n_supply_barrier} of {n_priority}. Service is thinner there too (the average priority county has {pri_avail_100_20} of locations able to get 100/20 Mbps service, against {oth_avail_100_20} elsewhere). These are associations in a cross-section, not measured barriers: the data cannot say how much adoption a new network or a subsidy would add. The supply share may also be understated, for two reasons: availability is measured in December 2022, after the adoption it is compared with (ACS 2018-2022, centered on 2020), and the ACS outcome counts cellular-only plans, which do not need wired service.
2. **Two readings of concentration.** Per household, the worst-on-both counties have {h4_enrich} times the national non-adoption rate ({h4_ratio_other} times the rate in other counties). In absolute numbers most unconnected households live in large metro counties. Place-based and people-based programs answer different questions.
3. **The outcome definition changes the story.** With ACS adoption (which counts cellular-only plans) income leads; with either Form 477 outcome, infrastructure moves up. Any statement about which factors matter most depends on which measure of adoption is used, and this report uses ACS.
4. **How this compares with published work.** The Census Bureau's first county-level release of ACS internet data found subscription rates in rural and lower-income counties about 13 percentage points below the national average (Martin, 2018), and a Census working paper that paired county ACS rates with FCC availability found that supply, demographic and structural demand factors all shape county subscription rates (Martin, 2019). The metro-nonmetro gap and the two-sided model here agree with both. Purdue's Digital Divide Index also combines an infrastructure-and-adoption score with a socioeconomic score (Purdue Center for Regional Development), the same two sides as the composite index in Section 4. The closest design is a 2026 tract-level study with LightGBM, spatial and state-held-out cross-validation and SHAP (Han, 2026; a preprint, not peer reviewed): it also finds income and education leading, and reports that its model captures 38.0% of the tract adoption gap in the top 10% against 35.2% for an income-only rule. At county level the gain here is of similar size ({ci_cap_lgbm} against {ci_cap_inc}), but its 95% interval includes zero, so this report does not claim a gain.

## 7. Policy recommendations

Each recommendation is tied to a finding above; who acts is named. Tier names are model-based labels. Full detail: `outputs/11_policy/policy_brief.md` and `priority_matrix.md`.

1. **Affordability first in the {tier_afford} affordability-limited and {tier_afford_access} affordability-plus-access counties**, where the model links low adoption mainly to income and education (state digital-equity offices, through libraries, schools and community groups): income-based low-cost plans, devices and digital-skills support. Examples: {EX_AFFORD}.
2. **Pair every subsidized build with an affordable plan in the {tier_afford_access} counties where the model links low adoption to both income and access** (BEAD sub-grantees and state broadband offices): {tier_afford_access_nonmetro} of these counties are non-metro. Examples: {EX_AFFORD_ACCESS}.
3. **Pilot and evaluate an integrated package in the {tier_multi} multiple-barrier counties** (state offices with a university evaluation partner), comparing outcomes before scaling. Examples: {EX_MULTI}.
4. **Aim construction money where access is linked to low adoption, and pair it with affordability.** The model links low adoption mainly to access in only {tier_infra} priority counties, and partly in {n_supply_barrier}; target locations without 100/20 service and attach affordable plans. Examples of the first group: {EX_INFRA}.
5. **Reach households in large cities through income-based eligibility**, not a county list ({metro_share_divide} of unconnected households live in metro counties; Los Angeles County alone has about {la_no_bb}).
6. **Start with the {n_robust} robust counties, watch the {n_watch} near misses, publish deciles of the composite index rather than exact ranks, and re-run the analysis when new ACS and BDC releases arrive.**

What the data cannot say: how much any program would raise adoption (no program data), which neighborhoods inside a county need help most (tract-level availability was not built), or what broadband costs in each county (one national benchmark price).

## 8. Limitations and what they imply

**Data.**
- **Adoption outcome is ACS, not Form 477.** The course guideline prefers Form 477 adoption. ACS B28002 gives a continuous household rate for every county and is the primary outcome; it is self-reported and counts cellular-only plans. Form 477 offers two county measures: tier codes (range codes 0-5) and residential connection counts. The counts are published in thousands, withheld for {n_f477_withheld} counties, exceed the number of households in {f477c_capped} counties, and are dominated by rounding in {f477c_flagged} of the {f477c_n} counties with counts. That is why the tier code, not connections ÷ households, is the main Form 477 check, with the connections rate as a second check. *Implication:* conclusions about the relative role of infrastructure depend on this choice (Section 5.6): both Form 477 outcomes move infrastructure up the feature ranking.
- **RUCC instead of RUCA.** The outline names RUCA, which is a tract-level code; the county equivalent, RUCC 2023, was used. *Implication:* "suburban" cannot be separated from "urban"; urban-rural results are metro versus non-metro (adjacent, remote).
- **Tract-level SVI, FCC availability and Ookla speeds were not built in this project**; only the ACS demographic features and adoption were rebuilt for tracts. *Implication:* H6, RQ2.5, RQ3.5 and RQ6.4 are answered only in part, and RQ4.4 and RQ5.4 (priority tracts) are not answered.
- **Microsoft usage is an October 2020 snapshot**, {n_ms_missing} counties have no value and {n_ms_value_one} counties report exactly 1.0. *Implication:* usage-based results (H2, the usage-above-availability flag) mix two dates; Microsoft is used only as a robustness check.
- **`speed_ratio` uses a fixed {speed_benchmark} Mbps benchmark.** The BDC county summary files used here hold availability shares; the location-level BDC files, which carry maximum advertised speeds, were not downloaded. *Implication:* the ratio is a rescaled measured speed, not "measured over advertised"; H3 and RQ4.2 rely on a rank-based proxy.
- **`affordability_index` uses one national price**, the FCC 2022 benchmark of {price_benchmark} a month, which is a ceiling, not an average price. *Implication:* the index ranks counties exactly like income; RQ1.4 is answered against the benchmark and the 2%-of-income yardstick, and the index is excluded from models and clustering.
- **Two gaps.** The any-type gap (`broadband_gap`) is negative in {n_gap_negative} counties, mainly because ACS adoption includes cellular-only and satellite plans that the BDC grouping excludes; the wired gap is negative in {n_gap_wired_negative}. *Implication:* the any-type gap measures distance from all subscriptions, not unused wired service; the wired gap is the nearly like-for-like measure (licensed fixed wireless adds {lfw_add_median} points of availability in the median county).
- **Connecticut:** {n_fcc_missing} planning regions have no BDC availability. **Ookla:** {n_ookla_low_sample} counties have fewer than {low_sample_cut} tests (the outline's lower cut-off of 30 tests would flag {n_ookla_under_30}); tests are run by users, not sampled. **ACS:** {n_high_moe} counties have high sampling error, and survey noise is half of tract-level variation. *Implication:* the priority cut-offs are soft edges; a county just outside the list is not very different from one inside.

**Design.**
- **Cross-sectional, one ACS wave:** the temporal stability check (course 5.4) was not run, although a 2013-2017 wave exists; there is no before-and-after comparison.
- **Cluster robustness below the course benchmark at k = 7:** agreement with other algorithms (ARI {ari_gmm} and {ari_ward}) is below 0.7, and mean consensus is {cluster_consensus}. *Implication:* archetype labels describe typical members and tendencies; they are not used to define any tier.
- **Weak SHAP profiles** (silhouette {sil_shap_k3}). *Implication:* tiers are rule-based summaries of one dominant gradient, not discovered types.
- **Refit models for SHAP and robustness** reuse settings tuned on all counties, so their R² ({sens_r2_base}) is slightly above the nested estimate ({r2_lgbm_tuned}); only the nested estimate is reported as performance.
- **Priority rule and index weights are choices:** household weighting or a two-pillar index would change the list and ranking (Sections 4, 5.5).
- **The priority classifier partly re-derives its own label** (features rebuild SVI, R² {svi_rebuild_r2}), so its AUC overstates how well it would find priority counties from independent information; logistic regression does as well.
- **Bootstrap over states, not spatial folds.** Performance and SHAP-ranking intervals resample the {n_states} states, DC included (cluster bootstrap) with the out-of-fold predictions held fixed. The course asks for a bootstrap over spatial folds; {cv_spatial_folds} folds are too few clusters for a stable interval. *Implication:* the intervals describe variation across states and do not include the uncertainty of refitting the model.

**Inference.**
- **Association, not causation.** Correlations, regression coefficients and SHAP values describe patterns in these data. SHAP splits a prediction among correlated features, so credit is shared (for example between income, education and their product term).
- **Ecological fallacy.** County results do not describe individual households; a well-connected county can contain poorly connected neighborhoods.
- **Spatial dependence in tests.** Group tests, logits and OLS p-values treat counties as independent although neighbors are similar, so their p-values are optimistic; effect sizes and intervals are read first, and no spatial regression model was fitted.

**Documented differences from the course documents.**

| Course document | This project | Reason |
|---|---|---|
| USDA RUCA urban-rural codes | USDA RUCC 2023 | RUCA is a tract-level code; RUCC is the county one. "Suburban" cannot be separated. |
| ACS table B18103 for disability | B18101 | B18103 is vision difficulty only. |
| Form 477 as the main adoption measure | ACS B28002 `adoption_rate`; the Form 477 tier code and the Form 477 connections rate as checks | ACS gives a continuous household rate for every county; Form 477 connection counts are rounded to thousands (rounding dominates the rate in {f477c_flagged} of {f477c_n} counties) and its tiers are range codes (Section 5.6). |
| `broadband_gap` = availability minus Form 477 adoption | `broadband_gap` = availability minus ACS adoption of any type; `broadband_gap_wired` = availability minus ACS wired subscriptions | Follows the adoption choice above; the any-type version is negative in {n_gap_negative} counties, the wired version in {n_gap_wired_negative}. |
| `affordability_index` with a state price or a documented national median | FCC 2022 reasonable-comparability benchmark, {price_benchmark} a month (25/3 Mbps, unlimited data), plus `affordable_price_2pct` | No sourced county or state price was found; the benchmark is a sourced national ceiling, not a median, and the 2% yardstick is computed per county. |
| `digital_vulnerability_score` = SVI + `broadband_gap` (equal-weight z-scores or PCA) | Equal-weight mean of four percentile ranks: SVI, 1 − adoption, 1 − 100/20 availability, reversed Ookla speed | Covers both the supply and the use side of connectivity and is robust to skew; the guide's version ranks counties almost independently of it (Spearman {dvs_guide_rho}; with the wired gap {dvs_guide_wired_rho}; Section 4). |
| Ookla low-sample cut: under 30 tests (outline) or under 100 (guide) | Under 100 | The guide's value; {n_ookla_low_sample} counties flagged, {n_ookla_under_30} under 30. |
| `speed_ratio` = Ookla speed / FCC advertised speed | Ookla download / {speed_benchmark} Mbps | The BDC county summary files hold shares of locations, not advertised speeds; the location files were not downloaded. |
| `fiber_available` (yes/no) | `fcc_fiber_share` (share of locations with fiber) | Almost every county has some fiber, so a yes/no flag barely varies. |
| `GEOID`, `high_moe` | `fips`, `acs_high_moe` | Naming only; defined in the data dictionary. |
| `digital_vulnerability_score` and `priority_intervention` as derived variables of the final dataset | In `processed_data/analysis/county_scores.parquet` | Built in step 11 from model outputs; documented in the data dictionary. |

## 9. Reproducibility

- **Run the analysis from a fresh clone:** `python scripts/run_analysis.py --skip-data --in-place` rebuilds the county map file (step 04b, from the public TIGER county zip and the tracked final dataset) and runs steps 06a to 12 in order with the project's `.venv`. With the raw data in place, `python scripts/run_analysis.py --in-place` runs steps 03a to 12 after the cleaning notebooks (02a first, then 02b, then the rest). `--list` shows the order. Each notebook also runs on its own (Restart Kernel, Run All).
- **Settings:** `config/analysis.yaml` (seed {seed}, targets, priority rule, feature lists, never-used leakage columns, preprocessing steps, CV design and the hyperparameter search space that step 08 reads).
- **Packages:** pinned in `requirements.txt` (Python 3.13); `requirements-lock.txt` holds the full environment.
- **Logs:** `outputs/run_log.jsonl` (one line per notebook run, with CV scores and output folders) and `outputs/run_analysis_log.jsonl` (one line per pipeline step); decisions in `documentation/processing_log.md`; variables, including the cluster and county-score tables and the composite index weights, in `documentation/data_dictionary.md`.
- **Raw data** are never modified; SHA-256 checksums are in `raw_data/download_manifest.csv`. FCC files had to be downloaded through a browser.
- **This report:** generated by `scripts/12_report/12_report_figures.ipynb` from `scripts/12_report/technical_report_template.md`; numbers in `outputs/12_report/key_numbers.json`.

## Appendix A. Course deliverables (guideline 6.3) and where they are

| Deliverable | File |
|---|---|
| Descriptive profile and missingness report (HTML) | `outputs/06_eda/descriptive_profile.html`, `outputs/quality_report.html` |
| LISA cluster maps (PNG) | `outputs/06_eda/lisa_map_*.png`, `lisa_adoption_svi_map.png`; Figure {fig_lisa_adoption_map} |
| Cluster profile table and stability diagnostics (CSV + Markdown) | `outputs/07_clusters/cluster_profiles.csv`, `cluster_profiles.md`, `stability_diagnostics.csv` |
| Model performance table, spatial CV + state-held-out (CSV) | `outputs/08_models/model_performance.csv`, `model_performance_ci.csv` |
| Global SHAP summary plot and feature-group importance | `outputs/09_explain/shap_beeswarm_adoption_rate.png`, `shap_group_importance_adoption_rate.png` and `.csv`; Figure {fig_shap_importance} |
| SHAP waterfall plots for priority counties | `outputs/09_explain/waterfall_*.png` |
| SHAP-based cluster profiles (CSV + Markdown) | `outputs/09_explain/shap_cluster_profiles.csv`, `shap_cluster_profiles.md` |
| Sensitivity analysis appendix (HTML) | `outputs/10_robustness/sensitivity_appendix.html` |
| Priority matrix and policy brief | `outputs/11_policy/priority_matrix.md`, `policy_brief.md` |
| Model card (guideline 6.2) | `outputs/11_policy/model_card.md` |
| Composite index table | `processed_data/analysis/county_scores.parquet` |
| Reproducibility script | `scripts/run_analysis.py` |
| Data dictionary and processing log | `documentation/data_dictionary.md`, `documentation/processing_log.md` |
| Report figures and key numbers | `outputs/12_report/fig*.png` (Appendix B), `key_numbers.json`, `key_numbers.md` |

## Appendix B. Figure list

{FIGURE_TABLE}

## References

**Data sources** (observation period; where downloaded, from `raw_data/download_manifest.csv`; all downloaded 2026-11-21)
- US Census Bureau. TIGER/Line Shapefiles, counties, 2022 vintage. https://www2.census.gov/geo/tiger/TIGER2022/COUNTY/tl_2022_us_county.zip
- US Census Bureau. American Community Survey 5-year estimates, 2018-2022 (tables B28002, B28001, B19013, B15003, B03002, B18101, B01003, B01001, B25003). Census Data API, https://api.census.gov/data/2022/acs/acs5, and table-based Summary File, https://www2.census.gov/programs-surveys/acs/summary_file/2022/table-based-SF/
- Centers for Disease Control and Prevention / Agency for Toxic Substances and Disease Registry. Social Vulnerability Index 2022, US county database. https://svi.cdc.gov/Documents/Data/2022/csv/states_counties/SVI_2022_US_county.csv
- USDA Economic Research Service. Rural-Urban Continuum Codes 2023. https://ers.usda.gov/sites/default/files/_laserfiche/DataFiles/53251/Ruralurbancontinuumcodes2023.csv
- Federal Communications Commission. Broadband Data Collection, fixed broadband and provider summaries by geography, as of 2022-12-31 (file revision 2 May 2025). https://broadbandmap.fcc.gov/data-download/nationwide-data?pubDataVer=dec2022 (browser download)
- Federal Communications Commission. Form 477 county-level tier and connection data, December 2022 (files cover 2009/2014-2025). https://www.fcc.gov/sites/default/files/county_tiers_201406_202512.zip and https://www.fcc.gov/sites/default/files/county_connections_200906_202512.zip
- Microsoft. US Broadband Usage Percentages, October 2020. https://raw.githubusercontent.com/microsoft/USBroadbandUsagePercentages/master/dataset/broadband_data_2020October.csv
- Ookla. Speedtest open data, fixed broadband performance tiles, 2022 Q4. https://ookla-open-data.s3.amazonaws.com/parquet/performance/type=fixed/year=2022/quarter=4/2022-10-01_performance_fixed_tiles.parquet

**Price benchmark**
- Federal Communications Commission, Wireline Competition Bureau and Office of Economics and Analytics (2021, December 16). *Wireline Competition Bureau and Office of Economics and Analytics announce results of 2022 urban rate survey for fixed voice and broadband services* (Public Notice DA 21-1588, WC Docket No. 10-90), table on page 3. https://docs.fcc.gov/public/attachments/DA-21-1588A1.pdf
- Federal Communications Commission (2016). Lifeline order, FCC 16-38, paragraph 408 (2%-of-income affordability yardstick). https://docs.fcc.gov/public/attachments/FCC-16-38A1.pdf

**Published broadband studies**
- Han, X. (2026). *Explainable machine learning for broadband adoption disparities: Tract-level prediction and SHAP-based factor profiling*. arXiv:2608.29110 (preprint, not peer reviewed). https://arxiv.org/abs/2608.29110
- Martin, M. J. R. (2018, December 6). *For the first time, Census Bureau data show impact of geography, income on broadband internet access*. U.S. Census Bureau. https://www.census.gov/library/stories/2018/12/rural-and-lower-income-counties-lag-nation-internet-subscription.html
- Martin, M. J. R. (2019). *Deconstructing the digital divide: Identifying the supply and demand factors that drive internet subscription rates* (SEHSD Working Paper 2019-15). U.S. Census Bureau. https://www.census.gov/content/dam/Census/library/working-papers/2019/demo/sehsd-wp2019-15.pdf
- Purdue University Center for Regional Development and Indiana Office of Community and Rural Affairs. *Digital Divide Index* (accessed 2026-11-30). https://pcrd.purdue.edu/ruralindianastats/broadband/ddi.php
- U.S. Census Bureau. *2013-2017 ACS 5-year estimates: table and geography changes* (computer and internet tables first published; accessed 2026-11-30). https://www.census.gov/programs-surveys/acs/technical-documentation/table-and-geography-changes/2017/5-year.html

**Methods**
- Anselin, L. (1995). Local indicators of spatial association: LISA. *Geographical Analysis*.
- Anselin, L. *An Introduction to Spatial Data Science with GeoDa*, Volume 1, Section 16.5 "Significance and Interpretation" (multiple comparisons, FDR; accessed 2026-11-30). https://lanselin.github.io/introbook_vol1/sigandinterpretation.html
- Lundberg, S. M., and Lee, S.-I. (2017). A unified approach to interpreting model predictions. *Advances in Neural Information Processing Systems* (NeurIPS).
- OECD and European Commission Joint Research Centre (2008). *Handbook on Constructing Composite Indicators: Methodology and User Guide*. OECD Publishing.
- Papke, L. E., and Wooldridge, J. M. (1996). Econometric methods for fractional response variables with an application to 401(k) plan participation rates. *Journal of Applied Econometrics*.
