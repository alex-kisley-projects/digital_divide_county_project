# Mapping and explaining the digital divide across U.S. counties

*Technical report, IST 467 course project. County-level data for 2022, 3,144 counties (50 states and DC). Generated on 2026-12-03 by `scripts/12_report/12_report_figures.ipynb`; every number is read from `outputs/12_report/key_numbers.json`, which names the output file it came from.*

## Summary for a general audience

**What we asked.** Where in the United States do households go without a home internet subscription, who is most affected, and which counties should come first for help?

**What we found.**
- In the typical county, 83.5% of households have a broadband subscription. In the lowest county it is 36.0%. Low adoption is concentrated in the South, along the Mississippi Delta, in the Southwest and along the Texas border (Figure 1).
- Metro counties are ahead of rural ones: the typical metro county has 87.3% of households connected against 81.5% in non-metro counties, and in the typical metro county 100/20 Mbps service reaches 18.6 percentage points more of the homes.
- In the priority counties, the adoption model links low adoption more to income and education than to access. On average it links low income and education to 6.0 points lower predicted adoption there, and weaker access (infrastructure and rurality) to 1.3 points. Access still counts: it lowers predicted adoption by at least half a point in 242 of the 367 priority counties. These are patterns in a model, not measured barriers, and the role of access may be understated (Section 6).
- 367 counties are among the most socially vulnerable and the least connected at the same time. Inside them, 27.4% of households have no broadband subscription, against 11.2% in the other counties: a household there is 2.44 times as likely to be unconnected as one in the other counties.
- **A county list will not reach most people.** These counties are 11.7% of all counties but hold only 6.1% of the nation's unconnected households; 77.9% of unconnected households live in metro counties. Los Angeles County alone has about 329,000 households without a subscription.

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

The outline states six hypotheses. Their verdicts, with the number behind each, are in the table at the end of Section 5 and in the matching subsections. Three of them do not hold as written: H3 was not tested as stated, H4 is not supported as stated, and H5 is not supported for weighting and was not tested for imputation. H1, H2, and H6 are partly supported.

## 2. Data and sources

The unit is the county (or county equivalent): 3,144 counties in the 50 states and DC (51 state codes), defined by the SVI 2022 and TIGER 2022 county set. Eight sources were joined onto the TIGER base map with left joins on the five-digit FIPS code, each join checked to be one-to-one, so every county row was kept. Values are present for every county in SVI, ACS adoption, the Form 477 tier codes and RUCC; for 99.7% of counties in the BDC availability data (3,135 counties), 99.9% in Ookla (3,140), 99.3% in Microsoft (3,122) and 97.5% for the Form 477 connection counts (3,064). The final table has 76 columns (`processed_data/final/county_digital_divide.parquet`). All variables are defined in `documentation/data_dictionary.md`; every decision is in `documentation/processing_log.md`; the match and missing-value tables are in the quality report, `outputs/quality_report.html`.

**As-of dates.** The sources describe different periods, so one anchor year (2022) was chosen and each source aligned as closely as it allows:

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

**Temporal mismatches, stated plainly.**
- **Microsoft usage is from October 2020**, two years older than the FCC availability data (December 2022). It is used only as a robustness check and in the cross-source comparison (`usage_gap`), never as a same-period outcome.
- **ACS 2018-2022 is a five-year average**, centered on 2020, while availability is a December 2022 snapshot. Adoption therefore lags availability; a county that gained service in 2022 still shows its earlier adoption.
- RUCC 2023 codes rest on the 2020 Census.

**Coverage.** Values are present for 99.55% of counties on all eight key variables (the outline's target is 95%). Missing values are kept with their reason, never filled across sources: 9 Connecticut planning regions have no FCC BDC data (BDC still uses the old counties); 22 counties have no Microsoft value; 4 counties have no Ookla speed tile; 80 counties have withheld Form 477 connection counts. Flags: 200 counties with fewer than 100 Ookla tests (`ookla_low_sample`); 7 counties with high ACS sampling error (`acs_high_moe`: the coefficient of variation, (MOE / 1.645) / estimate, is above 0.30 for the broadband rate or for median income, or income is missing); and 59 counties where Microsoft usage exceeds FCC availability (`usage_gt_avail_flag`).

**Derived measures (Obj2).**
- `adoption_rate`: ACS B28002, households with a broadband subscription of any type / all households.
- Two availability-adoption gaps. `broadband_gap` (the "any type" gap) is FCC 25/3 availability (wired and licensed fixed wireless) minus `adoption_rate`, which includes cellular-only plans. `broadband_gap_wired` is the same availability minus `acs_wired_rate`, the share of households with a wired subscription: a nearly like-for-like comparison of wired service offered with wired service taken (the availability side also counts licensed fixed wireless, which adds 2.5 points of availability in the median county).
- `speed_ratio`: Ookla download / 100 Mbps.
- `affordability_index`: median household income / a year of service at $75.93 a month. That price is the FCC's 2022 reasonable-comparability benchmark for 25/3 Mbps with unlimited data (FCC Public Notice DA 21-1588), a rate ceiling for subsidized carriers built from the FCC's Urban Rate Survey, not an average price. `affordable_price_2pct` is 2% of monthly median household income. The 2% figure comes from the FCC's 2016 Lifeline order, which uses it for low-income households' disposable income as a yardstick for tracking change rather than a fixed line of what is affordable; here it is applied to each county's median income.
- `technology_mix`: number of terrestrial technologies reaching at least 5% of locations.
- The composite `digital_vulnerability_score` (Section 4) and the rule flag `priority_intervention` (Section 5.5).

## 3. Methods

Each step has a project notebook in `scripts/` that runs top to bottom on the real data; this report reads only their saved outputs.

- **Modeling frame (Phase 0).** Explanation first, ranking second (`documentation/modeling_frame.md`). Every split, bootstrap, model and SHAP computation uses seed 467; settings and feature lists are in `config/analysis.yaml`.
- **Exploratory analysis (Phase 1).** Distributions and missingness; Spearman screening with Holm correction; Kruskal-Wallis tests with Dunn post-hoc tests and effect sizes (epsilon squared, Cliff's delta); metro minus non-metro medians with stratified bootstrap intervals; global Moran's I and Local Moran's I (LISA) on Queen contiguity weights, computed in an equal-area projection (EPSG:5070).
- **County archetypes (Phase 2).** K-means on standardized SVI, connectivity, density and demographic features (k = 7, a trade-off explained in Section 5.5), compared with Gaussian mixtures and Ward clustering and checked by bootstrap stability.
- **Prediction (Phase 3).** 9 models for `adoption_rate` (income-only baseline, OLS, fractional logit, ridge, lasso, elastic net, random forest, LightGBM default and tuned) and for the priority class. Because neighboring counties are similar (Moran's I = 0.491), ordinary random cross-validation would overstate accuracy. The default test holds out whole spatial blocks (5 blocks from k-means on county coordinates): the median held-out county lies 320 km from the nearest county the model was trained on. Contrary to the usual framing, holding out one state at a time (51 folds) is the *less* strict test here: a held-out county's nearest training county is usually just across the state line (median 82 km), so the model sees close neighbors of every test county. LightGBM is tuned by nested cross-validation (3 inner folds), so the folds that score a model never chose its settings. Intervals come from a cluster bootstrap over the 51 states, DC counted as a state (the course asks for spatial folds, but 5 folds are too few clusters; Section 8). Because priority-setting is a ranking task, we also report the share of the national household adoption gap held by the top 10% of counties (top-k capture).
- **Explanation (Phase 4).** TreeSHAP values computed on held-out spatial folds (each county explained by a model that did not see its block), grouped into feature families; state-bootstrap intervals for the ranking; dependence plots, interaction values and accumulated local effects (ALE: the average change in the prediction as one feature moves through small intervals of its observed values, which avoids the unrealistic feature combinations a partial dependence plot can create); SHAP-based county profiles; separate models for the cross-source discrepancies `usage_gap` and `speed_ratio`. SHAP values describe what the model associates with its prediction, not causal effects.
- **Robustness (Phase 5).** Imputation strategies (complete case, median, MICE) and a stress test; Microsoft as a feature; two Form 477 outcomes (the subscription tier code, and connections per household); exclusion of flagged counties; winsorizing; 16 variants of the priority rule; cross-source correlations; a logit for the usage-above-availability flag; and a partial tract-level check of aggregation bias.
- **Policy translation (Phase 6).** The composite index, the H4 concentration test, intervention tiers from each priority county's SHAP values, the model card and the policy brief.

## 4. Composite index: `digital_vulnerability_score`

**Construction.** Four components, each turned into a percentile rank oriented so that higher means more vulnerable: SVI overall; 1 minus adoption; 1 minus FCC 100/20 availability; reversed Ookla download speed. The score is their equal-weight mean, so social vulnerability carries 25% and the three connectivity deficits 75%. This differs from the course guide's definition (overall SVI plus `broadband_gap`); the difference and its effect are below and in Section 8.

**Validation.**
- *Internal consistency:* Cronbach's alpha 0.66 for the four components and 0.76 for the three connectivity deficits alone. A principal component analysis finds two dimensions (connectivity, 51.9% of the variance; social vulnerability, 28.3%): the index deliberately combines two ideas, which is why alpha is moderate.
- *External validation:* two indicators from other sources, not used in the index, move with it in the expected direction: Spearman -0.74 with Microsoft usage and -0.78 with the Form 477 subscription tier.
- *Convergent checks:* the score also tracks median income (-0.71), the share of households without a computer (0.69), the cellular-only share (0.48) and the bachelor's share (-0.68). These come from the same ACS survey as adoption or overlap with SVI's own inputs, so they show consistency, not independent validity.
- *Leave one out:* dropping any one component keeps a rank correlation of at least 0.937 with the full score.
- *Weights:* under random weights the ranking keeps a mean Spearman correlation of 0.914 with the equal-weight ranking (worst case 0.549), and on average 76.3% of the top decile stays in the top decile. The median county's 90% rank interval is 1,022 places wide, so **deciles, not exact ranks, should be published**. Among the weighting schemes, two equal pillars (SVI 50%, connectivity 50%) moves the ranking most (Spearman 0.897).
- *The course guide's definition:* built as the guide defines it, z(SVI overall) + z(`broadband_gap`) with equal weights, the index ranks counties almost independently of the project index (Spearman 0.040; 10.5% of the top decile shared); with the wired gap instead, Spearman 0.214 (14.9% shared). A likely reason is that the gap is large where wired service is widely offered but subscriptions lag, which is not where social vulnerability concentrates, while the project index scores low adoption and low availability as separate deficits. The four-part index is kept as the headline because it measures vulnerability on both the supply and the use side.
- *Use:* the score separates the rule's priority counties well (AUC 0.913), but this is partly circular, because two of the four components are the rule's own columns.

The highest-scoring county is Issaquena County, MS. The running example, Cuyahoga County, OH, scores 0.321 (rank 2,478 of 3,144). Figure 2 maps the deciles.

![Figure 2: composite index deciles](../outputs/12_report/fig02_dvs_decile_map.png)

*Figure 2. Composite digital vulnerability score by national decile (10 = most vulnerable). Source: `county_scores.parquet` (step 11).*

## 5. Results

### 5.1 RQ1: the state of the divide

- **Availability (RQ1.1).** In the median county, wired or licensed fixed-wireless service reaches 86.1% of residential locations at 25/3 Mbps, 79.3% at 100/20 Mbps, 73.3% at 250/25 Mbps and 22.3% at gigabit speed. Of the 3,135 counties with BDC data, 40.2% have 25/3 service at 90% or more of locations, 30.0% have 100/20 and 23.5% have 250/25. Counted by locations rather than counties, 92.7% of all residential locations can get 25/3, 89.7% 100/20 and 86.9% 250/25: the shortfall is concentrated in the many small counties.
- **Adoption (RQ1.2).** Median adoption is 83.5%; one county in ten is below 73.4% (Figure 1).
- **The two availability-adoption gaps (RQ1.2).** The any-type gap (availability minus adoption of any type) has a median of 2.2 percentage points; one county in ten has a gap above 14.2 points. It is negative in 1,380 counties, mainly because the ACS counts cellular-only and satellite plans that the FCC wired grouping leaves out. The wired gap compares nearly like with like (Figure 3): the median county has wired subscriptions in 61.8% of households, the gap has a median of 20.4 points (one county in ten above 35.5), and it is negative in only 306 counties. The two gaps rank counties similarly (Spearman 0.814). The any-type gap shows how far wired availability is from all subscriptions; the wired gap shows how much wired service is offered but not taken up.
- **Performance (RQ1.3).** Median Ookla download speed is 167 Mbps, upload 43 Mbps and latency 31 ms; one county in ten measures below 66 Mbps.
- **Affordability (RQ1.4).** Median county household income is $60,938; 2% of it is $101.56 a month. The FCC benchmark of $75.93 a month, a price ceiling rather than what households pay on average, takes 1.5% of the median county's income and exceeds the 2% yardstick in 331 of 3,143 counties (10.5%). With one national price, `affordability_index` ranks counties exactly like income, so it adds no information of its own and is not used in the models or the clustering.
- **Technology and competition (RQ1.5).** The median county has 12 residential fixed providers; 82.7% of counties have four or five terrestrial technologies reaching at least 5% of locations; fiber reaches 27.4% of locations in the median county.

![Figure 1: adoption map](../outputs/12_report/fig01_adoption_map.png)

*Figure 1. Share of households with a broadband subscription, ACS 2018-2022. Source: project dataset (step 04).*

![Figure 3: wired availability minus wired subscriptions](../outputs/12_report/fig03_wired_gap_map.png)

*Figure 3. FCC 25/3 availability (wired and licensed fixed wireless) minus the share of households with a wired subscription, in percentage points. Orange: wired service offered but not taken up; purple: more wired subscriptions than the availability measure. Connecticut has no BDC data.*

### 5.2 RQ2: geography and urban-rural differences

- **Urban-rural (RQ2.1).** The metro minus non-metro difference in median adoption is 5.8 percentage points (95% CI 5.4 to 6.3). Gaps in supply are larger: 12.6 points at 25/3 Mbps (95% CI 11.3 to 14.0), 18.6 points at 100/20 Mbps (95% CI 17.0 to 19.9), and 82.5 Mbps in measured download speed (95% CI 77.6 to 86.9) (Figure 4). Availability here uses the project's BDC grouping (wired and licensed fixed wireless). Rurality class explains a moderate share of the variation in adoption (Kruskal-Wallis epsilon squared 0.212). RUCC distinguishes metro, non-metro adjacent and non-metro remote counties, not "suburban" (Section 8).
- **States and regions (RQ2.2).** The South has the lowest median adoption (80.9%) and holds 318 of the 367 priority counties (22.4% of its counties); the Northeast has the highest (86.8%) and none. The states with the lowest county median adoption are MS and NM (74.4% and 76.4%); the highest is RI (90.8%). By the any-type gap (state median of county gaps), ND has the largest (14.1 points: service offered but not taken up) and AK the most negative (-38.4 points), where reported adoption exceeds the FCC's wired grouping.
- **Within versus between states (RQ2.4).** 78% of the variation in county adoption lies within states, not between them, so state averages hide most of the divide.
- **Spatial clusters (RQ2.3).** Adoption is strongly clustered in space (global Moran's I 0.491, permutation p ≤ 0.001, the smallest value the permutation test can give; availability 0.435, the any-type gap 0.396, speed 0.377). At p < 0.05, LISA finds 406 low-low counties (low adoption surrounded by low adoption) and 516 high-high counties (Figure 5). That cut-off does not allow for testing every county at once: with a false discovery rate correction (Benjamini-Hochberg, 5%), 465 of the 997 significant counties remain, among them 167 low-low and 277 high-high counties. 61.6% of the low-low counties are in the most vulnerable SVI quartile; put the other way, low-low clusters make up 31.8% of that quartile but 1.0% of the least vulnerable one (map: `outputs/06_eda/lisa_adoption_svi_map.png`).
- **Within counties (RQ2.5, partial).** Rebuilding adoption for 83,083 census tracts from the ACS shows that 66.3% of tract-level variation lies within counties (50.5% after removing survey noise). Tract-level FCC availability and Ookla speeds were not built in this project, so within-county availability gaps were measured only from the BDC urban/rural split (Section 5.6, H6).

![Figure 4: urban-rural gap](../outputs/12_report/fig04_urban_rural_gap.png)

*Figure 4. Metro minus non-metro medians with 95% bootstrap intervals. Source: `outputs/06_eda/urban_rural_gap.csv`.*

![Figure 5: LISA map](../outputs/12_report/fig05_lisa_adoption_map.png)

*Figure 5. Local Moran's I clusters of adoption at p < 0.05, not corrected for multiple testing (465 of the 997 significant counties remain under a false discovery rate correction). Source: `processed_data/analysis/lisa_clusters.parquet`.*

### 5.3 RQ3: what is associated with low adoption

- **SVI and outcomes (RQ3.1, H1).** Counties with higher SVI have lower adoption: Spearman rho -0.376 (95% CI -0.405 to -0.345). The association holds inside each rurality class (metro -0.33, non-metro adjacent -0.47, non-metro remote -0.40; every interval below zero). For availability the picture splits: lower with higher SVI outside metros (adjacent -0.16, remote -0.17) but slightly *higher* in metro counties (0.07, 95% CI 0.02 to 0.13). Measured speed is not lower in high-SVI counties (metro 0.12, remote 0.12). These are moderate to weak associations.
- **Which factors matter most (RQ3.2, RQ3.3).** In OLS with all 26 standardized features, one standard deviation higher log income goes with 3.41 points higher adoption (p < 0.001) and one SD more bachelor's degrees with 1.74 points (p < 0.001), holding the other features fixed, including availability. All OLS p-values use HC3 standard errors, which stay valid when the error variance differs across counties. SVI overall adds nothing once its parts are in the model (0.04 points, p = 0.965); its variance inflation factor of 103 shows it is almost a combination of the other features, so its coefficient cannot be read on its own. In the SHAP analysis of the tuned LightGBM model (Figure 6), the income and education family carries 42.9% of total mean |SHAP|, infrastructure and speed 16.5%, rurality 11.8%, the SVI themes 11.0% and race and ethnicity 10.6%. Median income contributes on average 2.51 points (absolute) to a county's prediction (95% interval 2.34 to 2.71); FCC 25/3 availability ranks 11 of 26. These shares describe what the model relies on to predict adoption, not causal effects.
- **Which SVI theme (RQ3.2).** Among the four themes, minority status matters most to the model: `svi_minority` ranks 3 of 26 features by mean |SHAP| (95% rank interval 3 to 4). Housing and transport ranks 14, socioeconomic status 20 and household composition 25, low because income and education already carry most of their information. The minority theme is not a stand-alone effect: it summarizes the race and ethnicity shares that sit in the same model (variance inflation factor 12), and in OLS, holding those shares and income fixed, its coefficient turns positive (+0.88 points per SD, p 0.010). Its SHAP importance reflects the race and income mix it summarizes.
- **Race, disability and tenure after controlling for availability (RQ3.3).** The race and ethnicity shares and the share of all remaining groups (American Indian and Alaska Native, Asian, multiracial and others) sum to one. Each race coefficient therefore compares that group with the remaining groups left out of the model, holding the other shares fixed; it is not the effect of that share alone. The white non-Hispanic share also has a variance inflation factor of 14, so these coefficients are imprecise. Read that way (points of adoption per SD, availability included): white non-Hispanic share +2.73 (p < 0.001), Hispanic share +0.74 (p 0.007), Black non-Hispanic share -0.03 (p 0.927), relative to the remaining groups; disability rate +0.11 (p 0.556); renter share +0.35 (p 0.115). Once income, education and availability are held fixed, disability and tenure show no clear association. These p-values treat counties as independent, but the OLS residuals are still spatially clustered (Moran's I 0.206), so they are too small: results near p = 0.01, such as the Hispanic share and the minority theme, are suggestive, not findings.
- **Size and shape of the effects.** The accumulated local effect of education is 1.69 points of adoption per 10 points of bachelor's share. The income effect is not linear: moving median income from $50,000 to $60,000 is associated with 2.93 more points of adoption, from $90,000 to $100,000 with only 0.37; income's SHAP value turns from negative to positive near $58,381. These describe the fitted model, not what a program would achieve.
- **Across urban-rural classes (RQ3.4).** The SVI-adoption association is strongest in non-metro adjacent counties and weakest in metro counties (rho values above); rurality itself keeps an independent association in OLS (-0.46 points per SD of the RUCC code, p 0.001).

![Figure 6: SHAP importance](../outputs/12_report/fig06_shap_importance.png)

*Figure 6. Mean absolute SHAP value per feature (left, with 95% bootstrap interval over states) and share per feature family (right). SHAP values describe model associations, not causal effects.*

**Model performance (Figure 7).** Under spatial-block cross-validation the tuned LightGBM explains R² = 0.629 of the variation in adoption (95% CI 0.584 to 0.663), against 0.506 for income alone (95% CI 0.454 to 0.552) and 0.595 for OLS: a gain of 0.123 over income alone (95% CI 0.091 to 0.152). Tuning itself adds little: tuned minus default LightGBM is +0.0075 in R² (95% CI -0.003 to 0.018), within noise. Rank agreement with observed adoption is Spearman 0.810. Random cross-validation is optimistic (default LightGBM 0.648 against 0.622 under spatial blocks); holding out whole states gives 0.629, slightly higher than spatial blocks, as expected for the test that is less strict here (Section 3). For the priority class, the tuned LightGBM reaches AUC 0.942 (95% CI 0.913 to 0.965) against 0.893 for income alone, a gain of 0.049 (95% CI 0.022 to 0.076). This AUC is optimistic: the priority label is built from SVI and adoption, and the classifier's features rebuild SVI (R² 0.85), so the score partly measures how well the model re-derives the rule. Plain logistic regression does as well (0.949; LightGBM minus logistic -0.007, 95% CI -0.020 to 0.005).

**Top-k capture (Figure 8).** Ranked by predicted households without broadband, the top 10% of counties hold 38.2% of the national household adoption gap under the LightGBM ranking (95% CI 34.4% to 42.4%) and 36.3% under the income-only ranking. The difference, 1.9 percentage points (95% CI -1.2 to 5.0), includes zero: **the model ranks counties better overall, but does not capture a clearly larger share of the gap in the top 10%**. Income alone is a strong screening rule.

![Figure 7: model performance](../outputs/12_report/fig07_model_performance.png)

*Figure 7. Out-of-fold R² and AUC by model and validation protocol, with 95% intervals for the headline models. Source: `outputs/08_models/model_performance.csv`, `model_performance_ci.csv`.*

![Figure 8: top-k capture](../outputs/12_report/fig08_topk_capture.png)

*Figure 8. Share of the national household adoption gap held by the highest-ranked counties. Source: out-of-fold predictions (step 08).*

### 5.4 RQ4: do the data sources agree?

- **Alignment (RQ4.1).** FCC 25/3 availability and Ookla download speed agree moderately (Spearman 0.57, 95% CI 0.54 to 0.60); FCC availability and Microsoft usage 0.66; Ookla and Microsoft 0.63. Agreement is much weaker in remote counties (0.35) than in metro counties (0.64) (Figure 9).
- **Where usage exceeds availability (RQ4.2, RQ4.3).** The 59 counties where Microsoft's 2020 usage exceeds FCC 2022 availability are associated with rurality (odds ratio 2.14 per SD of the RUCC code, 95% CI 1.60 to 2.87) and with the SVI minority-status theme (2.52, 95% CI 1.78 to 3.59), not with SVI overall (0.96, 95% CI 0.74 to 1.24). With so few flagged counties the intervals are wide.
- **Explaining the discrepancies (RQ4.2).** A model of `usage_gap` explains R² = 0.381 under spatial CV; its strongest features are `fcc_avail_100_20`, `acs_bachelors_plus`, `ookla_dl_mbps`. A model of `speed_ratio` without any Ookla column explains 0.578.
- **SVI against ACS.** The quality report compares SVI's no-internet share with the ACS no-internet rate (Spearman 0.969). This is a transcription check, not independent validation: SVI 2022 is built from the same ACS 2018-2022 tables.
- **H2.** The availability-usage gap is larger in low-income counties (bottom vs top income quartile: 12.9 points, Cliff's delta 0.40, a medium effect) and in non-metro counties (7.7 points, delta 0.26, small), but not in high-SVI counties (1.1 points, delta 0.03, p = 0.30). The gap mixes 2020 usage with 2022 availability.
- **H3.** H3 compares FCC advertised speeds with measured speeds. The BDC county summary files used here hold availability shares; the location-level BDC files, which carry maximum advertised speeds, were not downloaded, so **H3 was not tested as stated**. A proxy is reported for information: the percentile rank of FCC 100/20 availability minus the percentile rank of Ookla speed (positive = better on paper than measured). Remote counties are more often better on paper than measured (7.6% of remote counties against 0.8% of metro counties; Cliff's delta +0.21, small). High-SVI counties show the opposite (delta -0.21).

![Figure 9: cross-source agreement](../outputs/12_report/fig09_cross_source.png)

*Figure 9. Spearman rank correlation between pairs of broadband measures, overall and by county group, with 95% bootstrap intervals. Source: `outputs/10_robustness/cross_source_correlations.csv` (step 10).*

### 5.5 RQ5: which counties come first

- **The rule (RQ5.1).** A county is a priority when its SVI is at or above the 75th percentile (0.7500) and its adoption at or below the 25th percentile (78.7%). 367 counties meet both, almost twice the 196.5 expected if vulnerability and adoption were unrelated.
- **Archetypes (RQ5.2).** K-means finds 7 county types (Figures 10 and 11). The number of types is a trade-off, and the indices disagree: k = 3 has the best silhouette (0.189, against 0.16 at k = 7), Calinski-Harabasz index (816, against 546) and bootstrap stability (0.967); k = 7 has the lowest Davies-Bouldin index (1.565, against 1.595 at k = 3) and the highest stability among k = 5 to 10 (0.900), and it separates profiles that k = 3 and 4 merge, which RQ5.2 needs. Priority status was not used to choose k. A label describes the typical member of a cluster, not every county in it: Nome Census Area, AK, sits in the "High-Vulnerability Rural, High Hispanic Share" cluster with 2% Hispanic residents. Two of the clusters, High-Vulnerability Rural, High Hispanic Share and High-Vulnerability Multiple-Barrier, hold 74.9% of the priority counties. The taxonomy is one useful partition, not a natural one: agreement with other algorithms is low at k = 7 (adjusted Rand index, 1 for identical partitions and 0 for chance agreement: 0.31 with a Gaussian mixture, 0.38 with Ward clustering, below the course's 0.7 benchmark), while at k = 3 and 4 a diagonal Gaussian mixture agrees with K-means at 0.73 and 0.72. On average a county's K-means cluster is confirmed by only 65% of four cross-checks (weighted K-means, Gaussian mixture, Ward, bootstrap stability of at least 0.5; `cluster_consensus`), although single-algorithm assignments are stable under resampling (mean stability 0.90).
- **Intervention tiers.** Summing each priority county's SHAP values into three levers (income and education; access, meaning infrastructure and rurality; needs, meaning age, disability and housing) gives the priority matrix (Figure 12, `outputs/11_policy/priority_matrix.md`). A tier name says what the model links the county's low predicted adoption to; it is not a measured barrier:

| Tier (model-based) | Counties | Households without broadband | Suggested logic |
|---|---|---|---|
| Affordability + access | 206 | 315,213 | subsidy and affordable plans with targeted deployment |
| Affordability-limited | 117 | 487,469 | demand-side subsidy, income-adjusted pricing, devices, skills |
| Multiple-barrier | 26 | 36,336 | integrated pilot, evaluated before scaling |
| Infrastructure-poor rural | 10 | 8,781 | supply-side deployment with price protection |
| No dominant barrier | 6 | 43,670 | examine each county individually |
| Rural-elderly | 1 | 4,005 | deployment plus age-appropriate digital literacy |
| Needs-led (metro) | 1 | 2,533 | literacy, accessibility and device support |

A further 99 "watch" counties are not rule priorities but are priorities under at least half of the alternative rules. SHAP-based profiles are weak (silhouette 0.188; the first principal component holds 74% of the SHAP variation), so the tiers describe positions along mostly one income-led gradient rather than sharply separated types.

![Figure 10: cluster map](../outputs/12_report/fig10_cluster_map.png)

*Figure 10. County archetypes from K-means. Source: `processed_data/analysis/county_clusters.parquet` (step 07).*

![Figure 11: cluster profiles](../outputs/12_report/fig11_cluster_profiles.png)

*Figure 11. Median of each feature by archetype, in real units; color shows distance from the national median.*

![Figure 12: priority tiers](../outputs/12_report/fig12_priority_tier_map.png)

*Figure 12. Priority counties by model-based intervention tier; hatched counties are watch counties. SHAP values describe model associations, not causal effects.*

- **H4: concentration. Not supported as stated.** H4 expects a small set of counties to hold a disproportionate share of the divide. The 367 priority counties are 11.7% of counties and 2.6% of households, and hold 6.1% of households without a subscription (95% CI 5.3% to 7.0%): less than their share of counties. By contrast, the 367 counties with the most unconnected households, the same number of counties, hold 60.5% of the divide (Figure 13). Per household, the priority counties have 2.35 times the national non-adoption rate (95% CI 2.27 to 2.45), or 2.44 times the rate in the other counties; that follows from the selection rule, which picks counties with bottom-quartile adoption, so it describes the list and is not support for H4. Non-adoption across households is only moderately unequal (Gini 0.218).
- **H5: robustness of the list (RQ5.3).** Overlap between two lists is measured by the Jaccard index: the counties on both lists divided by the counties on either (1 = identical). This report counts the list as robust to a choice when the Jaccard index with the baseline is at least 0.70. *Weighting: not supported.* Household-weighted percentiles give a list with Jaccard 0.511, and the Form 477 outcome gives 0.446. *Imputation: not tested.* The rule's two inputs have 0 missing values, so no imputation choice can change the list. The variants that replace observed adoption with model-predicted adoption give Jaccard 0.679 to 0.684 with the baseline (and agree with each other at 0.98 or more), but they test prediction, not imputation. *A stable core:* 255 of the 367 counties are priorities in at least 80% of 16 rule variants (Figure 14c); 190 more counties are priorities in 50-79% and 547 in fewer than half.

![Figure 13: H4 concentration](../outputs/12_report/fig13_h4_concentration.png)

*Figure 13. Concentration of households without a subscription (left) and two ways to pick 367 counties (right). Source: `outputs/11_policy/h4_concentration_curve.csv`, `h4_group_shares.csv` (step 11).*

### 5.6 RQ6: robustness

- **Missing data (RQ6.1, RQ6.2).** Only 14 counties miss any model feature. Complete-case, median and MICE imputation change R² by at most a few thousandths; across all 12 scenarios except the two Form 477 outcomes, R² moves by at most 0.016 and the SHAP ranking keeps a rank correlation of at least 0.951 with the baseline (thresholds for a material change: 0.02 and 0.90) (Figure 14).
- **Flagged counties (RQ6.3).** Dropping the 200 low-sample Ookla counties raises R² from 0.633 to 0.649, but the baseline already scores 0.650 on the same counties: they are harder to predict, they do not distort the model.
- **The outcome choice.** Both Form 477 outcomes change the results materially. With the subscription tier code, which agrees only moderately with ACS adoption (Spearman 0.622), the SHAP ranking changes (rank correlation 0.467) and infrastructure features move to the top. With connections per household (residential connections × 1,000 ÷ ACS households, the course guide's route for connection counts), 3,064 counties have counts; 473 rates are capped at 1 and 1,506 counties are flagged because rounding the counts to thousands dominates the rate. This rate agrees less with ACS adoption (Spearman 0.457; 0.577 without the flagged counties), the model explains R² = 0.252 of it, and its SHAP ranking correlates with the ACS model's at 0.401. On the counties with connection data, the ACS-trained ranking captures 0.383 of the ACS household gap in its top 10%, clearly more than the tier-trained (0.263) and connections-trained (0.304) rankings. On the two Form 477 gaps the rankings are close: on the connections gap the connections-trained ranking captures 0.281 against 0.258 for the ACS ranking, and on the tier gap the tier-trained ranking captures 0.267 against 0.250. These differences are small and have no interval, and among counties without the rounding flag the order on the tier gap reverses (tier-trained 0.229, ACS-trained 0.231). Scoring every ranking on the ACS gap alone therefore favors the ACS outcome; on the Form 477 gaps no ranking is clearly better. Adding Microsoft usage as a feature makes it the number 3 feature but barely changes accuracy.
- **H6 and aggregation (RQ6.4, partial).** Tract data exist here only for the ACS features. 66.3% of tract-level variation in adoption lies within counties, 50.5% after removing survey noise. A tract-level model and the county model rank income and education first and second; their SHAP rankings correlate at 0.64, and the disability rate changes sign between levels (SHAP direction +0.61 at county level, -0.93 at tract level). Within-county spread grows only weakly with county size (Spearman 0.141). Metro counties with a rural part (775 counties) have a larger urban-rural gap in 100/20 availability than other metro counties: median 24.5 against 20.9 points on the project's BDC grouping (wired and licensed fixed wireless), and 19.4 against 14.3 points with any terrestrial technology. That part of H6 is weak: a difference of 3.7 points between two medians, with no interval.
- **Boundary choices (RQ6.2).** Not tested: the project uses one county set, TIGER 2022 with the Connecticut planning regions, so results under other boundaries (old Connecticut counties, tracts aggregated differently) are unknown.
- **Temporal stability.** Not run. The project downloaded one ACS wave (2018-2022). A second, non-overlapping wave exists: the ACS computer and internet tables were first published for all counties in the 2013-2017 5-year release (U.S. Census Bureau, 2013-2017 table changes), so training on 2013-2017 and predicting 2018-2022 is possible and is left for later work.

![Figure 14: sensitivity](../outputs/12_report/fig14_sensitivity.png)

*Figure 14. Change in R² and SHAP rank agreement per scenario (a, b) and overlap of each alternative priority rule with the baseline list (c). SHAP values describe model associations, not causal effects.*

### 5.7 Hypothesis verdicts

| Hypothesis | Verdict | The number behind it |
|---|---|---|
| H1: higher SVI, lower availability, adoption and performance, controlling for urban-rural class | **Partly supported: adoption is lower with higher SVI in every rurality class; availability only outside metro counties; measured speed is not lower** | Adoption: rho -0.33 to -0.47 in every rurality class, all intervals below 0. Availability: lower outside metros (-0.17) but higher in metros (0.07). Speed: not lower (0.12 in metros) |
| H2: availability-usage gap larger in high-SVI, low-income and rural counties | **Partly supported: larger in low-income and non-metro counties, not in high-SVI counties** | Low income: delta 0.40 (medium); rural: 0.26 (small); high SVI: 0.03, p = 0.30 (no difference) |
| H3: FCC availability exceeds measured performance more in rural and high-SVI counties | **Not tested as stated: the location-level BDC files with advertised speeds were not downloaded; a proxy is reported for information** | Proxy, remote vs metro: Cliff's delta +0.21 (small); high vs low SVI: -0.21 (opposite direction) |
| H4: worst-on-both counties hold a disproportionate share of the divide | **Not supported as stated** | 11.7% of counties hold 6.1% of unconnected households; the 367 counties with the most unconnected households hold 60.5%. The higher per-household rate (2.35 times the national rate) follows from the selection rule |
| H5: priority list robust to imputation and weighting | **Weighting: not supported. Imputation: not tested (threshold: Jaccard of at least 0.70)** | Household weighting Jaccard 0.511; rule inputs have 0 missing values; 255 of 367 counties robust across 16 variants |
| H6: county aggregation masks within-county heterogeneity, especially in large mixed metro counties | **Partly supported, and only partly testable (ACS tracts and the BDC urban/rural split); the part about mixed metro counties is weak** | 66.3% of tract adoption variation within counties (50.5% without survey noise); size link weak (rho 0.141); mixed metro gap 24.5 vs 20.9 points (a difference of 3.7, no interval) |

## 6. Interpretation and what is new

1. **In the model, demand weighs more than supply, but both count.** In the priority counties the model links low income and education to 6.0 points lower predicted adoption on average, and weaker access to 1.3 points; only 10 counties are mainly access-linked, but access lowers predicted adoption by at least half a point in 242 of 367. Service is thinner there too (the average priority county has 57% of locations able to get 100/20 Mbps service, against 75% elsewhere). These are associations in a cross-section, not measured barriers: the data cannot say how much adoption a new network or a subsidy would add. The supply share may also be understated, for two reasons: availability is measured in December 2022, after the adoption it is compared with (ACS 2018-2022, centered on 2020), and the ACS outcome counts cellular-only plans, which do not need wired service.
2. **Two readings of concentration.** Per household, the worst-on-both counties have 2.35 times the national non-adoption rate (2.44 times the rate in other counties). In absolute numbers most unconnected households live in large metro counties. Place-based and people-based programs answer different questions.
3. **The outcome definition changes the story.** With ACS adoption (which counts cellular-only plans) income leads; with either Form 477 outcome, infrastructure moves up. Any statement about which factors matter most depends on which measure of adoption is used, and this report uses ACS.
4. **How this compares with published work.** The Census Bureau's first county-level release of ACS internet data found subscription rates in rural and lower-income counties about 13 percentage points below the national average (Martin, 2018), and a Census working paper that paired county ACS rates with FCC availability found that supply, demographic and structural demand factors all shape county subscription rates (Martin, 2019). The metro-nonmetro gap and the two-sided model here agree with both. Purdue's Digital Divide Index also combines an infrastructure-and-adoption score with a socioeconomic score (Purdue Center for Regional Development), the same two sides as the composite index in Section 4. The closest design is a 2026 tract-level study with LightGBM, spatial and state-held-out cross-validation and SHAP (Han, 2026; a preprint, not peer reviewed): it also finds income and education leading, and reports that its model captures 38.0% of the tract adoption gap in the top 10% against 35.2% for an income-only rule. At county level the gain here is of similar size (38.2% against 36.3%), but its 95% interval includes zero, so this report does not claim a gain.

## 7. Policy recommendations

Each recommendation is tied to a finding above; who acts is named. Tier names are model-based labels. Full detail: `outputs/11_policy/policy_brief.md` and `priority_matrix.md`.

1. **Affordability first in the 117 affordability-limited and 206 affordability-plus-access counties**, where the model links low adoption mainly to income and education (state digital-equity offices, through libraries, schools and community groups): income-based low-cost plans, devices and digital-skills support. Examples: Cameron County, TX (74% connected, $47k income); San Juan County, NM (67% connected, $51k income); Robeson County, NC (70% connected, $39k income).
2. **Pair every subsidized build with an affordable plan in the 206 counties where the model links low adoption to both income and access** (BEAD sub-grantees and state broadband offices): 90% of these counties are non-metro. Examples: Apache County, AZ (47% connected, $37k income); Washington Parish, LA (70% connected, $42k income); Duplin County, NC (76% connected, $49k income).
3. **Pilot and evaluate an integrated package in the 26 multiple-barrier counties** (state offices with a university evaluation partner), comparing outcomes before scaling. Examples: Claiborne Parish, LA (47% connected, $32k income); Clarke County, AL (71% connected, $48k income); Winston County, MS (70% connected, $46k income).
4. **Aim construction money where access is linked to low adoption, and pair it with affordability.** The model links low adoption mainly to access in only 10 priority counties, and partly in 242; target locations without 100/20 service and attach affordable plans. Examples of the first group: Colorado County, TX (78% connected, $63k income); Nottoway County, VA (71% connected, $62k income); Rio Grande County, CO (78% connected, $58k income).
5. **Reach households in large cities through income-based eligibility**, not a county list (77.9% of unconnected households live in metro counties; Los Angeles County alone has about 329,000).
6. **Start with the 255 robust counties, watch the 99 near misses, publish deciles of the composite index rather than exact ranks, and re-run the analysis when new ACS and BDC releases arrive.**

What the data cannot say: how much any program would raise adoption (no program data), which neighborhoods inside a county need help most (tract-level availability was not built), or what broadband costs in each county (one national benchmark price).

## 8. Limitations and what they imply

**Data.**
- **Adoption outcome is ACS, not Form 477.** The course guideline prefers Form 477 adoption. ACS B28002 gives a continuous household rate for every county and is the primary outcome; it is self-reported and counts cellular-only plans. Form 477 offers two county measures: tier codes (range codes 0-5) and residential connection counts. The counts are published in thousands, withheld for 80 counties, exceed the number of households in 473 counties, and are dominated by rounding in 1,506 of the 3,064 counties with counts. That is why the tier code, not connections ÷ households, is the main Form 477 check, with the connections rate as a second check. *Implication:* conclusions about the relative role of infrastructure depend on this choice (Section 5.6): both Form 477 outcomes move infrastructure up the feature ranking.
- **RUCC instead of RUCA.** The outline names RUCA, which is a tract-level code; the county equivalent, RUCC 2023, was used. *Implication:* "suburban" cannot be separated from "urban"; urban-rural results are metro versus non-metro (adjacent, remote).
- **Tract-level SVI, FCC availability and Ookla speeds were not built in this project**; only the ACS demographic features and adoption were rebuilt for tracts. *Implication:* H6, RQ2.5, RQ3.5 and RQ6.4 are answered only in part, and RQ4.4 and RQ5.4 (priority tracts) are not answered.
- **Microsoft usage is an October 2020 snapshot**, 22 counties have no value and 7 counties report exactly 1.0. *Implication:* usage-based results (H2, the usage-above-availability flag) mix two dates; Microsoft is used only as a robustness check.
- **`speed_ratio` uses a fixed 100 Mbps benchmark.** The BDC county summary files used here hold availability shares; the location-level BDC files, which carry maximum advertised speeds, were not downloaded. *Implication:* the ratio is a rescaled measured speed, not "measured over advertised"; H3 and RQ4.2 rely on a rank-based proxy.
- **`affordability_index` uses one national price**, the FCC 2022 benchmark of $75.93 a month, which is a ceiling, not an average price. *Implication:* the index ranks counties exactly like income; RQ1.4 is answered against the benchmark and the 2%-of-income yardstick, and the index is excluded from models and clustering.
- **Two gaps.** The any-type gap (`broadband_gap`) is negative in 1,380 counties, mainly because ACS adoption includes cellular-only and satellite plans that the BDC grouping excludes; the wired gap is negative in 306. *Implication:* the any-type gap measures distance from all subscriptions, not unused wired service; the wired gap is the nearly like-for-like measure (licensed fixed wireless adds 2.5 points of availability in the median county).
- **Connecticut:** 9 planning regions have no BDC availability. **Ookla:** 200 counties have fewer than 100 tests (the outline's lower cut-off of 30 tests would flag 69); tests are run by users, not sampled. **ACS:** 7 counties have high sampling error, and survey noise is half of tract-level variation. *Implication:* the priority cut-offs are soft edges; a county just outside the list is not very different from one inside.

**Design.**
- **Cross-sectional, one ACS wave:** the temporal stability check (course 5.4) was not run, although a 2013-2017 wave exists; there is no before-and-after comparison.
- **Cluster robustness below the course benchmark at k = 7:** agreement with other algorithms (ARI 0.31 and 0.38) is below 0.7, and mean consensus is 65%. *Implication:* archetype labels describe typical members and tendencies; they are not used to define any tier.
- **Weak SHAP profiles** (silhouette 0.188). *Implication:* tiers are rule-based summaries of one dominant gradient, not discovered types.
- **Refit models for SHAP and robustness** reuse settings tuned on all counties, so their R² (0.633) is slightly above the nested estimate (0.629); only the nested estimate is reported as performance.
- **Priority rule and index weights are choices:** household weighting or a two-pillar index would change the list and ranking (Sections 4, 5.5).
- **The priority classifier partly re-derives its own label** (features rebuild SVI, R² 0.85), so its AUC overstates how well it would find priority counties from independent information; logistic regression does as well.
- **Bootstrap over states, not spatial folds.** Performance and SHAP-ranking intervals resample the 51 states, DC included (cluster bootstrap) with the out-of-fold predictions held fixed. The course asks for a bootstrap over spatial folds; 5 folds are too few clusters for a stable interval. *Implication:* the intervals describe variation across states and do not include the uncertainty of refitting the model.

**Inference.**
- **Association, not causation.** Correlations, regression coefficients and SHAP values describe patterns in these data. SHAP splits a prediction among correlated features, so credit is shared (for example between income, education and their product term).
- **Ecological fallacy.** County results do not describe individual households; a well-connected county can contain poorly connected neighborhoods.
- **Spatial dependence in tests.** Group tests, logits and OLS p-values treat counties as independent although neighbors are similar, so their p-values are optimistic; effect sizes and intervals are read first, and no spatial regression model was fitted.

**Documented differences from the course documents.**

| Course document | This project | Reason |
|---|---|---|
| USDA RUCA urban-rural codes | USDA RUCC 2023 | RUCA is a tract-level code; RUCC is the county one. "Suburban" cannot be separated. |
| ACS table B18103 for disability | B18101 | B18103 is vision difficulty only. |
| Form 477 as the main adoption measure | ACS B28002 `adoption_rate`; the Form 477 tier code and the Form 477 connections rate as checks | ACS gives a continuous household rate for every county; Form 477 connection counts are rounded to thousands (rounding dominates the rate in 1,506 of 3,064 counties) and its tiers are range codes (Section 5.6). |
| `broadband_gap` = availability minus Form 477 adoption | `broadband_gap` = availability minus ACS adoption of any type; `broadband_gap_wired` = availability minus ACS wired subscriptions | Follows the adoption choice above; the any-type version is negative in 1,380 counties, the wired version in 306. |
| `affordability_index` with a state price or a documented national median | FCC 2022 reasonable-comparability benchmark, $75.93 a month (25/3 Mbps, unlimited data), plus `affordable_price_2pct` | No sourced county or state price was found; the benchmark is a sourced national ceiling, not a median, and the 2% yardstick is computed per county. |
| `digital_vulnerability_score` = SVI + `broadband_gap` (equal-weight z-scores or PCA) | Equal-weight mean of four percentile ranks: SVI, 1 − adoption, 1 − 100/20 availability, reversed Ookla speed | Covers both the supply and the use side of connectivity and is robust to skew; the guide's version ranks counties almost independently of it (Spearman 0.040; with the wired gap 0.214; Section 4). |
| Ookla low-sample cut: under 30 tests (outline) or under 100 (guide) | Under 100 | The guide's value; 200 counties flagged, 69 under 30. |
| `speed_ratio` = Ookla speed / FCC advertised speed | Ookla download / 100 Mbps | The BDC county summary files hold shares of locations, not advertised speeds; the location files were not downloaded. |
| `fiber_available` (yes/no) | `fcc_fiber_share` (share of locations with fiber) | Almost every county has some fiber, so a yes/no flag barely varies. |
| `GEOID`, `high_moe` | `fips`, `acs_high_moe` | Naming only; defined in the data dictionary. |
| `digital_vulnerability_score` and `priority_intervention` as derived variables of the final dataset | In `processed_data/analysis/county_scores.parquet` | Built in step 11 from model outputs; documented in the data dictionary. |

## 9. Reproducibility

- **Run the analysis from a fresh clone:** `python scripts/run_analysis.py --skip-data --in-place` rebuilds the county map file (step 04b, from the public TIGER county zip and the tracked final dataset) and runs steps 06a to 12 in order with the project's `.venv`. With the raw data in place, `python scripts/run_analysis.py --in-place` runs steps 03a to 12 after the cleaning notebooks (02a first, then 02b, then the rest). `--list` shows the order. Each notebook also runs on its own (Restart Kernel, Run All).
- **Settings:** `config/analysis.yaml` (seed 467, targets, priority rule, feature lists, never-used leakage columns, preprocessing steps, CV design and the hyperparameter search space that step 08 reads).
- **Packages:** pinned in `requirements.txt` (Python 3.13); `requirements-lock.txt` holds the full environment.
- **Logs:** `outputs/run_log.jsonl` (one line per notebook run, with CV scores and output folders) and `outputs/run_analysis_log.jsonl` (one line per pipeline step); decisions in `documentation/processing_log.md`; variables, including the cluster and county-score tables and the composite index weights, in `documentation/data_dictionary.md`.
- **Raw data** are never modified; SHA-256 checksums are in `raw_data/download_manifest.csv`. FCC files had to be downloaded through a browser.
- **This report:** generated by `scripts/12_report/12_report_figures.ipynb` from `scripts/12_report/technical_report_template.md`; numbers in `outputs/12_report/key_numbers.json`.

## Appendix A. Course deliverables (guideline 6.3) and where they are

| Deliverable | File |
|---|---|
| Descriptive profile and missingness report (HTML) | `outputs/06_eda/descriptive_profile.html`, `outputs/quality_report.html` |
| LISA cluster maps (PNG) | `outputs/06_eda/lisa_map_*.png`, `lisa_adoption_svi_map.png`; Figure 5 |
| Cluster profile table and stability diagnostics (CSV + Markdown) | `outputs/07_clusters/cluster_profiles.csv`, `cluster_profiles.md`, `stability_diagnostics.csv` |
| Model performance table, spatial CV + state-held-out (CSV) | `outputs/08_models/model_performance.csv`, `model_performance_ci.csv` |
| Global SHAP summary plot and feature-group importance | `outputs/09_explain/shap_beeswarm_adoption_rate.png`, `shap_group_importance_adoption_rate.png` and `.csv`; Figure 6 |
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

| Figure | File | Shows |
|---|---|---|
| 1 | `fig01_adoption_map.png` | adoption by county |
| 2 | `fig02_dvs_decile_map.png` | composite index deciles |
| 3 | `fig03_wired_gap_map.png` | wired availability minus wired subscriptions |
| 4 | `fig04_urban_rural_gap.png` | metro minus non-metro gaps with 95% CIs |
| 5 | `fig05_lisa_adoption_map.png` | LISA clusters of adoption |
| 6 | `fig06_shap_importance.png` | SHAP importance and feature families |
| 7 | `fig07_model_performance.png` | R² and AUC by validation protocol |
| 8 | `fig08_topk_capture.png` | top-k capture curve |
| 9 | `fig09_cross_source.png` | agreement between broadband measures, by county group |
| 10 | `fig10_cluster_map.png` | K-means archetypes |
| 11 | `fig11_cluster_profiles.png` | archetype profiles |
| 12 | `fig12_priority_tier_map.png` | priority tiers (model-based) |
| 13 | `fig13_h4_concentration.png` | concentration of unconnected households (H4) |
| 14 | `fig14_sensitivity.png` | sensitivity summary |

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
