# Data dictionary: county digital divide dataset

Generated 2026-12-03 by `scripts/05_qa/05b_data_dictionary.ipynb`. Covers `county_digital_divide.parquet` (3,144 counties, 76 columns) and the 6 columns that `analysis_base.parquet` adds. **Computed by the notebook:** type, range, missing count and rate. **Written by hand in the notebook:** definition, source, units, limitations, and the source dates below.

## Sources and dates

Three different dates are kept apart on purpose. The **observation period** is what the data describe. The **release date** is when the publisher released it. The **download date** is when this project fetched it and says nothing about how current the data are. A release date marked `not recorded` was not saved at download time and is not guessed.

| Key | Dataset | Observation period | Release date | Download date |
|---|---|---|---|---|
| tiger | US Census Bureau TIGER/Line county boundaries | 2022 vintage (matches the ACS and SVI 2022 geography) | not recorded | 2026-11-21 |
| rucc | USDA ERS Rural-Urban Continuum Codes | 2023 codes (2020 Census and ACS 2016-2020, per the download manifest) | not recorded | 2026-11-21 |
| svi | CDC/ATSDR Social Vulnerability Index, US national ranking | SVI 2022, built on ACS 2018-2022 | not recorded | 2026-11-21 |
| acs | US Census Bureau American Community Survey 5-year estimates (9 tables, via the Census API) | 5-year period 2018-2022 | not recorded | 2026-11-21 |
| f477 | FCC Form 477 county data (tiers and connections) | Dec 2022 (selected; the files hold 2009-2025 for connections, 2014-2025 for tiers) | not recorded | 2026-11-21 |
| bdc | FCC Broadband Data Collection (BDC): fixed broadband summary and provider summary by geography | as of 2022-12-31 | file revision 2025-05-02 (from the file name D22_02may2025); first publication date not recorded | 2026-11-21 |
| ms | Microsoft Airband: US broadband usage percentages (county) | October 2020 | not recorded (the README says the county data were first released in April 2020) | 2026-11-21 |
| ookla | Ookla Speedtest open data, fixed broadband tiles | 2022 Q4 (Oct-Dec 2022) | not recorded | 2026-11-21 |
| derived | Computed in this project (Step 4, merge) | inherits the dates of the sources it combines (see each variable) | not applicable | not applicable (computed) |
| analysis | Computed in this project (analysis base table, Phase 0) | inherits the dates of the sources it combines (see each variable) | not applicable | not applicable (computed) |

## Variables

### Base map and keys (TIGER/Line 2022)

Source: US Census Bureau TIGER/Line county boundaries. Observation period: 2022 vintage (matches the ACS and SVI 2022 geography).

| Variable | Definition | As of | Original → transformed unit | Type; range | Missing (count, %) | Known limitations |
|---|---|---|---|---|---|---|
| `fips` | 5-character county FIPS code: 2-digit state + 3-digit county. The key of every table. | 2022 vintage (matches the ACS and SVI 2022 geography) | text (GEOID) → text, 5 characters, leading zeros kept | str; 3144 distinct | 0 | Connecticut uses the 9 planning regions of the 2022 vintage (09110-09190); sources on the old 8 counties (BDC, Microsoft) cannot be matched there. |
| `state_fips` | 2-digit state FIPS code (STATEFP). | 2022 vintage (matches the ACS and SVI 2022 geography) | text → text, 2 characters | str; 51 distinct | 0 | None known. |
| `county_name` | County name without its type, e.g. Cuyahoga (NAME). | 2022 vintage (matches the ACS and SVI 2022 geography) | text → text | str; 1838 distinct | 0 | Names repeat across states: join on fips, never on a name. |
| `county_name_full` | County name with its legal type, e.g. Cuyahoga County or Capitol Planning Region (NAMELSAD). | 2022 vintage (matches the ACS and SVI 2022 geography) | text → text | str; 1882 distinct | 0 | For labels only; join on fips. |
| `land_km2` | Land area of the county (ALAND). | 2022 vintage (matches the ACS and SVI 2022 geography) | square metres → square kilometres (divided by 1,000,000) | float64; 5.30026 to 377,039 | 0 | Land only. Use it for density: 81 counties have more water than land. |
| `water_km2` | Water area of the county (AWATER). | 2022 vintage (matches the ACS and SVI 2022 geography) | square metres → square kilometres (divided by 1,000,000) | float64; 0 to 25,989.7 | 0 | Large for Great Lakes and coastal counties (Cuyahoga: 2,042 km2 of water against 1,184 km2 of land). |
| `lat` | Latitude of the Census internal point (INTPTLAT). | 2022 vintage (matches the ACS and SVI 2022 geography) | text, signed degrees → decimal degrees, NAD83 (EPSG:4269) | float64; 19.5978 to 69.4493 | 0 | An internal point, not a centroid: it is always inside the county. |
| `lon` | Longitude of the Census internal point (INTPTLON). | 2022 vintage (matches the ACS and SVI 2022 geography) | text, signed degrees → decimal degrees, NAD83 (EPSG:4269) | float64; -164.189 to 179.621 | 0 | Aleutians West AK crosses the 180 degree line, so its internal-point longitude is positive (179.6), the only positive value: distance or clustering on raw longitude needs care. |

### Rurality (USDA RUCC 2023)

Source: USDA ERS Rural-Urban Continuum Codes. Observation period: 2023 codes (2020 Census and ACS 2016-2020, per the download manifest).

| Variable | Definition | As of | Original → transformed unit | Type; range | Missing (count, %) | Known limitations |
|---|---|---|---|---|---|---|
| `rucc_code` | USDA Rural-Urban Continuum Code: 1-3 metro (by size), 4-9 nonmetro (by urban population and adjacency to a metro area). | 2023 codes (2020 Census and ACS 2016-2020, per the download manifest) | code 1-9 (text in the raw long file) → int64 code 1-9 | int64; 1 to 9 | 0 | County level. The outline names RUCA, which is tract level and was not used. |
| `rucc_pop_2020` | Population in the 2020 Census as listed by USDA (Population_2020). | 2023 codes (2020 Census and ACS 2016-2020, per the download manifest) | persons → persons (int64) | int64; 64 to 10,014,009 | 0 | A 2020 Census count, not the ACS 2018-2022 estimate in acs_pop. |
| `rucc_description` | USDA's text description of the code (Description). | 2023 codes (2020 Census and ACS 2016-2020, per the download manifest) | text → text | str; 9 distinct | 0 | Long text: group on rucc_code or rucc_class. |
| `rucc_class` | Project grouping of rucc_code: metro (1-3), nonmetro_adjacent (4, 6, 8), nonmetro_remote (5, 7, 9). | 2023 codes (2020 Census and ACS 2016-2020, per the download manifest) | derived from the code → text, 3 categories | str; 3 distinct | 0 | A project choice using only distinctions USDA defines; 'suburban' is not a USDA category. |
| `rucc_metro` | True when rucc_code is 3 or lower (a metro county). | 2023 codes (2020 Census and ACS 2016-2020, per the download manifest) | derived from the code → True/False | bool; True in 1,186 | 0 | Carries the same information as rucc_class == metro. |

### Social vulnerability (CDC/ATSDR SVI 2022)

Source: CDC/ATSDR Social Vulnerability Index, US national ranking. Observation period: SVI 2022, built on ACS 2018-2022.

| Variable | Definition | As of | Original → transformed unit | Type; range | Missing (count, %) | Known limitations |
|---|---|---|---|---|---|---|
| `svi_overall` | Overall SVI percentile rank (RPL_THEMES) among all US counties: 0.90 means more vulnerable than 90% of counties. | SVI 2022, built on ACS 2018-2022 | percentile rank 0-1 → same, 0-1 (not rescaled) | float64; 0 to 1 | 0 | A rank, not a level. Ranks depend on that year's ACS sample, so SVI years must not be mixed (locked to 2022). |
| `svi_socioeconomic` | SVI theme 1 percentile rank: socioeconomic status (RPL_THEME1). | SVI 2022, built on ACS 2018-2022 | percentile rank 0-1 → same, 0-1 | float64; 0 to 1 | 0 | Same limits as svi_overall. |
| `svi_household` | SVI theme 2 percentile rank: household characteristics (RPL_THEME2). | SVI 2022, built on ACS 2018-2022 | percentile rank 0-1 → same, 0-1 | float64; 0 to 1 | 0 | Same limits as svi_overall. |
| `svi_minority` | SVI theme 3 percentile rank: racial and ethnic minority status (RPL_THEME3). | SVI 2022, built on ACS 2018-2022 | percentile rank 0-1 → same, 0-1 | float64; 0 to 1 | 0 | Same limits as svi_overall. |
| `svi_housing_transport` | SVI theme 4 percentile rank: housing type and transportation (RPL_THEME4). | SVI 2022, built on ACS 2018-2022 | percentile rank 0-1 → same, 0-1 | float64; 0 to 1 | 0 | Same limits as svi_overall. |
| `svi_pct_no_internet` | Percent of households with no internet subscription (EP_NOINT = ACS B28002 lines 12 + 13, divided by line 1). | SVI 2022, built on ACS 2018-2022 | percent 0-100 → same, percent 0-100 (not rescaled) | float64; 0 to 64 | 0 | An SVI adjunct variable, not part of the ranking. Built from the same ACS data as the acs_* columns, so it is not independent of them. It includes households with access but no subscription, so it differs from acs_no_internet_rate (line 13 only). |
| `svi_complete` | True when all five SVI percentile ranks have a value. | SVI 2022, built on ACS 2018-2022 | derived → True/False | bool; True in 3,144 | 0 | True for every county in this dataset. |

### Demographics and subscription (ACS 2018-2022)

Source: US Census Bureau American Community Survey 5-year estimates (9 tables, via the Census API). Observation period: 5-year period 2018-2022.

| Variable | Definition | As of | Original → transformed unit | Type; range | Missing (count, %) | Known limitations |
|---|---|---|---|---|---|---|
| `acs_pop` | Total population (B01003_001E). | 5-year period 2018-2022 | persons → persons (int64) | int64; 50 to 9,936,690 | 0 | A 5-year survey estimate controlled to Census population estimates; not the 2020 Census count. |
| `acs_households` | Total households = occupied housing units (B28002_001E). | 5-year period 2018-2022 | households → households (int64) | int64; 32 to 3,363,093 | 0 | A survey estimate with a margin of error. The denominator of every household share. |
| `acs_median_income` | Median household income in the past 12 months (B19013_001E). | 5-year period 2018-2022 | dollars, 2022 inflation-adjusted → same, dollars | float64; 17,900 to 170,463 | 1 (0.03%) | No estimate for Loving County TX (96 residents). A median cannot be summed across counties. Margin of error in acs_median_income_moe. |
| `acs_broadband_rate` | Share of households with a broadband subscription of any type (B28002_004E / B28002_001E). The adoption measure. | 5-year period 2018-2022 | households (count) → share 0-1 | float64; 0.359694 to 1 | 0 | 'Broadband of any type' includes cellular-only plans. Self-reported. Margin of error in acs_broadband_rate_moe. |
| `acs_wired_rate` | Share of households with broadband such as cable, fiber optic or DSL (B28002_007E / B28002_001E). | 5-year period 2018-2022 | households (count) → share 0-1 | float64; 0 to 0.921603 | 0 | Sensitivity version of the adoption measure. |
| `acs_cellular_only_rate` | Share of households with a cellular data plan and no other subscription (B28002_006E / B28002_001E). | 5-year period 2018-2022 | households (count) → share 0-1 | float64; 0 to 0.609442 | 0 | These households also count in acs_broadband_rate (Kusilvak AK: broadband 0.765, wired 0.123, cellular-only 0.609). |
| `acs_no_internet_rate` | Share of households with no internet access (B28002_013E / B28002_001E). | 5-year period 2018-2022 | households (count) → share 0-1 | float64; 0 to 0.563776 | 0 | Excludes households with access but no subscription (line 12), which SVI's svi_pct_no_internet includes. |
| `acs_no_computer_rate` | Share of households with no computer (B28001_011E / B28001_001E). | 5-year period 2018-2022 | households (count) → share 0-1 | float64; 0 to 0.447368 | 0 | Self-reported device ownership. |
| `acs_bachelors_plus` | Share of people 25 and over with a bachelor's, master's, professional or doctorate degree (B15003_022E to 025E / B15003_001E). | 5-year period 2018-2022 | persons (count) → share 0-1 | float64; 0 to 0.788715 | 0 | Universe is people 25 and over. |
| `acs_disability_rate` | Share of the civilian noninstitutionalized population with a disability (the 12 'With a disability' lines of B18101 / B18101_001E). | 5-year period 2018-2022 | persons (count) → share 0-1 | float64; 0.0447316 to 0.411684 | 0 | Universe excludes people in institutions. |
| `acs_age65_plus` | Share of the population aged 65 or over (B01001 lines 020-025 and 044-049 / B01001_001E). | 5-year period 2018-2022 | persons (count) → share 0-1 | float64; 0.02893 to 0.579108 | 0 | None known. |
| `acs_renter_rate` | Share of occupied housing units that are renter occupied (B25003_003E / B25003_001E). | 5-year period 2018-2022 | housing units (count) → share 0-1 | float64; 0.0301418 to 1 | 0 | None known. |
| `acs_white_nh` | Share of the population that is White alone, not Hispanic or Latino (B03002_003E / B03002_001E). | 5-year period 2018-2022 | persons (count) → share 0-1 | float64; 0.0172414 to 1 | 0 | Self-reported race and ethnicity categories. |
| `acs_black_nh` | Share of the population that is Black or African American alone, not Hispanic or Latino (B03002_004E / B03002_001E). | 5-year period 2018-2022 | persons (count) → share 0-1 | float64; 0 to 0.857032 | 0 | Self-reported race and ethnicity categories. |
| `acs_hispanic` | Share of the population that is Hispanic or Latino of any race (B03002_012E / B03002_001E). | 5-year period 2018-2022 | persons (count) → share 0-1 | float64; 0 to 0.965517 | 0 | Self-reported race and ethnicity categories. |
| `acs_median_income_moe` | Margin of error of the median income at the 90% level (B19013_001M). | 5-year period 2018-2022 | dollars → same, dollars | float64; 439 to 32,052 | 1 (0.03%) | Empty for Loving County TX. |
| `acs_median_income_cv` | Coefficient of variation of median income: (MOE / 1.645) / estimate. | 5-year period 2018-2022 | derived → ratio (0 = no sampling error) | float64; 0.00319945 to 0.453658 | 1 (0.03%) | Empty for Loving County TX. Above 0.30 means the estimate is unreliable. |
| `acs_broadband_rate_moe` | Margin of error of acs_broadband_rate at the 90% level, by the Census proportion formula. | 5-year period 2018-2022 | derived → share points, 0-1 | float64; 0 to 0.412196 | 0 | In 11 counties the formula's square-root term would be negative; there the ratio version of the formula is used (Census ACS handbook). |
| `acs_broadband_rate_cv` | Coefficient of variation of acs_broadband_rate: (MOE / 1.645) / estimate. | 5-year period 2018-2022 | derived → ratio (0 = no sampling error) | float64; 0 to 0.476093 | 0 | Above 0.30 means the estimate is unreliable. |
| `acs_high_moe` | True when the CV of the broadband rate or of median income is above 0.30, or when median income is empty (the course's high_moe flag). | 5-year period 2018-2022 | derived → True/False | bool; True in 7 | 0 | A flag only: such counties are not dropped and not imputed. All are small, remote counties (see the quality report). |

### Provider-reported subscription (FCC Form 477, Dec 2022)

Source: FCC Form 477 county data (tiers and connections). Observation period: Dec 2022 (selected; the files hold 2009-2025 for connections, 2014-2025 for tiers).

| Variable | Definition | As of | Original → transformed unit | Type; range | Missing (count, %) | Known limitations |
|---|---|---|---|---|---|---|
| `f477_housing_units` | Housing units the FCC used as the denominator for Form 477 tiers (Housing_Units). | Dec 2022 (selected; the files hold 2009-2025 for connections, 2014-2025 for tiers) | housing units → housing units (int64) | int64; 34 to 3,646,897 | 0 | A Census estimate chosen by the FCC, not an ACS figure from this project. |
| `f477_tier1_code` | Residential fixed connections of at least 200 kbps per 1,000 housing units, as a range code: 0 = none, 1 = 0-200, 2 = 200-400, 3 = 400-600, 4 = 600-800, 5 = over 800. | Dec 2022 (selected; the files hold 2009-2025 for connections, 2014-2025 for tiers) | range code 0-5 → int64 code 0-5, kept ordinal | int64; 1 to 5 | 0 | A range code, not a rate (each code spans 200 connections per 1,000). Counties bunch in the top codes, so it separates counties poorly. |
| `f477_tier2_code` | Same range code for connections of at least 10 Mbps. | Dec 2022 (selected; the files hold 2009-2025 for connections, 2014-2025 for tiers) | range code 0-5 → int64 code 0-5, kept ordinal | int64; 1 to 5 | 0 | A range code, not a rate. |
| `f477_tier3_code` | Same range code for connections of at least 25 Mbps (the same speed line as BDC speed_25_3 and the Microsoft usage figure). | Dec 2022 (selected; the files hold 2009-2025 for connections, 2014-2025 for tiers) | range code 0-5 → int64 code 0-5, kept ordinal | int64; 1 to 5 | 0 | A range code, not a rate. The most useful tier as an ordinal cross-check of ACS adoption. |
| `f477_tier4_code` | Same range code for connections of at least 100 Mbps. | Dec 2022 (selected; the files hold 2009-2025 for connections, 2014-2025 for tiers) | range code 0-5 → int64 code 0-5, kept ordinal | int64; 1 to 5 | 0 | A range code, not a rate. |
| `f477_res_conn_k` | Residential fixed connections over 200 kbps, in thousands (consumer). | Dec 2022 (selected; the files hold 2009-2025 for connections, 2014-2025 for tiers) | thousands, rounded → thousands (float); empty when withheld | float64; 0 to 3,148 | 80 (2.54%) | Rounded to the nearest thousand, so unusable for small counties. The FCC withheld 80 counties for confidentiality (-9999 in the raw file); 50 counties report 0. |
| `f477_conn_withheld` | True when the FCC withheld the connection count. | Dec 2022 (selected; the files hold 2009-2025 for connections, 2014-2025 for tiers) | derived → True/False | bool; True in 80 | 0 | Withheld counties are mostly small, rural counties. |

### Availability (FCC BDC, 2022-12-31)

Source: FCC Broadband Data Collection (BDC): fixed broadband summary and provider summary by geography. Observation period: as of 2022-12-31.

| Variable | Definition | As of | Original → transformed unit | Type; range | Missing (count, %) | Known limitations |
|---|---|---|---|---|---|---|
| `fcc_avail_25_3` | Share of units (housing and business locations) in the county where a provider reports fixed service of at least 25 Mbps down / 3 Mbps up, for All Wired and Licensed Fixed Wireless. | as of 2022-12-31 | share of units 0-1 → same, 0-1 | float64; 0 to 1 | 9 (0.29%) | Provider-reported orderable service, not subscription or measured speed. Excludes satellite and unlicensed fixed wireless (Lander NV: 0.000 here, 0.908 with Any Terrestrial). Empty for Connecticut (BDC uses the old counties). |
| `fcc_avail_100_20` | Same, at 100 Mbps down / 20 Mbps up. | as of 2022-12-31 | share of units 0-1 → same, 0-1 | float64; 0 to 1 | 9 (0.29%) | Same limits as fcc_avail_25_3. |
| `fcc_avail_250_25` | Same, at 250 Mbps down / 25 Mbps up. | as of 2022-12-31 | share of units 0-1 → same, 0-1 | float64; 0 to 1 | 9 (0.29%) | Same limits as fcc_avail_25_3. |
| `fcc_avail_1000_100` | Same, at 1,000 Mbps down / 100 Mbps up. | as of 2022-12-31 | share of units 0-1 → same, 0-1 | float64; 0 to 1 | 9 (0.29%) | Same limits as fcc_avail_25_3. |
| `fcc_avail_terr_25_3` | Share of units with service of at least 25/3 Mbps for Any Terrestrial (adds unlicensed fixed wireless). Sensitivity version. | as of 2022-12-31 | share of units 0-1 → same, 0-1 | float64; 0 to 1 | 9 (0.29%) | Same limits as fcc_avail_25_3, with the wider technology grouping. |
| `fcc_avail_terr_100_20` | Same, at 100/20 Mbps. | as of 2022-12-31 | share of units 0-1 → same, 0-1 | float64; 0 to 1 | 9 (0.29%) | Same limits as fcc_avail_terr_25_3. |
| `fcc_fiber_share` | Share of units with fiber service at the lowest speed tier (speed_02_02, technology Fiber). | as of 2022-12-31 | share of units 0-1 → same, 0-1 | float64; 0 to 1 | 9 (0.29%) | Availability, not subscription. Kept as a share because almost every county has some fiber. |
| `fcc_units` | Number of housing and business units in the county (total_units, from the FCC location Fabric). | as of 2022-12-31 | units (count) → units (nullable Int64) | Int64; 221 to 3,868,643 | 9 (0.29%) | The residential and business rows hold identical counts, so it does not separate homes from businesses. |
| `fcc_tech_mix` | Count (0-5) of the five individual terrestrial technologies (copper, cable, fiber, licensed fixed wireless, unlicensed fixed wireless) that reach at least 5% of units. | as of 2022-12-31 | shares of units → count 0-5 (nullable Int64) | Int64; 0 to 5 | 9 (0.29%) | The 5% threshold is a project choice (1% and 10% were not tested). Satellite is left out: it reaches almost every unit everywhere. |
| `fcc_provider_count` | Number of distinct providers with Fixed Broadband service to more than 0% of residential units in the county (provider summary file). | as of 2022-12-31 | rows per county and provider → count (nullable Int64) | Int64; 2 to 30 | 9 (0.29%) | Includes 4 near-national providers (likely satellite) counted everywhere; the rank correlation is 0.999 with and without them. Business-only providers are not counted. |
| `fcc_missing_reason` | Why a BDC value is empty: old_geography for the 9 Connecticut planning regions; empty otherwise. | as of 2022-12-31 | derived → text | str; 1 distinct | 3,135 (99.71%) | Empty for most counties by design (empty means no gap). |

### Usage (Microsoft, Oct 2020)

Source: Microsoft Airband: US broadband usage percentages (county). Observation period: October 2020.

| Variable | Definition | As of | Original → transformed unit | Type; range | Missing (count, %) | Known limitations |
|---|---|---|---|---|---|---|
| `ms_usage_2020` | Estimated share of people in the county whose devices download at 25 Mbps or more (broadband usage), from Microsoft device data. | October 2020 | share 0-1 → same, 0-1 | float64; 0.001 to 1 | 22 (0.70%) | An October 2020 snapshot, 26 months before the BDC date: a historical reference and robustness check only. 22 counties are empty (11 suppressed under 20 devices, 11 on old geography). 7 counties are exactly 1.0 (kept). Can exceed FCC availability (see usage_gt_avail in the quality report). |
| `ms_missing_reason` | Why a Microsoft value is empty: suppressed (under 20 devices) or old_geography (Connecticut and two Alaska areas); empty otherwise. | October 2020 | derived → text | str; 2 distinct | 3,122 (99.30%) | Empty for most counties by design (empty means no gap). |

### Measured performance (Ookla, 2022 Q4)

Source: Ookla Speedtest open data, fixed broadband tiles. Observation period: 2022 Q4 (Oct-Dec 2022).

| Variable | Definition | As of | Original → transformed unit | Type; range | Missing (count, %) | Known limitations |
|---|---|---|---|---|---|---|
| `ookla_dl_mbps` | Tests-weighted mean download speed over the tiles whose center lies in the county: sum of (avg_d_kbps x tests) / sum of tests / 1,000. | 2022 Q4 (Oct-Dec 2022) | kilobits per second, per tile → Mbps, per county | float64; 9.107 to 480.987 | 4 (0.13%) | Weighted by tests, not a simple mean. Users choose to run a test, so it is not a random sample of households. Tiles under 1 or over 2,000 Mbps were removed. 4 counties have no tiles (empty). Low-sample counties are flagged (ookla_low_sample). |
| `ookla_ul_mbps` | Tests-weighted mean upload speed (same method as ookla_dl_mbps). | 2022 Q4 (Oct-Dec 2022) | kilobits per second, per tile → Mbps, per county | float64; 1.4904 to 435.293 | 4 (0.13%) | Same limits as ookla_dl_mbps. |
| `ookla_lat_ms` | Tests-weighted mean latency (same method as ookla_dl_mbps). | 2022 Q4 (Oct-Dec 2022) | milliseconds, per tile → milliseconds, per county | float64; 3.97191 to 436.058 | 4 (0.13%) | Same limits as ookla_dl_mbps. |
| `ookla_tests_sum` | Total number of speed tests in the tiles assigned to the county. | 2022 Q4 (Oct-Dec 2022) | tests per tile → tests per county (int64) | int64; 0 to 863,958 | 0 | 0 when the county has no tile (a fact, not a gap). Kept so low-sample counties can be flagged. |
| `ookla_devices_sum` | Sum of the device counts of the county's tiles. | 2022 Q4 (Oct-Dec 2022) | devices per tile → device-tile pairs per county (int64) | int64; 0 to 191,808 | 0 | A device that tested in two tiles counts twice: an activity measure, not unique devices. |
| `ookla_tile_count` | Number of Ookla tiles (squares about 600 m across) whose center lies in the county. | 2022 Q4 (Oct-Dec 2022) | tiles → tiles per county (int64) | int64; 0 to 13,787 | 0 | A rough measure of how much of the county has any test coverage; 0 for 4 counties. |
| `ookla_low_sample` | True when ookla_tests_sum is below 100 (counties with no tests count as low sample). | 2022 Q4 (Oct-Dec 2022) | derived → True/False | bool; True in 200 | 0 | The cut of 100 is from the course guide; the Project Outline names 30. The flag removes nothing; sensitivity runs decide. |

### Derived variables (Step 4)

Source: Computed in this project (Step 4, merge). Observation period: inherits the dates of the sources it combines (see each variable).

| Variable | Definition | As of | Original → transformed unit | Type; range | Missing (count, %) | Known limitations |
|---|---|---|---|---|---|---|
| `adoption_rate` | Share of households with a broadband subscription: a copy of acs_broadband_rate under the name the analysis uses. | ACS 2018-2022 | share 0-1 → share 0-1 | float64; 0.359694 to 1 | 0 | Same limits as acs_broadband_rate. |
| `broadband_gap` | fcc_avail_25_3 minus adoption_rate: the share of homes that could order 25/3 service (wired + licensed fixed wireless) minus the share of households with a broadband subscription of any type. | BDC 2022-12-31 and ACS 2018-2022 | two shares → share points, -1 to 1 (0.13 = 13 points) | float64; -0.95523 to 0.467826 | 9 (0.29%) | Mixes two sources, two dates and two definitions. Adoption of any type counts cellular-only and satellite households that the availability grouping leaves out, so the gap is negative in 1,380 counties (kept, not clipped); broadband_gap_wired is the like-for-like version. Empty for Connecticut. |
| `speed_ratio` | ookla_dl_mbps divided by a fixed benchmark of 100 Mbps. | Ookla 2022 Q4 | Mbps → ratio (1.0 = the benchmark) | float64; 0.09107 to 4.80987 | 4 (0.13%) | The benchmark is a project choice. Not 'delivered against advertised': no advertised-speed column exists. It ranks counties exactly like ookla_dl_mbps. |
| `affordability_index` | acs_median_income divided by a year of broadband bills (monthly price x 12), with a national monthly price of 75.93 dollars: the FCC's 2022 reasonable comparability benchmark for fixed broadband at 25/3 Mbps with unlimited usage (FCC Public Notice DA 21-1588, 2021-12-16, built from the FCC Urban Rate Survey). | ACS 2018-2022; FCC 2022 benchmark | dollars → ratio (years of bills one year of median income pays for) | float64; 19.6453 to 187.083 | 1 (0.03%) | The price is a ceiling for supported carriers, not the average price households pay. With one price for every county the index ranks counties exactly like income, so it adds no information beyond income and is kept out of the models. |
| `technology_mix` | A copy of fcc_tech_mix under the name the analysis uses. | BDC 2022-12-31 | count 0-5 → count 0-5 (nullable Int64) | Int64; 0 to 5 | 9 (0.29%) | Same limits as fcc_tech_mix. |
| `broadband_gap_wired` | fcc_avail_25_3 minus acs_wired_rate: wired availability against wired (cable, fiber, DSL) subscriptions, nearly like-for-like: availability also counts licensed fixed wireless (a median of 2.5 points of availability). | BDC 2022-12-31 and ACS 2018-2022 | two shares → share points, -1 to 1 | float64; -0.700704 to 0.697463 | 9 (0.29%) | Still two sources and two dates. ACS wired subscriptions exclude fixed wireless, which the availability grouping includes, so a small mismatch remains; negative in 306 counties. Empty for Connecticut. |
| `affordable_price_2pct` | 0.02 x acs_median_income / 12: the monthly price that equals 2% of the county's median household income, the FCC's affordability yardstick (FCC 16-38, 2016, paragraph 408). | ACS 2018-2022 | dollars a year → dollars a month | float64; 29.8333 to 284.105 | 1 (0.03%) | The FCC states the 2% level for low-income households' disposable income and calls it a yardstick, not a meaningful threshold; here it is applied to median gross income, so it describes a typical household, not a poor one. Empty for Loving County TX. |
| `ms_missing` | True when ms_usage_2020 is empty (suppressed or old geography). | Microsoft Oct 2020 | derived → True/False | bool; True in 22 | 0 | Marks missingness; it is information, not an error. |
| `usage_gt_avail_flag` | True when ms_usage_2020 is above fcc_avail_25_3 (usage above availability). | BDC 2022-12-31 and Microsoft Oct 2020 | derived → True/False | bool; True in 59 | 0 | A strict comparison with no tolerance. The two sources are 26 months apart and count different things, so a flag is something to investigate, not an error. |

### Analysis base additions (Phase 0)

Source: Computed in this project (analysis base table, Phase 0). Observation period: inherits the dates of the sources it combines (see each variable).

| Variable | Definition | As of | Original → transformed unit | Type; range | Missing (count, %) | Known limitations |
|---|---|---|---|---|---|---|
| `pop_density` | acs_pop divided by land_km2. | ACS 2018-2022 and TIGER 2022 | persons and km2 → persons per km2 of land | float64; 0.0142028 to 28,046.3 | 0 | Uses land area only (81 counties have more water than land). Population is the 2018-2022 estimate, area is the 2022 map. |
| `log_pop_density` | Base-10 logarithm of pop_density. | ACS 2018-2022 and TIGER 2022 | persons per km2 → log10(persons per km2) | float64; -1.84763 to 4.44788 | 0 | A log scale to reduce skew. |
| `log_median_income` | Base-10 logarithm of acs_median_income. | ACS 2018-2022 | dollars → log10(dollars) | float64; 4.25285 to 5.23163 | 1 (0.03%) | Empty for Loving County TX. |
| `fcc_missing` | True when fcc_avail_25_3 is empty (the Connecticut planning regions). | BDC 2022-12-31 | derived → True/False | bool; True in 9 | 0 | Marks missingness; it is information, not an error. |
| `usage_gap` | fcc_avail_25_3 minus ms_usage_2020. | BDC 2022-12-31 and Microsoft Oct 2020 | two shares → share points, -1 to 1 | float64; -0.7525 to 0.9847 | 22 (0.70%) | The two sources are not aligned in time or in what they count: interpret with caution. |
| `priority_intervention` | 1 when svi_overall is at or above its 75th percentile (0.7500) and adoption_rate is at or below its 25th percentile (0.7866); otherwise 0. | SVI 2022 and ACS 2018-2022 | derived → 0/1 | int64; 0 to 1 | 0 | Rule-based, no weights and no imputation. The cut points are percentiles of this dataset, so they move if the data change. Phase 5 tests other thresholds. |

## Category values

Counts are computed from the data; `(empty)` means no label.

- `rucc_class`: `metro` 1,186; `nonmetro_adjacent` 1,046; `nonmetro_remote` 912
- `fcc_missing_reason`: `(empty)` 3,135; `old_geography` 9
- `ms_missing_reason`: `(empty)` 3,122; `suppressed` 11; `old_geography` 11

## Derived variables, composites and imputation

- **Weights and standardization.** `digital_vulnerability_score` (step 11, `processed_data/analysis/county_scores.parquet`) combines four components oriented "higher = more vulnerable" (`svi_overall`; 1 − `adoption_rate`; 1 − `fcc_avail_100_20`; reversed `ookla_dl_mbps`). Normalization: percentile rank of each component across the 3,144 counties. Weights: equal (0.25 each). Aggregation: arithmetic mean over the available components, at least 3 of 4 required. No imputation: a missing component is left out of the mean. It differs from the course guide's definition (overall SVI + `broadband_gap`, equal-weight z-scores): it adds availability and speed and uses percentile ranks, because the outcomes are skewed and the divide has more than one connectivity side. Details per column in the section *County scores* below.
- **Weight checks** (`outputs/11_policy/dvs_weight_schemes.csv`), Spearman correlation of each ranking with the equal-weight ranking: two pillars (SVI 50%, connectivity 50%) 0.897; adoption double weight 0.985; PCA PC1 weights 0.977; without Ookla speed 0.945; geometric mean, equal weights 0.955; course guide: z(SVI overall) + z(broadband_gap) 0.040; course guide with the wired gap: z(SVI overall) + z(broadband_gap_wired) 0.214. The two course-guide rows are different indices, not re-weightings; 1,000 random weightings are summarized in step 11.
- **Validation** (`outputs/11_policy/dvs_validation.csv`): external, from other sources: `ms_usage_2020` -0.74, `f477_tier3_code` -0.78; convergent checks from the same ACS survey or close to an SVI theme: `acs_no_computer_rate` 0.69, `acs_cellular_only_rate` 0.48, `log_median_income` -0.71, `acs_bachelors_plus` -0.68 (Spearman with the score).
- **`priority_intervention`** is a rule, not a score: svi_overall at or above its 75th percentile (0.7500) **and** adoption_rate at or below its 25th percentile (0.7866). No weights. It marks 367 counties.
- **`broadband_gap` and `broadband_gap_wired`.** `broadband_gap` subtracts adoption of any type and is negative in 1,380 counties; `broadband_gap_wired` subtracts wired subscriptions (nearly like-for-like: availability also counts licensed fixed wireless, a median of 2.5 points) and is negative in 306. Both are unweighted differences of two shares.
- **`affordability_index`** uses one national monthly price, 75.93 dollars: the FCC's 2022 reasonable comparability benchmark for fixed broadband at 25/3 Mbps with unlimited usage (FCC Public Notice DA 21-1588, 2021-12-16, built from the FCC Urban Rate Survey). It is a ceiling, not an average price, and with one price the index ranks counties like income. **`affordable_price_2pct`** turns the FCC's 2%-of-income yardstick (FCC 16-38) into a monthly price per county; no weights, no imputation.
- **Imputation.** The dataset files are not imputed: empty values stay empty, with `fcc_missing_reason` and `ms_missing_reason` saying why, and sources are never used to fill each other (ACS does not fill Microsoft gaps: the definitions differ). One analysis step imputes, for clustering only: `scripts/07_clusters` fills the gaps of 27 counties with the median of the county's `rucc_class` (FCC BDC availability 9, Microsoft usage 22, Ookla download speed 4, median income 1; a county can miss more than one source) and z-scores every feature. Those counties carry `imputed = True` in `county_clusters.parquet`; the filled values are never written back to the dataset.
- **Flag names.** The course's `high_moe` flag is `acs_high_moe` in this dataset.

## Three temporal and definitional issues

1. **Microsoft is stale.** `ms_usage_2020` is October 2020, against the 2022 anchor. It is a historical reference and robustness check, never the same period as BDC availability.
2. **BDC and Form 477 are different things.** BDC (`fcc_avail_*`) is location-level availability that providers say a home can order. Form 477 (`f477_*`) is provider-reported subscription. They sit side by side and are not combined into one "FCC indicator".
3. **Ookla county speed is tests-weighted.** `ookla_dl_mbps` weights tiles by `ookla_tests_sum`, which is kept, and counties under 100 tests are flagged (`ookla_low_sample`).

## Analysis output tables

Tables written by the analysis notebooks, documented when they exist at the time this notebook runs. Computed fields as above; definitions hand-written.

### County archetypes (scripts/07_clusters)

`processed_data/analysis/county_clusters.parquet`: 3,144 rows × 8 columns. Source: computed in this project from analysis_base.parquet. As of: inherits the dates of SVI 2022, ACS 2018-2022, BDC 2022-12-31, Microsoft Oct 2020, Ookla 2022 Q4.

| Variable | Definition | Unit | Type; range | Missing (count, %) | Known limitations |
|---|---|---|---|---|---|
| `fips` | County key, same as the dataset. | text, 5 characters | str; 3144 distinct | 0 | None known. |
| `cluster_id` | K-means archetype (k = 7) on 18 z-scored features; ids ordered by mean svi_overall (0 = least vulnerable). | integer 0-6 | int64; 0 to 6 | 0 | Built from SVI and the broadband outcomes, so it must never be a model feature (leakage). Silhouette is low (0.16): types on a continuum. |
| `cluster_label` | Descriptive name of the cluster, derived from its measured profile. | text, 7 labels | str; 7 distinct | 0 | Descriptive, not causal. |
| `cluster_stability` | Share of 100 bootstrap resamples in which the county keeps its K-means cluster (Hungarian-matched centers). | share 0-1 | float64; 0.22 to 1 | 0 | Sensitivity to the sample only, not to the algorithm. Below 0.8 = boundary county. |
| `cluster_consensus` | Share of four cross-checks that agree with the county's K-means cluster: population-weighted K-means, full-covariance GMM, Ward, and bootstrap stability of at least 0.5. | share 0, 0.25, 0.5, 0.75 or 1 | float64; 0 to 1 | 0 | Weighted K-means is a different partition by design, so few counties reach 1.0. |
| `imputed` | True when at least one clustering feature was filled with the median of the county's rucc_class. | True/False | bool; True in 27 | 0 | Filled values look more ordinary than the county is; they exist only inside the clustering. |
| `pc1` | Score on the first principal component of the 18 z-scored features, signed to rise with svi_overall. | standard units | float64; -7.501 to 9.82779 | 0 | For plots only; 32% of the variance. |
| `pc2` | Score on the second principal component, signed to rise with log_pop_density. | standard units | float64; -5.69669 to 7.77039 | 0 | For plots only; 25% of the variance. |

### County scores and priority tiers (scripts/11_policy)

`processed_data/analysis/county_scores.parquet`: 3,144 rows × 14 columns. Source: computed in this project (steps 07-11). As of: inherits the dates of SVI 2022, ACS 2018-2022, BDC 2022-12-31, Ookla 2022 Q4.

| Variable | Definition | Unit | Type; range | Missing (count, %) | Known limitations |
|---|---|---|---|---|---|
| `fips` | County key, same as the dataset. | text, 5 characters | str; 3144 distinct | 0 | None known. |
| `digital_vulnerability_score` | Composite index: equal-weight (0.25) arithmetic mean of the percentile ranks of four components oriented higher = more vulnerable: svi_overall, 1 − adoption_rate, 1 − fcc_avail_100_20 and reversed ookla_dl_mbps. Mean over the available components; at least 3 of 4 required. No imputation. | score 0-1 (mean percentile rank) | float64; 0.0230002 to 0.986478 | 0 | Relative, not absolute: ranks move if other counties change. Counties without FCC (Connecticut) or Ookla values are scored on 3 components. Weights are a choice; step 11 tests 1,000 random weightings. |
| `dvs_rank` | Rank of digital_vulnerability_score, 1 = most vulnerable (ties share the lowest rank). | rank 1-3,144 | int64; 1 to 3,144 | 0 | Small score differences give large rank differences: prefer deciles. |
| `dvs_decile` | Decile of digital_vulnerability_score, 10 = most vulnerable (equal-count groups). | integer 1-10 | int64; 1 to 10 | 0 | None known. |
| `priority_intervention` | Copy of the rule from the analysis base (worst quartile on both SVI and adoption). | 0/1 | int64; 0 to 1 | 0 | See priority_intervention above. |
| `robust_priority` | True when the county is priority in at least 80% of the 16 rule variants tested in step 10 (priority_robustness.csv). | True/False | bool; True in 255 | 0 | Depends on the set of variants chosen in step 10. |
| `cluster_label` | Archetype label from step 07 (county_clusters.parquet). | text, 7 labels | str; 7 distinct | 0 | See cluster_label above. |
| `shap_cluster_label` | Label of the county's cluster of out-of-fold SHAP vectors for adoption (step 09): grouped by why the model predicts its adoption. | text | str; 3 distinct | 0 | SHAP values describe model associations, not causal effects. |
| `priority_tier` | Model-based intervention tier for priority and watch counties: seven tiers from the SHAP levers demand, supply and needs (a lever counts when it lowers predicted adoption by 0.005 or more); 'Not in priority or watch group' otherwise. | text, 8 values | str; 8 distinct | 0 | A tier names what the model links low adoption to, not a measured barrier. Rule thresholds are choices; SHAP describes model associations, not causes. |
| `name` | County name with state abbreviation, for labels. | text | str; 3144 distinct | 0 | Join on fips, never on a name. |
| `state` | State postal abbreviation. | text, 2 characters | str; 51 distinct | 0 | None known. |
| `dvs_n_components` | Number of score components available for the county. | integer 3-4 | int64; 3 to 4 | 0 | 3 for counties missing FCC or Ookla values. |
| `priority_group` | priority (rule), watch (not rule-priority but priority in at least 50% of the step-10 variants) or other. | text, 3 values | str; 3 distinct | 0 | Watch depends on the step-10 variants. |
| `dominant_family` | SHAP feature family with the most negative summed out-of-fold SHAP value for adoption (the largest pull down). | text | str; 8 distinct | 0 | Model association, not a cause. |
