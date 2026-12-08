# Modeling frame

Written 2026-11-29, before any model was run; later decisions are recorded in `processing_log.md`.

## 1. Purpose
Describe how the digital divide (broadband availability, adoption, performance, affordability) is distributed across U.S. counties, how it relates to social vulnerability, demographics and urban-rural context, and which counties should be prioritized for intervention (outline, overarching question; Obj2-Obj5).

## 2. Goal: explanation first, prediction second
- **Primary: explanation.** RQ3 asks which SVI themes and demographics are associated with the gap. Results are reported as associations with effect sizes and uncertainty, never as causes.
- **Secondary: ranking.** Obj5 needs a priority list, so a prediction model is built, but it is judged on counties and states it has not seen (spatial cross-validation), not on in-sample fit.

## 3. Unit
County: 3,144 counties (50 states and DC). Every county counts equally unless a result says it is weighted. Results are about counties, not people (ecological fallacy). Tract-level FCC, SVI and Ookla data were not built in this project, so RQ4.4 is not answered and the within-county questions RQ2.5, RQ3.5, RQ6.4 and H6 are partly answered in step 10 from the ACS tract estimates.

## 4. Time frame
Cross-sectional. Anchor year 2022: SVI 2022, ACS 2018-2022, FCC BDC and Form 477 December 2022, Ookla 2022 Q4, RUCC 2023. **Microsoft usage is October 2020**, so it is a robustness check only and is never modeled as a simultaneous cause of 2022 variables.

## 5. Outcomes and the documented deviation
- Primary adoption outcome: `adoption_rate` = ACS B28002 share of households with a broadband subscription (continuous).
- Alternative regression target: `broadband_gap` = `fcc_avail_25_3` minus `adoption_rate`.
- Classification target: `priority_intervention` = 1 when `svi_overall` is at or above its 75% percentile and `adoption_rate` is at or below its 25% percentile.
- **Deviation from the course guideline:** the guideline prefers FCC Form 477 adoption. Form 477 county data are tier codes 0-5 (ranges) and residential connection counts published in thousands, so ACS is the primary outcome (decision 2026-11-21, `processing_log.md`). Form 477 is tested in step 10 both ways: the tier code as an ordinal outcome, and connections per household with a flag where rounding dominates. Microsoft is a robustness check.

## 6. Spatial dependence and validation
County outcomes are spatially autocorrelated, so random cross-validation overstates performance. Default evaluation: 5 spatial blocks (k-means on county latitude and longitude), plus state-held-out folds (one fold per state); nested tuning uses 3 inner folds. Both are reported. Global Moran's I (Phase 1.2) measures the dependence.

## 7. Reproducibility
Seed 467 for every split, bootstrap and model. Settings, feature lists and the 12 leakage-guard columns live in `config/analysis.yaml`. The preprocessing steps and the LightGBM hyperparameter search space are in the same file (`preprocessing`, `search_space`). Notebooks 06a, 07, 09, 11 and 12 each append one line per run to `outputs/run_log.jsonl` (time, seed, files written; 09 adds the CV scores and the SHAP output folder).

## 8. Limitations
- Microsoft usage is two years older than the other sources; 22 counties have no Microsoft value.
- Connecticut (9 planning regions) has no FCC BDC availability because BDC uses the old counties.
- Ookla speeds rest on few tests in some rural counties (flag `ookla_low_sample`, 200 counties under 100 tests).
- Associations between counties are not causal and need not hold for individuals.
- Tract data exist for ACS only: aggregation bias (RQ6.4) is checked for the ACS features alone (step 10).

## 9. Objectives and where they are answered
| Objective | Analysis |
|---|---|
| Obj1 data infrastructure | this frame, config, run log, data dictionary |
| Obj2 measure dimensions | derived variables, descriptive profile |
| Obj3 geographic patterns | state and urban-rural summaries, Moran's I and LISA |
| Obj4 associations | Spearman screening, supervised models, SHAP |
| Obj5 priority counties | clustering, classification, top-k capture |
| Obj6 validation | missingness profile, sensitivity, cross-source checks |
