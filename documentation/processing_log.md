# Processing log

Every download, aggregation and merge decision, with timestamps and reasons.
File-level details (URL, download time, size, SHA-256) are in `raw_data/download_manifest.csv`.

Section numbers refer to the two course documents. The **course data guide** (*Guide for Data Download, Integration, and Preprocessing*, Steps 1-5) is cited as "course data guide N.N", or "course N.N" in the sections on steps 01-05. The **course modeling guideline** (*Data Analysis and Modeling Guideline*, Phases 0-6) is cited as "guideline N.N", or "course N.N" in the sections on steps 06-12 and `run_analysis.py`.

## 2026-11-20: Step 1-2 raw data download

### Time frame decision: anchor year 2022

The sources have different observation periods, so one anchor was chosen and every source aligned as close to it as the data allow.

- **SVI 2022 sets the anchor.** It is the newest SVI release (no SVI 2024 was found on the CDC/ATSDR download path; checked 2026-11-20). SVI is built on ACS 2018-2022, and SVI years must not be mixed.
- **ACS follows SVI:** ACS 5-year 2018-2022, the same release SVI uses, so SVI and ACS demographics describe the same population.
- **FCC BDC availability: as of 2022-12-31.** Dec 2022 rather than Jun 2022 because Jun 2022 was the first BDC filing and was heavily challenged; Dec 2022 is the first round after the challenge process. File revision dated 02 May 2025 (latest revision of that period).
- **FCC Form 477 adoption: Dec 2022**, the same date as BDC. The county files hold all periods; Dec 2022 is selected in cleaning.
- **Ookla: 2022 Q4 (Oct-Dec 2022)**, the quarter ending on the BDC as-of date.
- **Microsoft: October 2020.** The latest public county snapshot; it cannot be moved to 2022. Use it as a robustness check / historical adoption reference only (course data guide, "Three Temporal and Definitional Issues" #1).
- **Rurality: USDA RUCC 2023** (county level; based on the 2020 Census). The outline names RUCA, but RUCA is a tract-level code; RUCC is the county equivalent. RUCA would matter only for a tract-level analysis, which this project does not build.

| Source | Folder | Observation period | Notes |
|---|---|---|---|
| TIGER/Line counties | geographic | 2022 vintage (base map) + 2020 | 2022 matches ACS/SVI 2022 geography |
| RUCC | geographic | 2023 codes | county rurality |
| CDC/ATSDR SVI | svi | 2022 (ACS 2018-2022), US national ranking | 3,144 counties |
| ACS 5-year | acs | 2018-2022 | 3,222 county rows (includes Puerto Rico) |
| FCC BDC availability + providers | fcc | as of 2022-12-31 | county rows in the summary-by-geography files |
| FCC Form 477 tiers + connections | fcc | Dec 2022 selected (files hold 2009/2014-2025) | adoption |
| Microsoft Airband usage | microsoft | Oct 2020 | 3,142 counties |
| Ookla fixed tiles | ookla | 2022 Q4 | global tiles; spatial join to counties later |

### Download method notes

- `scripts/01_download/download_public.py`: TIGER, RUCC, SVI + documentation, Microsoft + README, Ookla.
- `scripts/01_download/download_acs_summary_file.py`: ACS from the Census table-based Summary File, which needs no API key: the same official release as the keyed API pull in `acs_api_download.ipynb` (next section), one file per table for all geographies; the two are cross-checked. Files are kept whole; county rows (`GEO_ID` starting `0500000US`) are selected in cleaning.
- **FCC files were downloaded through a browser.** fcc.gov and broadbandmap.fcc.gov block scripted requests (HTTP 403 / Akamai "Access Denied"). Form 477 came from <https://www.fcc.gov/form-477-county-data-internet-access-services>; BDC from <https://broadbandmap.fcc.gov/data-download/nationwide-data> with "Availability Data As Of" set to Dec 31, 2022. Checksums are in the manifest so a re-download can be verified. The BDC Public Data API (free FCC account and API token) would allow a scripted download; it was not used.

### 2026-11-20: ACS via the Census API

- Got a Census API key (stored in `.env`, git-ignored). `scripts/01_download/acs_api_download.ipynb` pulls the same 9 tables with `get=group(<table>)` for all counties into `raw_data/acs/api/`, one CSV per table, saved as received (all text).
- The Summary File copies stay in `raw_data/acs/` as an independent cross-check: a test run on 2026-11-20 found the API and Summary File B19013 values identical for all 3,222 counties.
- B19013 (median income) has 1 county with a jam value (`-666666666`) at county level; B28002 has none. Handle in cleaning.

### Deviations from the course data guide

- **Disability table:** the course data guide (2.5) lists B18103, which is *Sex by Age by Vision Difficulty*. Downloaded **B18101** (*Sex by Age by Disability Status*) instead, which is the overall disability measure.
- **Added B01001** (Sex by Age) for elderly share, which the course modeling guideline uses (`elderly share x renter share`).
- **Project folder:** the processed-data folder uses the course data guide's name, `processed_data/`.

### Issues found at download (each resolved in the cleaning sections below)

1. **Connecticut.** From 2022 the Census uses 9 CT planning regions (FIPS 09110-09190) instead of 8 counties. SVI 2022, ACS 2022 and TIGER 2022 use planning regions; Microsoft 2020 (and possibly Form 477 / BDC 2022) use the old counties. Needs a crosswalk or a documented exclusion. This also explains why TIGER 2020 was downloaded.
2. **Scope:** ACS, BDC and Form 477 include Puerto Rico and territories; SVI and Microsoft cover 50 states + DC. Declare the study scope (50 states + DC) and filter.
3. **Microsoft file** has spaces around its column names and stores county IDs without leading zeros (e.g. `1001`); pad to 5 digits.
4. **Ookla** is global (350 MB); clip to the US before the spatial join.
5. **BDC summary** has one row per county x technology x residential/business; filter `geography_type == "County"` and choose `biz_res` and technology rows deliberately.

## 2026-11-21: Download scripts finished, SVI cleaned first

- The download scripts for every source are finished. ACS is available both as Summary File downloads and through the Census API; both are kept, the Summary Files as a cross-check. FCC files are downloaded by hand, because the FCC sites block scripted requests.
- Puerto Rico and the other territories appear in ACS, BDC, Form 477 and RUCC; the scope rule below removes them from every source.
- SVI was cleaned first (02a), because its county list defines the study scope; details in the 2026-11-22 section.

## 2026-11-21: Decisions for cleaning (Step 2+)

Codes were checked against the raw files on 2026-11-21.

| Decision | Choice | Reason |
|---|---|---|
| Study scope | **50 states + DC, 3,144 counties** | What SVI and Microsoft cover; territories have no SVI |
| Connecticut | **Flag and exclude** for sources on the old counties | 9 of 3,144 counties; a crosswalk would add a population-share assumption |
| Primary adoption measure | **ACS B28002, continuous**: `B28002_004E / B28002_001E` (broadband of any type / all households) | Form 477 county tiers are range codes 0-5, not rates. Form 477 stays as an ordinal cross-check. Deviation from both course documents (they prefer Form 477 adoption), noted in the report's limitations (the connection counts and why they are only a second check: 2026-11-30 section) |
| BDC technology grouping | **All Wired and Licensed Fixed Wireless**; "Any Terrestrial" as a sensitivity check | "Any Technology" counts satellite, which covers nearly everywhere and hides gaps; this grouping matches what BEAD treats as reliable service |
| BDC rows | `geography_type = County`, `area_data_type = Total`, `biz_res = R` | One row per county per technology (3,232 county rows) |
| Folder name | `processed_data/`, the course data guide's name | Matches the data guide's required paths (1.1) |

### Connecticut and territories by source (checked 2026-11-21)

| Source | Connecticut codes | Territories present | Rows before scope filter |
|---|---|---|---|
| SVI 2022 | 9 planning regions (09110-09190) | none | 3,144 |
| ACS 2018-2022 | planning regions | Puerto Rico (72) | 3,222 |
| Form 477, Dec 2022 | planning regions | 60, 66, 69, 72, 78 | 3,236 |
| RUCC 2023 | planning regions | 60, 66, 69, 72, 78 | 3,235 |
| **FCC BDC, Dec 2022** | **8 old counties (09001-09015)** | 60, 66, 69, 72, 78 | 3,232 |
| **Microsoft, Oct 2020** | **8 old counties** | none | 3,142 |

This settles Known issue 1: only **BDC and Microsoft** need the Connecticut flag. Form 477 Dec 2022 already uses planning regions. After the scope filter, BDC and SVI differ only by the Connecticut codes.

### New finding: Form 477 has a duplicate DC row

Both Form 477 county files hold a row `11000` (District of Columbia) next to `11001`: in the tiers file in every year from 2021 to 2025, and in the connections file in Dec 2022 (other periods not checked). `11000` is all zeros (Tier codes 0, `all` connections 0); `11001` has the real values (Tier codes 4, `all` = 304). Drop `11000` (`F477_DROP_FIPS`). A filter that only removes territories would keep it as a 3,145th county.

**Scope rule for every cleaning notebook:** keep the rows whose `fips` is in the SVI / TIGER 2022 county set (3,144), not "everything except territories". A set match catches odd rows like `11000`; dropping a list of territories doesn't.

### Findings during cleaning, 02c-02g (checked 2026-11-21)

**Decided 2026-11-21:** (1) Microsoft's Chugach `02063` and Copper River `02066` are left out with `ms_missing_reason = "old_geography"`, the same rule as Connecticut. (2) `acs_wired_rate` (`B28002_007E / B28002_001E`) is included next to `acs_broadband_rate`. (3) BDC fiber is kept as a share (`fcc_fiber_share`). (4) `fcc_tech_mix` counts the 5 terrestrial technologies whose `speed_02_02` is at least **0.05**. Reason: a technology reaching fewer than 1 home in 20 isn't a real option. With any coverage counted (> 0), 2,008 of 3,135 counties score 5; there are 611 cases of a technology reaching between 0% and 1% of homes, e.g. fiber at about 1 home in Phillips AR. 1% and 10% thresholds were not tested (`technology_mix` is not among the model's leading features).

- **Microsoft also uses old Alaska geography:** `02261` Valdez-Cordova instead of `02063` Chugach + `02066` Copper River (split in 2019). They nest exactly, unlike Connecticut. Notebook 02c flags and excludes them, same as Connecticut (`ms_missing_reason = "old_geography"`); copying the parent rate is the alternative.
- **ACS "broadband of any type" (`B28002_004`) includes cellular-only households.** Kusilvak AK: broadband 0.765, wired 0.123, cellular-only 0.609. Notebook 02d keeps `acs_wired_rate` as a sensitivity version of the adoption measure.
- **ACS `-555555555` in MOE columns = controlled estimate, set to 0** (14,888 cells in scope), not `NaN`. `acs_high_moe` (CV > 0.30 for the broadband rate or income, or income missing) flags 7 counties.
- **BDC:** "Any Technology" is ≥ 0.9996 at 25/3 in every county (satellite). Fiber kept as a share (3,025 of 3,135 counties have some fiber, so yes/no barely varies). Tech mix counts the 5 terrestrial technologies reaching ≥ 5% of units, because a technology reaching fewer than 1 home in 20 is not a real option. Provider count includes 4 near-national providers (likely satellite; rank correlation 0.999 with and without them).
- **TIGER:** density must use `ALAND`; 81 counties have more water than land (Cuyahoga: 2,042 km² water vs 1,184 km² land).

### Code structure

- This project's notebooks and download scripts are self-contained: each sets its own paths and constants in its first cells; steps 06a to 12 also read `config/analysis.yaml`. No shared module is imported.

## 2026-11-21: 02c Microsoft Airband usage cleaned

Input `raw_data/microsoft/broadband_data_2020October.csv` (3,142 rows × 5). Output `processed_data/cleaned/ms_county.parquet`: **3,144 rows × 3** (`fips`, `ms_usage_2020`, `ms_missing_reason`), 3,122 with a value. Project notebook: `scripts/02_clean/02c_clean_microsoft.ipynb` (written 2026-11-22).

| Decision | What was done | Reason |
|---|---|---|
| Read as text | `dtype=str` | keeps county IDs as text so they can be padded |
| Column names | stripped (`str.strip()`) | the raw names `' BROADBAND AVAILABILITY PER FCC '` and `' BROADBAND USAGE '` have leading and trailing spaces |
| Key | `fips = COUNTY ID.str.zfill(5)` | 316 IDs (states 01-09) had lost their leading zero; all 3,142 now 5 characters and unique |
| Missing placeholder | `" -   "` → `NaN` with `pd.to_numeric(errors="coerce")`, guarded by an assert that the new NaN count equals the dash count (11) | Excel-style dash; the assert proves `coerce` touched nothing else |
| Suppressed counties | 11 kept as `NaN`, `ms_missing_reason = "suppressed"`: Arthur, Banner, McPherson (NE); King (TX); Covington, Emporia, Fairfax city, Lexington, Manassas Park, Martinsville, Williamsburg (VA) | suppressed by Microsoft (README: fewer than 20 devices); why these places in particular isn't documented |
| Availability column | **dropped** | FCC data as of end-2019 (pre-BDC); availability comes from BDC Dec 2022. It also contradicts the usage column in 50 counties (usage > availability; e.g. Echols GA 0.0002 vs 0.034) |
| Usage scale | kept as a 0-1 share (no rescaling) | already a share: mean 0.3896, median 0.368, min 0.001, max 1.0 |
| Values of exactly 1.0 | **kept** (7 counties: Hyde SD; Colonial Heights, Falls Church, Manassas, Salem, Waynesboro, Winchester VA) | implausible but no documented reason to drop; mention in limitations if Microsoft is used in a result |
| Connecticut | 8 old counties `09001`-`09015` dropped; the 9 planning regions `09110`-`09190` kept with `NaN`, `ms_missing_reason = "old_geography"` | flag-and-exclude decision (2026-11-21) |
| Alaska | `02261` Valdez-Cordova dropped; `02063` Chugach and `02066` Copper River kept with `NaN`, `ms_missing_reason = "old_geography"` | Microsoft uses the pre-2019 boundaries; same rule as Connecticut (decision 2026-11-21), although the new areas nest exactly and the parent rate (0.432) could be copied |
| Output shape | all 3,144 counties (left merge onto the scope set, `validate="one_to_one"`, `indicator=True`), not just the 3,133 matches | every missing value carries its reason into the merge and the QA report |
| Column kept | `ms_usage_2020` only (plus the key and reason) | names come from the TIGER base map; the year is in the name because the data are Oct 2020 (robustness check only, per the time-frame decision) |

Validation (asserts passed): 3,144 unique `fips` equal to the scope set; usage within 0-1; 3,122 non-missing; reason counts 11 / 11; missing exactly when a reason is given; spot checks Cuyahoga `39035` = 0.641, Doña Ana `35013` = 0.335, all 9 CT planning regions `NaN`.

## 2026-11-22: Step 2 cleaning complete (02a, 02b, 02d-02g) and project notebooks

All seven cleaning notebooks are in `scripts/02_clean/` (`02a_clean_svi` … `02g_clean_tiger`). Each one ran top to bottom on 2026-11-22, in order (02a first, since the others read its county set), and every validation assert passed. Each output has 3,144 rows with a unique 5-character `fips` equal to the scope set.

**Types and index in the cleaning notebooks:**
- 02b: `rucc_code` and `rucc_pop_2020` are both stored as `int64`.
- 02b: the `rucc_class` labels are lower case (`"metro"`, like the other two groups); `rucc_metro` marks code ≤ 3 (1,186 counties).
- 02g: the row index is reset after the filter and both Parquet files are saved with `index=False`, so no hidden index column is written.

### 02a SVI → `svi_county.parquet` (3,144 × 8)

| Decision | What was done | Reason |
|---|---|---|
| Read as text | `dtype=str` | keeps `fips` leading zeros |
| Columns | `FIPS`, `RPL_THEMES`, `RPL_THEME1-4`, `EP_NOINT` → `fips`, `svi_overall`, `svi_socioeconomic`, `svi_household`, `svi_minority`, `svi_housing_transport`, `svi_pct_no_internet` | overall and theme percentile ranks (0-1) and the no-internet share (0-100) |
| `-999` | → `NaN` | CDC missing code. None of the kept columns contain it (0 cells), but the step stays in as a guard |
| `svi_complete` | True when all 5 ranks are present (3,144 of 3,144) | flag rather than drop |
| Scope | the 3,144 SVI counties define the study scope (`KEEP`) for every later notebook | |

Validation: ranks within 0-1, no-internet share within 0-100, no Puerto Rico, Cuyahoga `svi_overall` = 0.7305.

### 02b RUCC 2023 → `rucc_county.parquet` (3,144 × 6)

| Decision | What was done | Reason |
|---|---|---|
| Encoding | `encoding="latin-1"` | the file isn't UTF-8 |
| Shape | pivot long → wide (`FIPS` × `Attribute`), 3,235 counties | the raw file has one row per county × attribute (9,703 rows) |
| Scope | territories 60/66/69/72/78 dropped (91 rows) → 3,144, checked equal to the SVI set | |
| Types | `rucc_code`, `rucc_pop_2020` → `int64` | no missing values in scope |
| `rucc_class` | `metro` 1-3 (1,186) · `nonmetro_adjacent` 4/6/8 (1,046) · `nonmetro_remote` 5/7/9 (912) | uses only distinctions USDA defines; adjacency matters for broadband |
| `rucc_metro` | code ≤ 3 | quick filter |

### 02d ACS 2018-2022 → `acs_county.parquet` (3,144 × 21)

| Decision | What was done | Reason |
|---|---|---|
| Load | 9 API tables; `fips` = last 5 characters of `GEO_ID`; only `_NNNE` / `_NNNM` columns kept (163 E + 163 M) | annotation columns aren't data |
| Scope | `isin(KEEP)`: 3,222 → 3,144 per table (Puerto Rico's 78 dropped) | |
| Join | `concat` on the `fips` index → 326 columns; household totals (B28002/B28001/B25003) and population totals (B01003/B01001/B03002) equal across tables | proves the tables line up |
| `-555555555` in MOE | → 0 (14,888 cells) | controlled estimate: no sampling error |
| Other negatives | → `NaN` (2 cells: Loving TX `48301` income and its MOE) | jam value, no estimate |
| Shares | each = lines of a table / that table's line `_001`; counts kept for pop, households, median income | |
| Adoption | `acs_broadband_rate` = B28002_004E / 001E (includes cellular-only); `acs_wired_rate` = 007E / 001E as the sensitivity version | decisions of 2026-11-21 |
| Broadband-rate MOE | Census proportion formula; the "+" radicand in the 11 counties where the "−" one is negative | Census ACS handbook |
| CV | (MOE / 1.645) / estimate | |
| `acs_high_moe` | CV > 0.30 for broadband rate or income, or income missing: 7 counties (`32009`, `35011`, `48109`, `48243`, `48261`, `48269`, `48301`) | flag, not drop |

Validation: all shares within 0-1, wired ≤ broadband, B28002 lines 002 + 012 + 013 = 001, Cuyahoga and Kusilvak spot checks; the no-subscription share matches SVI `EP_NOINT` exactly (max difference 0.0 points after rounding).

### 02e FCC Form 477, Dec 2022 → `f477_county.parquet` (3,144 × 8)

| Decision | What was done | Reason |
|---|---|---|
| Period | `Year == 2022`, `Month == 12` (3,236 rows) | same date as BDC |
| Scope | `isin(KEEP)` → 3,144 | drops territories **and** the all-zero DC duplicate `11000` |
| Tier codes | `f477_tier1-4_code` as `int64` codes 0-5; tier-3 distribution 1: 81, 2: 547, 3: 1,065, 4: 1,157, 5: 294; faster tier ≤ slower tier in every county | ordinal ranges, not rates |
| Connections | `consumer` → `f477_res_conn_k` (thousands); `-9999` → `NaN` with `f477_conn_withheld = True` (80 counties); 50 counties report 0 | withheld by the FCC |
| Cross-check | connections per 1,000 housing units, cut into the readme bands, match `Tier_1` in 99.1% of the 464 counties with 50k+ connections | the two files agree |

### 02f FCC BDC, Dec 2022 → `bdc_county.parquet` (3,144 × 12)

| Decision | What was done | Reason |
|---|---|---|
| Rows | `County` / `Total` / `R` → 15 rows per county (3,232 counties); in scope 3,135 × 15 = 47,025 | one row per county × technology; residential service |
| Out of scope | 97 BDC counties (8 old CT counties + 89 territory counties) | |
| Connecticut | 9 planning regions kept empty, `fcc_missing_reason = "old_geography"` | BDC uses the old counties; flag-and-exclude |
| Main grouping | All Wired and Licensed Fixed Wireless; Any Terrestrial for `fcc_avail_terr_*` | Any Technology ≥ 0.9996 at 25/3 everywhere (satellite); unlicensed FW is the least reliable (Lander NV `32015`: 0.908 vs 0.000) |
| Availability | `fcc_avail_25_3/100_20/250_25/1000_100`: medians 0.861 / 0.793 / 0.733 / 0.223 | |
| Fiber | `fcc_fiber_share` = Fiber at `speed_02_02` (median 0.274; 3,025 counties > 0) | yes/no barely varies |
| Tech mix | count of the 5 individual terrestrial technologies with `speed_02_02` ≥ 0.05: 0 → 1, 1 → 3, 2 → 119, 3 → 419, 4 → 1,387, 5 → 1,206 | 5% threshold (1% and 10% not tested) |
| Providers | distinct `provider_id` with `Fixed Broadband` and `res_st_pct > 0`: median 12, range 2-30 | business-only providers aren't a household choice; includes 4 near-national (likely satellite) providers |
| Types | `fcc_units`, `fcc_tech_mix`, `fcc_provider_count` as nullable `Int64` | whole numbers next to the 9 empty CT rows |

Checks: all shares within 0-1, faster tier ≤ slower tier, technology hierarchy holds, Cuyahoga spot checks.

### 02g TIGER 2022 base map → `county_base.parquet` (3,144 × 8) + `county_base_geo.parquet` (3,144 × 9)

| Decision | What was done | Reason |
|---|---|---|
| Package | geopandas 1.2.0 installed in `.venv` | needed for shapefiles and the Ookla spatial join; pinned in `requirements.txt` |
| Scope | `isin(KEEP)`: 3,235 → 3,144 (91 territory rows); same set as SVI and RUCC | |
| Geometry | all valid, none empty; 3,093 Polygon + 51 MultiPolygon | |
| CRS | kept EPSG:4269 (NAD83) | Aleutians West crosses 180°: maps need reprojection and AK/HI insets |
| Area | `land_km2` = `ALAND` / 1e6, `water_km2` = `AWATER` / 1e6; EPSG:5070 area equals `ALAND + AWATER` (Cuyahoga checked) | density will use land area; 81 counties have more water than land |
| Point | `lat`/`lon` from the Census internal point | always inside the county, unlike a centroid |
| Two files | attributes as plain Parquet for the merge; geometry as GeoParquet (stores the CRS) | the geometry (~124 MB) stays out of the merge |

## 2026-11-29: Steps 3 to 11 run (project notebooks `scripts/03_aggregate` to `scripts/11_policy`)

The project notebooks for steps 03a to 11 were run in pipeline order on the real data (03a, 04, 05a, 06a, 05b, 06b, 07, 08, 09, 10, 11) and checked against the course documents. The whole pipeline was then run end to end with `python scripts/run_analysis.py` (12 steps, 412 s, every step ok); every output file was identical before and after that run except the timestamp in `outputs/quality_report.html`. Seed 467 throughout (`config/analysis.yaml`).

The sections below record every decision per step. The methodological defaults were confirmed on 2026-11-30, each with its reason (listed at the end of the 2026-11-30 section). The monthly price inside `affordability_index` is the sourced FCC benchmark of \$75.93 (2026-11-30 section).

**Items the course documents require (checked 2026-11-29):** `ms_missing` and `usage_gt_avail_flag` are stored in the final dataset (3,144 × 76; the course names both flags in the final file); the config holds the preprocessing settings and the LightGBM search space (guideline 0.3); `county_clusters.parquet` has a per-county `cluster_consensus`; the data dictionary documents the clustering imputation (27 counties) and the cluster and score tables; the step 11 model card states that intervals come from a bootstrap over the 51 states; the report outline gives a verdict for each hypothesis H1 to H6 (H1 holds for adoption only); robustness tiers count a county flagged in exactly half of the rule variants as "likely".

### 2026-11-29: 03a Ookla tiles aggregated to counties

Input `raw_data/ookla/2022-10-01_performance_fixed_tiles.parquet` (6,497,987 world tiles, 2022 Q4) and `processed_data/cleaned/county_base_geo.parquet`. Output `processed_data/aggregated/ookla_county.parquet`: **3,144 rows × 8**. Project notebook `scripts/03_aggregate/03a_aggregate_ookla.ipynb`; ran 2026-11-29 in 7 s.

| Decision | What was done | Reason |
|---|---|---|
| Columns read | 7 of 11 (`tile_x`, `tile_y`, `avg_d_kbps`, `avg_u_kbps`, `avg_lat_ms`, `tests`, `devices`); 364 MB in memory | the WKT `tile` column alone is about 1.2 GB; only the tile center is needed |
| US pre-filter | three loose bounding boxes: lower 48 + DC 1,743,627 tiles, Alaska (incl. Aleutians at 172 to 180° E) 7,804, Hawaii 4,426 → **1,755,857** kept (27% of the world file) | cheap number test before any geometry; the join decides what is in a county. Joining all 4,742,130 tiles outside the boxes matched 0 counties (checked 2026-11-24) |
| Outlier rule | download < 1 Mbps: **6,088** tiles dropped; > 2,000 Mbps: **1** dropped → **1,749,768** (0.35% removed); limits inclusive | course data guide 2.4; stalled tests and measurement artifacts |
| Assignment | tile **center point** (EPSG:4326 declared, converted to the counties' EPSG:4269), `gpd.sjoin(..., predicate="within")` | every tile counts once; a polygon overlap join would double-count border tiles. Course 2.4 allows centroid assignment |
| Unmatched tiles | **141,629** center points in no county (8.1% of cleaned tiles, 2,997,823 tests = 13.2% of tests); largest at Toronto (4,882 tests) and Vancouver | Canada, Mexico and sea inside the loose boxes; correctly excluded |
| Matched | **1,608,139** tiles in **3,140** counties; index unique (no tile in two counties) | |
| Weighting | tests-weighted means: Σ(value × tests) / Σ(tests); kbps / 1000 → Mbps; latency in ms | course data guide 2.4 ("do not simply average tile speeds") |
| Counts kept | `ookla_tests_sum`, `ookla_devices_sum` (device-tile pairs, not unique devices), `ookla_tile_count` | course temporal issue 3: `tests_sum` must be retained |
| Counties without tiles | **4**: Miner SD `46097`, Buffalo SD `46017`, Hyde SD `46069`, Golden Valley ND `38033` → speeds `NaN`, counts 0 | no measurement, so no invented value; zero tests is a fact |
| Low-sample flag | `ookla_low_sample = ookla_tests_sum < 100`: **200** counties (196 with tiles, median 49 tests, plus the 4 with none) | course data guide 2.4 and 4.3. The Project Outline names < 30 (69 counties); see 05a. The cut is 100, the data guide's value; 30 and 10 are reported as sensitivities, and excluding the 200 flagged counties changes no top-5 SHAP feature (step 10) |

Validation (asserts passed): 3,144 unique 5-character `fips` equal to the scope set; tests and tile sums equal the joined tiles; speeds within 1-2,000 Mbps; Cuyahoga `39035` 248.38 Mbps down, 73.47 up, 23.24 ms, 67,868 tests, 20,705 devices, 4,170 tiles; Kalawao HI `15005` 3 tests (flagged); Aleutians West AK `02016` 624 tests.

### 2026-11-29: 04 Merge onto the base map and derived variables

Inputs: the seven cleaned county tables and `ookla_county.parquet`. Outputs `processed_data/final/county_digital_divide.parquet` (**3,144 × 76**, 1.3 MB, including `broadband_gap_wired` and `affordable_price_2pct`) and `county_digital_divide_geo.parquet` (3,144 × 77 with `geometry`, EPSG:4269, 124.7 MB). Project notebook `scripts/04_merge/04_merge.ipynb`; ran 2026-11-29 in 3 s.

| Decision | What was done | Reason |
|---|---|---|
| Join type and order | base map as left table; **left** joins on `fips` in the course order SVI, BDC, Form 477, Microsoft, Ookla, ACS, then RUCC; `validate="one_to_one"`, one `indicator` column per source | course data guide 4.1 ("do not use inner join"); `validate` stops a duplicated key from adding rows (a test with 3 repeated SVI counties gave 3,147 rows without it) |
| Pre-merge checks | all 7 parts: 3,144 rows, unique 5-character `fips`, same set as the base map; 66 data column names, none repeated | a repeated name would become `_x` / `_y` silently |
| Row match | **100%** for all seven sources (3,144 / 3,144); indicator columns dropped after the check | every cleaning notebook wrote the full county list |
| Value present (main column) | svi 3,144 · bdc 3,135 (9 CT regions, `fcc_missing_reason = old_geography`) · f477 tier 3,144 (connections: 80 withheld) · ms 3,122 (11 suppressed + 11 old geography) · ookla 3,140 (4 no tile) · acs 3,144 (median income: 1 empty, Loving TX `48301`) · rucc 3,144 | gaps kept with their reasons; nothing filled across sources (course 4.3) |
| `adoption_rate` | copy of `acs_broadband_rate` (ACS B28002_004 / 001); 0 empty; min 0.360, median 0.835, max 1.000 | decision of 2026-11-21: Form 477 county tiers are range codes, not rates. Deviation from the course's preferred Form 477 adoption measure (temporal issue 1) |
| `broadband_gap` | `fcc_avail_25_3 − adoption_rate`; 3,135 values, 9 empty (CT); min −0.955 (Lander NV `32015`), median 0.022, max 0.468; **1,380 negative, kept**; with `acs_wired_rate` instead of `adoption_rate` only **306** would be negative (stored as the column `broadband_gap_wired`) | course 3.2 with ACS instead of Form 477 adoption. Negative where households counted as adopters use connections the BDC grouping excludes: ACS "any type" includes cellular-only households (also satellite, unlicensed fixed wireless) |
| `speed_ratio` | `ookla_dl_mbps / 100`; 3,140 values, 4 empty; min 0.091, median 1.666, max 4.810; 2,446 above 1; low-sample counties keep their value | the course's `fcc_advertised_max_mbps` is not in the BDC county summary files used here (shares of units, not speeds; the location-level files with advertised speeds were not downloaded); a fixed 100 Mbps benchmark (the 100/20 tier) rescales the measured speed and ranks counties as `ookla_dl_mbps` does. 100 Mbps is the download half of the 100/20 tier this project uses for availability |
| `affordability_index` | `acs_median_income / (MONTHLY_PRICE_USD × 12)` with the \$75.93 FCC 2022 benchmark price (see the 2026-11-30 section); 3,143 values, 1 empty (Loving TX); min 19.65, median 66.88, max 187.08; Cuyahoga 65.93 | course 3.2 allows a national price if documented; no price data in the project. With one price the index is a rescaled income (listed in `never_features`) |
| `technology_mix` | copy of `fcc_tech_mix` as `Int64`: 0 → 1, 1 → 3, 2 → 119, 3 → 419, 4 → 1,387, 5 → 1,206, 9 empty (CT) | satellite excluded (≥ 0.9992 of homes everywhere), licensed and unlicensed fixed wireless counted separately, 5% threshold (decision 2026-11-21) |
| Course flags | `ms_missing` = `ms_usage_2020` empty: **22** (suppressed 11, old geography 11; equals `ms_missing_reason` not empty). `usage_gt_avail_flag` = `ms_usage_2020 > fcc_avail_25_3`, strict, a missing side gives False: **59** | course 2.3 step 4, 4.2, 4.3, 5.3: the final file carries all four course flags (with `ookla_low_sample`, `acs_high_moe`). Strict, no tolerance: the flag only marks counties to inspect, and excluding them changes no top-5 SHAP feature (step 10) |
| Not built here | `digital_vulnerability_score`, `priority_intervention` (Phase 6, step 11); `fcc_missing` (06a analysis base; `fcc_missing_reason` carries the same information) | |
| Column order | key, base map, rucc, svi, acs, f477, bdc, ms, ookla, the 7 derived, then the 2 flags; dtypes float64 45, int64 12, str 8, bool 7, Int64 4 | grouped by topic; types unchanged by the joins |
| Two files | attributes as Parquet, `index=False`; geometry merged with the shapes on the left (GeoDataFrame, CRS kept) | maps only need the 124.7 MB file |

Validation (asserts passed): 3,144 unique `fips` in base-map order; read-back equals the table (`assert_frame_equal`); derived columns recompute from their parts; flag counts 22 / 59 in the saved file; the 9 CT regions are the only empty `broadband_gap` / `technology_mix`; Cuyahoga `39035`: adoption 0.8568, gap 0.1291, speed ratio 2.4838, technology mix 5, SVI 0.7305; geo file 3,144 × 77, EPSG:4269.

### 2026-11-29: 05a Quality report

Input `processed_data/final/county_digital_divide.parquet`; also the cleaned parts (row match), `config/analysis.yaml` and the raw Microsoft CSV. Output `outputs/quality_report.html` (517 KB, headline table + 10 sections, 5 embedded charts, no external files). Project notebook `scripts/05_qa/05a_quality_report.ipynb`; ran 2026-11-29 in 3 s; quality gate passed.

| Decision | What was done | Reason |
|---|---|---|
| Key integrity (hard checks) | 7 checks, all PASS: 3,144 rows, 0 duplicated `fips`, 0 empty, 0 malformed, 0 state-prefix mismatches, 51 states, 0 keys differing from the base map; counties per state listed | course 4.2 / 5.1 (GEOID uniqueness, total county count, state coverage); Objective 1 |
| Missing-rate table | 76 columns: 24 data variables with a gap, 50 complete, 2 reason-label columns (empty by design), **0 unexplained**; largest `f477_res_conn_k` 80 (2.54%), `ms_usage_2020` 22 (0.70%), 13 FCC-based columns 9 (0.29%) | course 5.1; reasons hand-written from this log and checked by assert |
| Match-rate table | row match 100% for all 7 sources; value present 99.3-100%; as-of dates side by side; raw Microsoft: 3,142 rows, 9 not in the base map (8 old CT counties + Valdez-Cordova AK), 3,133 of 3,144 counties found (**99.7%**) | course 4.2 / 5.1 |
| Missingness mechanisms | Mann-Whitney on `acs_pop`, groups with n ≥ 5: BDC/CT 9 (p < 0.001, larger counties), MS old geography 11 (p = 0.002), MS suppressed 11, F477 withheld 80, Ookla low sample 200 (all p < 0.001, smaller counties); n < 5 not tested (Ookla no tile 4, ACS income 1). None MCAR; labels MAR / partly MNAR are judgments | RQ6.1; course 4.3 |
| By state and cross-missingness | 23 of 51 states have an empty value in the 5 main columns; 8 patterns, complete 3,042; heatmap of percent by state × source | course 4.2 "missingness heatmap" and cross-missingness |
| `usage_gt_avail` | Microsoft 2020 usage > BDC 25/3 availability, strict `>`: **59** counties (29 nonmetro_remote of 912, 17 nonmetro_adjacent of 1,046, 13 metro of 1,186); 40 with Any Terrestrial availability; 23 with excess > 0.05; largest Loving TX 0.7525; flagged median population 7,814 vs 26,396 (p < 0.001); full list in the report; the stored `usage_gt_avail_flag` from 04 equals the recomputed flag (assert) | course 4.2 logical check and 5.1. Kept as a flag to investigate: 26 months apart and different units. Strict rule, as in step 04 |
| `ookla_low_sample` | 200 at < 100 (6.36%); 69 at < 30, 26 at < 10; Spearman FCC vs Ookla 0.571 (no cut), 0.582, 0.593, 0.600; metro 11, adjacent 39, remote 150 (χ² = 226.7, df 2, p < 0.001); SD 36 of 66 | course 5.1. The course data guide (< 100) and the Project Outline (< 30) disagree. 100 kept (the data guide's value), 30 and 10 as sensitivities |
| `acs_high_moe` | rule rebuilt from the CV columns and equal to the stored flag; **7** counties (1 rate CV, 5 income CV, 1 income missing), all nonmetro_remote, 5 in TX, median population 980 | course 5.1 and 4.3 (flag, do not impute) |
| Objective 1 | key variables `adoption_rate`, `svi_overall`, `acs_median_income`, `rucc_code`, `fcc_avail_25_3`, `ookla_dl_mbps`, `broadband_gap`, `technology_mix`: A (all present) 3,130 = **99.55% PASS**; B (+ Microsoft) 99.14%; C (and not flagged) 93.26%; 14 incomplete (CT 9, SD 3, ND 1, TX 1) | Project Outline Objective 1. Definition A (all eight key variables present), the plain reading of the objective; B and C are reported beside it |
| Cross-source correlations | 9 Spearman pairs, pass = expected sign and \|ρ\| ≥ 0.30: all 9 pass (FCC-Ookla 0.571, FCC-MS 0.659, FCC-ACS 0.472, Ookla-MS 0.628, Ookla-ACS 0.441, MS-ACS 0.649, SVI-ACS no internet 0.969, SVI no internet vs ACS broadband −0.997, F477 tier vs BDC 0.708) | Objective 6; course 4.2 (FCC vs Ookla sign checks the spatial join). SVI vs ACS is a transcription check (same ACS tables). Expected sign and \|ρ\| ≥ 0.30 (a moderate association); the weakest passing pair is 0.441 |
| Not done | tract-level validation and tract MOE counts | needs tract data that was not downloaded (Objective 6 last criterion, optional extension) |
| Settings | paths and outputs folder from `config/analysis.yaml`; thresholds (100 / 30 / 10, CV 0.30, 95%, ρ 0.30, tolerance 0.05) kept as constants in the notebook | not in the config file |

Validation (asserts passed): integrity all PASS; every gap explained; match counts consistent; the high-MOE flag follows its rule; Objective 1 met under A; all 9 correlations pass; report self-contained (5 images, no external `src`, no script, 10 section anchors); gate: no hard check failed.

### 2026-11-29: 06a analysis setup and descriptive profiling (Phase 0, Phase 1.1)

`scripts/06_eda/06a_setup_and_profile.ipynb`, run top to bottom on 2026-11-29 (22 s). Input `processed_data/final/county_digital_divide.parquet` (3,144 × 76) and `config/analysis.yaml`, which 06a reads and checks but never writes. Outputs `documentation/modeling_frame.md` (45 lines), `processed_data/analysis/analysis_base.parquet` (3,144 × 82), one line in `outputs/run_log.jsonl`, 19 files in `outputs/06_eda/`.

| Decision | What was done | Reason |
|---|---|---|
| Config | `config/analysis.yaml`: seed 467, targets, priority rule, 23 features in 5 families, 10 never-features, 5 flags, CV design | guideline 0.3 reproducibility lock |
| Config: preprocessing and search space | two blocks (11 top-level keys in all): `preprocessing` (log10 for income and density; for clustering median imputation within `rucc_class`, `imputed` flag, z-scores) and `search_space: lgbm` copied from `LGBM_SPACE` in notebook 08 (7 tuned parameters, `n_iter` 15, fixed `n_estimators` 400, `subsample` 0.8, `subsample_freq` 1) | guideline 0.3 asks for feature list, preprocessing pipeline and search space in the YAML; step 08 reads it |
| Seeds and run log | one `np.random.default_rng(467)` per random job; append-only `outputs/run_log.jsonl` (time, notebook, seed, outputs) | guideline 0.3 |
| Modeling frame | `documentation/modeling_frame.md`, generated from the config; counts measured from the data; the "Written" date is kept across reruns; names the notebooks that append to the run log (06a, 07, 09, 11, 12) | guideline 0.2 |
| Goal | explanation first, ranking second | The course asks for both explanation (RQ3) and a ranking (RQ5); explanation leads because the priority list is a rule, not a model output |
| Adoption outcome | `adoption_rate` = ACS B28002 (not Form 477) | documented deviation (decision 2026-11-21): Form 477 county data are range codes 0-5 |
| Analysis columns | 6 added to the 76 final columns: `pop_density` (people per km² of land), `log_pop_density`, `log_median_income` (1 NaN, Loving TX), `fcc_missing` (9), `usage_gap` (22 NaN, median 0.406), `priority_intervention`. `ms_missing` (22) and `usage_gt_avail_flag` (59) come from Step 4 and are only asserted equal to their rules here | one shared definition; no second copy of the Step 4 flags |
| Priority rule | `svi_overall` ≥ 0.7500 (its 75th percentile) and `adoption_rate` ≤ 0.7866 (25th); 786 counties each, **367** both (196.5 expected if unrelated) | course RQ5.1 "worst quartiles for both". The course's quartile rule; step 10 tests 15 other variants (H5) |
| Log transforms | only income and density (skew 1.31 → 0.19 and 26.45 → −0.01); 29 of 56 continuous variables flagged skew > 1, 9 left-skewed | guideline 1.1 names these two; rank methods and trees ignore monotone transforms |
| Missingness | `ookla_low_sample` 200 counties: 0.93% metro, 3.73% adjacent, 16.45% remote, Fisher OR 11.41, median pop 2,452 vs 28,593 (not MCAR; MAR given population); SD 54.5% of counties. `fcc_missing` structural (CT). `ms_missing` no relation to metro (Fisher p 0.51). `acs_high_moe` 7, all remote (Fisher p 0.0497, min expected 2.6) | RQ6.1 |
| Keep all counties | all 3,144 kept; flags kept as model inputs; exclusions tested in Phase 5 | guideline 2.1 needs full coverage. All kept; exclusions tested in step 10 move R² no more than the baseline on the same rows |
| Spearman screening | 6 outcomes × 15 predictors, pairwise complete, Holm: 81 of 90 significant, 16 of them \|ρ\| < 0.1; \|ρ\| cut-off 0.035 for a single test, between 0.046 and 0.051 after Holm (largest not significant / smallest significant) | guideline 1.1 step 3; both cut-offs stated |
| Variable clustering | distance 1 − \|ρ\|, average linkage; 5 pairs \|ρ\| > 0.8 (`svi_minority`/`acs_white_nh` −1.000; the two availability tiers 0.939; `svi_overall`/`svi_socioeconomic` 0.921; gap with each tier 0.878, 0.815) | multicollinearity check. Average linkage (the usual choice for a correlation distance); `acs_white_nh` is left out of the clustering for the −1.000 pair; in OLS the high VIFs are reported and read in the report |
| H1 check | Spearman `svi_overall` vs outcomes within RUCC classes, 1,000 bootstrap resamples: adoption −0.33 / −0.47 / −0.40, all CIs < 0 (consistent with H1); 25/3 availability +0.07 [0.02, 0.13] in metro (not supported); speed ≥ 0 everywhere | descriptive; formal test in Phase 3. 1,000 resamples, enough for 95% percentile intervals of a correlation |
| Urban-rural classes | RUCC classes stand in for RUCA urban / suburban / rural | RUCA is tract level; RUCC chosen on 2026-11-20 |
| Group tests | Kruskal-Wallis + Dunn (Holm) + Cliff's δ, 12 tests, 54 pairs: adoption by RUCC H 665.6, ε² 0.212, metro vs nonmetro δ 0.53-0.57, adjacent vs remote not different (p 0.16); 34 pairs significant, 12 of them negligible | guideline 1.1 step 4 |
| Urban-rural gap | metro − nonmetro median difference, stratified bootstrap 10,000: adoption +0.058 [0.054, 0.063]; mean +0.061 [0.056, 0.065] (BCa agrees); household-weighted +0.076 [0.071, 0.081]; download +82.5 Mbps [77.6, 86.9] | Objective 3 criterion. RUCC's own metro / non-metro split and medians (skewed variables); the mean and household-weighted gaps agree in sign |
| State summaries | unweighted county medians; South holds 318 of 367 priority counties; η² 0.217, ICC 0.209 (78% of adoption variation within states; shuffled η² 0.016) | RQ2.2, RQ2.4. Unweighted county medians, because the county is the unit of analysis |

Validation (asserts passed): config 11 keys with both blocks; Step 4 flags equal their rules; no feature on the never list; base table 3,144 × 82, unique 5-character `fips`, 367 priority counties, Cuyahoga `39035` not priority; profile skew maximum `land_km2`; CT the only state missing FCC; pandas pairwise Spearman equals the loop; Cliff's δ equals 2U/(n₁n₂) − 1; BCa within 0.002 of the percentile interval; every output file exists and is in the run log.

### 2026-11-29: 05b data dictionary

`scripts/05_qa/05b_data_dictionary.ipynb`, run 2026-11-29 (1 s), after 06a. Output `documentation/data_dictionary.md`. The pipeline runs 05b a second time after step 11 (`05b-final`), so the dictionary also documents the cluster and score tables and the composite index weights.

| Decision | What was done | Reason |
|---|---|---|
| Scope | 82 variables: the 76 final columns plus the 6 analysis-base columns; first 76 checked equal to the final dataset. `ms_missing` and `usage_gt_avail_flag` are listed under source "derived (Step 4)" (rows: derived 9, analysis 6) | the analysis uses both files |
| Analysis output tables | when the files exist, a section per table: `county_clusters.parquet` (8 columns incl. `cluster_consensus`) and `county_scores.parquet` (14 columns: `digital_vulnerability_score` with its 4 components, percentile-rank normalization, equal weights 0.25, mean of available components (≥ 3 of 4), no imputation; rank, decile, robust flag, tiers); prints which case ran (both, this run) | preprocessing Step 3.2 "Document"; 05b runs before 07 and 11 on a fresh pipeline, so the sections are conditional (05b runs again after 11 as `05b-final`) |
| Flag names | the course's `high_moe` is `acs_high_moe` (stated in the definition and the notes) | a reader of the course data guide can match the name |
| Computed vs hand-written | type, range, missing count and %, cut points, category counts, download dates computed on every run; definition, source, units, limitations, release dates hand-written with a completeness check (0 problems) | course Step 5.2 fields; prevents silent drift |
| Three dates | observation period, release date, download date per source; download dates from `raw_data/download_manifest.csv` (all 2026-11-21); release date recorded for 1 of 10 sources (BDC revision 2025-05-02), others `not recorded` | course rule: download date is not data currency. Left as `not recorded`; observation period and download date are recorded for every source, and no result depends on the release date |
| Derived columns | carry the dates of every source combined (e.g. `broadband_gap`: BDC 2022-12-31 and ACS 2018-2022) | |
| Price in `affordability_index` | read back from the data, not typed (the 75.93-dollar FCC benchmark, documented with its source) | the documented value is the one the data hold |
| Quoted numbers | every count in the hand-written text asserted against the data (81 counties more water than land; Loving TX income missing; 80 withheld / 50 zero Form 477; 22 Microsoft missing = 11 + 11; 7 values of 1.0; 4 counties without Ookla tiles; low sample = tests < 100; `speed_ratio` = Mbps / 100) | hand-written numbers cannot drift from the data |
| Composites and imputation | composite described from step 11 when `county_scores.parquet` exists; `priority_intervention` is a rule (cut points 0.7500, 0.7866, 367 counties); no imputation in the dataset files, but clustering (07) imputes 27 counties by `rucc_class` median (FCC 9, Microsoft 22, Ookla 4, income 1; `imputed` flag), cross-checked against `county_clusters.parquet` | course Step 3.2 documentation rule |

Validation: every column appears exactly once in the file with all seven fields; missing text in the file equals the computed one for five spot-check columns; notes section present.

### 2026-11-29: 06b spatial exploratory mining (Phase 1.2)

`scripts/06_eda/06b_spatial_clusters.ipynb`, run 2026-11-29 (95 s). Outputs `processed_data/analysis/lisa_clusters.parquet` (3,144 × 9), `outputs/06_eda/morans_i_global.csv`, `spatial_outliers.csv` (270 rows), and 8 figures.

| Decision | What was done | Reason |
|---|---|---|
| CRS | all calculations in EPSG:5070; projected areas match Census land + water within 0.0049%; AK (EPSG:3338) and HI (ESRI:102007) reprojected only for map insets | equal-area, so areas and distances compare across the country. |
| Weights | Queen contiguity (mean 5.91 neighbors) + one symmetric nearest-neighbor link for each of the 3 island counties (Honolulu, Kauai, Hawaii County), row-standardized; 3 components (lower 48 + DC 3,109, Alaska 30, Hawaii) | Queen contiguity, the usual choice for polygons; Rook and KNN-6 give Moran's I within 0.005; `build_w` is reused in later spatial steps |
| Missing values | subset and rebuild weights per outcome: 3,135 (FCC outcomes, CT out), 3,140 (speed, 4 SD/ND counties out), 3,144 (adoption); no imputation; untested counties get no LISA label | imputation would add artificial similarity. |
| Global Moran's I | 999 permutations, `np.random.seed(467)` before each: adoption 0.491, 25/3 availability 0.435, gap 0.396, speed 0.377; pseudo p 0.001 for all | guideline 1.2 step 1; confirms spatial CV is mandatory |
| Weights sensitivity | adoption I: Rook 0.4931, KNN-6 0.4886, Queen with islands 0.4900 (spread 0.0045) | robustness |
| LISA | 999 conditional permutations, seed 467; labels at p < 0.05 uncorrected (887-1,007 significant per outcome); FDR count reported (266-465) | Uncorrected labels on the maps with the FDR counts beside them, so a reader sees both thresholds; the report quotes both |
| Maps | LISA maps for all four outcomes (adoption, gap, 25/3 availability, speed); no-data counties white | guideline 1.2 output "LISA cluster maps" for the four key outcomes |
| Cross-tab | LISA type by SVI quartile and RUCC class (column %); low-low adoption 1.0% of Q1 vs 31.8% of Q4; no χ² p-value (counties dependent) | guideline 1.2 step 2 (RUCC for RUCA) |
| SVI map | `lisa_adoption_svi_map.png`: LISA adoption classes with SVI Q4 counties hatched, lower 48 + AK/HI insets; 250 of 406 low-low counties (61.6%) are in Q4, 77 of 516 high-high | guideline 1.2 step 2 "map these clusters against SVI" |
| Spatial outliers | spatial-lag residual \|z\| ≥ 3 or significant HL/LH: adoption 46 / 75 / 8 strong; gap 45 / 118 / 6 strong; `data_caution` flag (none of the 14 strong rows) | guideline 1.2 step 3; Objective 6 spot checks. \|z\| ≥ 3, a common outlier cut-off; strong rows are listed for inspection only |

Validation: 3,144 rows, CRS EPSG:4269 in, 5070 for calculations; weights symmetric, no islands, rows sum to 1; seeded Moran and LISA reproduce; mean local I = (n − 1)/n × global I; LISA file labels missing exactly where the outcome is missing; outlier residual recomputed by hand for one county.

### 2026-11-29: 07 county archetypes (Phase 2)

`scripts/07_clusters/07_cluster_counties.ipynb`, run 2026-11-29 (26 s). Outputs `processed_data/analysis/county_clusters.parquet` (3,144 × 8), 12 files in `outputs/07_clusters/`, one line in `outputs/run_log.jsonl`.

| Decision | What was done | Reason |
|---|---|---|
| Features | 18: SVI overall + 4 themes, `fcc_avail_25_3`, `fcc_avail_100_20`, `adoption_rate`, `ms_usage_2020`, `ookla_dl_mbps`, `log_pop_density`, 7 demographics | guideline 2.1 groups. |
| `affordability_index` | not used; `log_median_income` stands in | with one national price it is income divided by a constant (r = 1.0). Income stands in |
| `acs_white_nh` | dropped | duplicates `svi_minority` (ρ = −1.000). |
| Imputation | median within RUCC class, `imputed` flag: 27 counties (FCC 9, Microsoft 22, Ookla 4, income 1); none dropped | guideline 2.1 (RUCA → RUCC). Medians within the class keep metro and rural counties apart |
| Scaling / PCA | z-scores on all 18; PCA (PC1 0.323, PC2 0.250, 9 components for 90%) for plots and a check only (ARI 0.933 vs PCA-space K-means) | guideline 2.1 |
| Model selection | K-means k = 3-10, silhouette / CH / DB, unweighted and population-weighted (ARI between them 0.18-0.32) | guideline 2.2 |
| Algorithm cross-check | GMM (full, diagonal) and Ward: at k = 7 ARI 0.31 / 0.45 / 0.38; no k reaches 0.7 for all (only diagonal GMM at k = 3, 4) | guideline 2.2; taxonomy not robust to algorithm: reported as a limitation |
| Data-quality flags | `ms_missing`, `ookla_low_sample`, `acs_high_moe`, `fcc_missing` not clustering features (0/1 columns would split counties by data quality); reported per cluster | guideline 2.1 |
| Consensus | `cluster_consensus` = share of 4 checks agreeing with the K-means cluster (weighted K-means, GMM full, Ward, bootstrap stability ≥ 0.5): 646 counties 1.0, 1,064 0.75, 995 0.5, 402 0.25, 37 0; mean 0.65; per-cluster mean in `stability_diagnostics.csv` (0.48 to 0.83) | guideline 2.2 per-county consensus |
| Run log | one line per run (seed 467, k 7, 100 resamples, 18 features, 13 outputs) | guideline 0.3 |
| Stability | 100 bootstrap resamples, `n_init = 3`, Hungarian matching; mean 0.900 at k = 7 (median 0.99), 17.7% below 0.8 | guideline 2.2. 100 resamples and the usual 0.8 cut for a stable assignment |
| k | **7**, a trade-off: k = 3 is best on silhouette (0.189), Calinski-Harabasz (816) and stability (0.967); k = 7 has the lowest Davies-Bouldin (1.565), the highest stability among k = 5-10 (0.900) and separates profiles that k = 3 and 4 merge | k = 7 for the finer taxonomy RQ5.2 needs; priority status is not used to choose k |
| Main taxonomy | unweighted K-means; weighted reported beside it (47% agreement) | county is the unit of the priority list. |
| Labels | ids by mean SVI; 0 Low-Vulnerability Older Small-Town 721, 1 Affluent Well-Connected Metro 460, 2 Infrastructure-Poor Rural 434, 3 Well-Connected Moderate 675, 4 Dense Diverse Urban 328 (47.8% of population), 5 High-Vulnerability Rural, High Hispanic Share 217, 6 High-Vulnerability Multiple-Barrier 309; each label claim asserted | guideline 2.3 step 2. Labels name the measured profile |
| Profiles | mean and median per cluster × feature with 1,000-resample 95% CIs | guideline 2.3 step 1 |
| Map | all 3,144 counties: lower 48 in EPSG:5070 plus AK and HI insets | guideline 2.3 step 3, Objective 5 "results mapped" |
| LISA overlay | Cramér's V adoption 0.339, availability 0.269, speed 0.256, gap 0.205; 60.5% of cluster 6 in low-low adoption clusters | guideline 2.3 step 3 |
| Priority tier | cluster mean SVI ≥ 0.75 and mean broadband z < 0 → priority (clusters 5, 6: 526 counties, 74.9% of the 367 `priority_intervention` counties, 52.3% precision); cluster 2 "watch" (SVI 0.54, z −1.18) | guideline 2.3 step 4. The guideline's rule (high SVI, below-average connectivity) |
| Leakage | `cluster_id` never a Phase 3 feature | built from the outcomes |

Validation: imputed counties equal the union of FCC, Microsoft, Ookla and income gaps (independent check); 18 unique features, none on the never list except the deliberate `adoption_rate`; imputation leaves observed values unchanged; z means 0 and SD 1; every label claim holds; clusters file 3,144 × 8, consensus within 0-1, no NaN, Cuyahoga in cluster 4 (stability 1.0).

### 2026-11-29: 08 Supervised models with spatial cross-validation

`scripts/08_models/08_spatial_cv_models.ipynb`, run top to bottom on 2026-11-29 (96 s), all asserts passed, seed 467. Input `processed_data/analysis/analysis_base.parquet` (3,144 × 82). Outputs: `processed_data/analysis/` `cv_folds.parquet` (3,144 × 4), `model_matrix.parquet` (3,144 × 36), `oof_predictions.parquet` (125,742 × 6), `best_params.json`, `feature_lists.json`, `models/lgbm_{adoption_rate,priority_intervention,broadband_gap}.txt`; `outputs/08_models/` `model_performance.csv` (40 × 15), `model_performance_ci.csv` (41 rows), `ols_coefficients.csv`, `model_card.md`, `spatial_folds_map.png`, `ols_residuals.png`, `topk_capture_curve.png`, `cv_protocol_comparison.png`, `calibration_priority.png`.

| Decision | What was done | Reason |
|---|---|---|
| Targets | `adoption_rate` (primary regression; mean 0.824, SD 0.072), `broadband_gap` (alternative; 3,135 counties, 9 CT regions have no FCC value), `priority_intervention` (367 counties, 11.7%) | course 3.1; names from `config/analysis.yaml` |
| Interactions | `inc_x_edu` = z(log income) × z(bachelor's), `rural_x_svi` = z(RUCC) × z(SVI), `age65_x_renter` = z(65+) × z(renter); z-scores on all 3,144 counties | course 3.2; a raw product correlates 0.999 with its parent, the z-product 0.50. Fold-wise z-scores change spatial R² by 0.0001 (OLS 0.5951 → 0.5952; LightGBM 0.6217 → 0.6218) |
| `speed_ratio`, `usage_gap` not features | kept in `model_matrix.parquet`, out of all feature lists | `speed_ratio` = `ookla_dl_mbps / 100` exactly (infinite VIF); `usage_gap` contains Microsoft 2020 adoption. Adding `usage_gap` changes default-LightGBM spatial R² 0.622 → 0.618 |
| Feature lists | adoption 26; `broadband_gap` 25 (drops `fcc_avail_25_3`); classifier 20 (drops `svi_overall`, 4 SVI themes, `rural_x_svi`) | leakage: the gap is `fcc_avail_25_3 − adoption`; the label is built from `svi_overall`. Measured (random 5-fold LightGBM): clf AUC 0.956 honest vs 0.980 with SVI columns; reg R² 0.653 vs 0.934 with `acs_wired_rate` + `acs_no_internet_rate`; the 20 classifier features rebuild `svi_overall` with R² 0.848 (classifier AUC is optimistic) |
| Spatial blocks | k-means (k = 5) on unit-sphere coordinates, fitted on lower 48 + DC, AK/HI assigned to nearest block, numbered west to east: 362 / 543 / 699 / 839 / 701 counties; priority 18 / 114 / 12 / 194 / 29 (five blocks, as the course names) | course 3.3; Aleutians cross 180°; fitting AK/HI would create a ~1% block |
| Other protocols | state-held-out (51 folds = `LeaveOneGroupOut` on `state_fips`), random 5-fold (comparison only) | course 3.3. Median km to nearest training county: random 36, state 82, spatial 320; nearest-neighbor Spearman of adoption 0.573 |
| Metrics | pooled out-of-fold; R², RMSE, MAE, Spearman; AUC, PR-AUC, F1 at prevalence (top 367), Brier | course 3.5; a 0.5 threshold is arbitrary for an 11.7% class |
| Top-k capture | gap = households × max(0, 0.8835 − rate), total 2,264,091 households in 2,508 counties; headline = household-weighted ranking, top 10% = 315 counties; rate ranking and priority capture beside it (household capture counts people, not counties, and is the course's top-k metric) | course 3.5. References: households only 0.222, perfect 0.494, true-rate ranking 0.164 |
| OLS diagnostics | full-data OLS on 26 standardized features: R² 0.652 (adj 0.649); Breusch-Pagan p = 8.7e-88 → HC3 SEs (income +3.41 pp/SD, SE 0.17 → 0.25); VIF > 10 for 5 of 26 (`svi_overall` 102.7); Moran's I of residuals 0.206 (k = 8 nearest neighbors on EPSG:5070 points, pseudo p = 0.002, 499 permutations) | rubric Statistical Modeling |
| Fractional logit | Binomial GLM, logit link, HC3: income AME +3.14 pp/SD (OR 1.249), education +1.90; fitted range 0.433-0.971 (OLS 0.482-0.966, none > 1) | course 3.1 bounded-outcome baseline |
| Imputation | median `SimpleImputer` inside each fold's `Pipeline`; LightGBM uses NaN natively | no leakage of held-out medians |
| Candidates | income-only, OLS, fractional logit, ridge/lasso/elastic net (penalty by inner spatial CV), random forest (300 trees), LightGBM default and tuned | course 3.4 |
| Nested tuning | LightGBM: outer 5 blocks, inner `GroupKFold(3)` on blocks, 15 random candidates over num_leaves, max_depth, learning_rate, min_child_samples, L1, L2, colsample_bytree; `n_estimators` 400 fixed; inner scoring neg-RMSE / average precision. Every block chose learning rate 0.03. Tuned minus default R² +0.0075 (paired state bootstrap −0.003 to 0.018): within noise | course 3.4. Search space, `n_iter` and fixed tree settings are read from `config/analysis.yaml` (`search_space: lgbm`); the notebook asserts they equal the logged space |
| Results, adoption (spatial R²) | income-only 0.506, OLS 0.595, fractional logit 0.566, ridge 0.587, lasso 0.596, elastic net 0.598, RF 0.624, LightGBM default 0.622, tuned 0.629 (Spearman 0.810, household capture 0.382). Random-CV R²: OLS 0.643, LightGBM 0.648; state-held-out: OLS 0.626, LightGBM 0.629. Tuned block R²: 0.466 / 0.553 / 0.504 / 0.636 / 0.675 | |
| Results, priority (spatial AUC) | income-only 0.893, logistic 0.949, RF 0.948, LightGBM default 0.948, tuned 0.942; Brier 0.072 / 0.055 / 0.055 / 0.059 / 0.055 (no-skill 0.103); priority capture 0.480 → 0.629 (max 0.858). Tuned LightGBM minus logistic AUC −0.007 (paired state bootstrap −0.020 to 0.005) | LightGBM does not beat logistic regression (stated in the model card) |
| Alternative target | `broadband_gap` spatial R²: OLS 0.755, tuned LightGBM 0.754; top gain `fcc_avail_100_20` 0.688 | mostly re-predicts availability; adoption stays primary |
| Feature checks | default LightGBM spatial R²: main 0.622, + `usage_gap` 0.618, − interactions 0.614, − `fcc_avail_25_3` 0.619 | not saved to the tables |
| Bootstrap CIs | cluster bootstrap over 51 states, 500 draws, paired, OOF predictions fixed. Tuned LightGBM R² 0.629 (0.584-0.663); minus income-only: R² +0.123 (0.091-0.152), household capture +0.019 (−0.012-0.050), AUC +0.049 (0.022-0.076), priority capture +0.150 (0.059-0.226) | course 6.2 says "bootstrap over spatial folds"; 5 folds are too few clusters, states are the documented substitute |
| Final models | settings from the inner-loop search on all counties (15 candidates, seed 467); top gain: adoption `log_median_income` 0.407; priority `log_median_income` 0.326, `acs_white_nh` 0.199 | used only for explanation (step 09); performance quoted from nested OOF |
| Additional outputs | paired CI rows `lgbm_tuned minus lgbm_default` (R²) and `lgbm_tuned minus logistic` (AUC); `model_card.md` (course 6.2 model card); `calibration_priority.png` (reliability diagram); `ols_coefficients.csv` (all 27 OLS terms with classic/HC3 SEs and VIF) | course 6.2, 3.5 |

Validation (checks that can fail: Breusch-Pagan p < 0.05, HC3 SE > classic SE for income, `svi_overall` has the largest VIF, Moran's I of residuals > 0 with p < 0.05): 3,144 unique `fips` in every saved table and the same row order; every county tested exactly once per protocol; state folds equal `LeaveOneGroupOut`; saved boosters reload and match in-memory predictions, and `best_params.json` rebuilds them; Cuyahoga `39035` out-of-fold predictions 0.3-1.1; every figure has title, axis labels, legend and source note.

### 2026-11-29: 09 Explaining the models with SHAP

`scripts/09_explain/09_shap_explain.ipynb`, run top to bottom on 2026-11-29 (about 30-45 s), all asserts passed, seed 467. Inputs: step 08 outputs, `county_clusters.parquet` and `outputs/07_clusters/cluster_summary.csv` (step 07). Outputs: `processed_data/analysis/` `shap_oof_adoption_rate.parquet` (3,144 × 28), `shap_oof_usage_gap.parquet` (3,122 × 27), `shap_oof_priority_intervention.parquet` (3,144 × 22), `shap_clusters.parquet` (3,144 × 3); `outputs/09_explain/` 13 CSV (including `importance_comparison_priority_intervention.csv`), `shap_cluster_profiles.md`, 23 PNG (including `shap_group_importance_adoption_rate.png`, the course's feature-group importance plot; every one captioned "SHAP values describe model associations, not causal effects."); one line in `outputs/run_log.jsonl` with keys `refit_oof_scores_final_params` (R² 0.6331, AUC 0.9537) and `nested_cv_reported` (R² 0.6292, AUC 0.9415, read from step 08's table).

| Decision | What was done | Reason |
|---|---|---|
| Explainer | `TreeExplainer`, tree-path-dependent, raw output (adoption-rate units; log-odds for the classifier); checked equal to LightGBM `pred_contrib` | exact TreeSHAP; no background to choose |
| Held-out SHAP | 5 fold models (spatial blocks) refitted with the final `best_params.json`, SHAP only on each held-out block (final settings, not per-fold tuned ones; the refit R² is reported only as a check). Refit OOF R² 0.633 (nested 0.629 is the reported score), classifier AUC 0.954 (nested 0.942) | course 4.1 "on the held-out spatial folds". Training vs held-out SHAP: R² 0.769 vs 0.570, rank correlation 0.976 |
| Global importance | mean \|SHAP\| vs permutation importance (held-out rows, 10 repeats) vs standardized OLS coefficients. Income 0.0251 (rank 1 in all three); Spearman SHAP-permutation 0.912, SHAP-OLS 0.690 | course 4.1.1. Course names logistic coefficients; for the continuous target the OLS counterpart is used |
| Feature families | 8 families; engineered columns go to their first-named parent's family; Ookla with FCC as "infrastructure and speed". Income & education 42.9%, infrastructure & speed 16.5%, rurality 11.8%, SVI themes 11.0%, race & ethnicity 10.6% | course 4.1.3. RQ3.2: `svi_minority` 0.0059 is the leading SVI column |
| SHAP-ranking intervals | cluster bootstrap over 51 states, 500 draws, plus rank range over the 5 fold models → `shap_importance_ci_adoption_rate.csv`. Income rank 1 in 500/500 draws and all folds; bachelor's rank 2 throughout; `svi_minority` rank 3-4 | course 6.2 asks for bootstrap CIs for SHAP rankings |
| Discrepancy model | target `usage_gap` (3,122 counties), 25 `broadband_gap` features, `broadband_gap` settings: spatial R² 0.381, Spearman 0.614; characteristics-only (no `fcc_*`) R² 0.215; `speed_ratio` without Ookla columns R² 0.578 | course 4.1.4, RQ4.2. No advertised Mbps in BDC, so H3's advertised-vs-measured gap cannot be built |
| H2 | Cliff's delta / Mann-Whitney: SVI +0.03 (p 0.30, not supported), income +0.40 (supported), non-metro +0.26 (supported; the model's RUCC SHAP is positive only for RUCC 8-9) | p-values ignore spatial dependence |
| Local sample | 3 counties per Phase 2 priority/watch cluster (2, 5, 6), seed 467 → 9 waterfalls (three per cluster keep the deliverable readable; the course suggests 5) | course 4.2.1 |
| Dependence | income SHAP crosses 0 near $58,381; education near 20.7% | course 4.2.2 |
| Interactions | strength = 2 × mean \|φ(i,j)\|; strongest pair income × `inc_x_edu` 0.0051; refit without engineered columns: R² 0.634, income × education rank 2 of 253 (0.0016, ~6% of income's main effect); rurality × infrastructure tiny (≤ 0.0003). Loving County `48301` row-sum gap 0.0053 (known missing-value quirk) | course 4.2.3. H6 is tested in step 10 with ACS tract data (partial check) |
| SHAP clusters | standardized SHAP, PCA eigenvalue > 1 (8 components, 61.3%), K-means k = 3-6, k = 3 by silhouette (0.188), labels Affordability-Limited Severe (407; demand-side), Rural Older Moderate (1,426; supply-side), Well-Connected Advantaged (1,311; none); levers aligned with step 11: demand = income & education, supply = infrastructure & speed + rurality, needs = age + disability + housing & tenure, threshold −0.005. Cluster lever means: 0 demand −0.0631 / supply −0.0155 / needs +0.0012; 1 −0.0058 / −0.0099 / −0.0029; 2 +0.0242 / +0.0165 / +0.0026; aligning the levers with step 11 left the primary levers and `shap_cluster_profiles.csv` unchanged. ARI vs Phase 2 0.240; 63.5% of Phase 2 priority-tier counties in cluster 0 | course 4.3 |
| PDP / ALE | top 5 features, 20 quantile bins, product columns recomputed from parents; bachelor's +1.69 pp adoption per +10 pp (25th-75th pct window); income $50k → $60k +2.93 pp | course 4.4 |
| Classifier vs logistic | standardized L2 logistic regression on all counties vs mean \|SHAP\|: top 3 identical (income, `acs_white_nh`, bachelor's), Spearman 0.579 (disability SHAP rank 4 vs logit 9, `fcc_avail_25_3` 6 vs 13, `ookla_lat_ms` 9 vs 20) → `importance_comparison_priority_intervention.csv` | course 4.1.1 names logistic coefficients |
| Classifier | top 367 flagged: 256 TP, 111 FP, 111 FN; TP Tensas Parish LA (0.772), FN Buffalo County SD (0.341 vs threshold 0.346; its `ookla_lat_ms` is missing); income and `acs_white_nh` ~2× more important for priority counties; ranking Spearman 0.935 | course 4.5 |
| Figures | `shap_clusters_overview.png`: integer k ticks, Phase 2 cluster id + name on the heatmap axis; printed paths relative to the project root | |
| Units and figure details | `log_pop_density` is log10 people per **km²** (not per square mile) in text and axis labels; waterfall x-label on the main axis (shap's twin axes put it at the top); Buffalo County's latency SHAP is the treatment of a missing value; cluster names are step 07's labels | data dictionary; figures checked |

Validation: base value + sum of SHAP = out-of-fold prediction for every county (max error 2.4e-15); shap = LightGBM `pred_contrib`; every saved matrix reads back with 3,144 (3,122 for `usage_gap`) unique `fips`; hand PDP = `sklearn.inspection.partial_dependence`; ALE curves centered; all promised files exist.

### 2026-11-29: 10 Robustness, sensitivity and validation (Phase 5)

`scripts/10_robustness/10_sensitivity.ipynb`. Inputs: step 08's `model_matrix.parquet` (3,144 × 36 used columns), `cv_folds.parquet`, `feature_lists.json`, `best_params.json`, `model_performance.csv`; `analysis_base.parquet`; raw ACS summary files (tract rows) and the BDC summary zip. Outputs in `outputs/10_robustness/` (12 CSV/HTML files, 8 figures) and `processed_data/analysis/tract_acs.parquet` (85,396 tracts × 42). Run 2026-11-29: OK in 64 s.

| Decision | What was done | Reason |
|---|---|---|
| One scenario function | `evaluate()`: tuned LightGBM (400 trees, learning rate 0.03, 7 leaves, depth 5, min 23 per leaf; settings from step 08, fixed), the same 5 spatial blocks (362 / 543 / 699 / 839 / 701 counties), TreeSHAP on the held-out block; preprocessing fitted inside the training folds | change the inputs, never the procedure; no leak from held-out counties |
| Baseline | R² 0.633, Spearman 0.812, household-weighted top-10% capture 0.384 (step 08 nested CV: 0.629 / 0.810 / 0.382; the fixed-setting baseline is mildly optimistic and is not reported as performance) | every scenario is judged by its difference from this baseline |
| Noise floor | 10 seeds (467-476): R² SD 0.0010 (range 0.0033), capture SD 0.0016, lowest SHAP rank correlation 0.990; top-5 set changed in 2 of 10 seeds | thresholds must sit above seed noise |
| Materiality rule | material if \|ΔR²\| ≥ 0.02 or SHAP rank correlation < 0.90; a top-5 change alone is not material. | 0.02 ≈ 19 seed SDs; 0.90 far below the lowest seed value |
| SHAP direction | per feature, the Spearman correlation between its values and its SHAP values; a scenario reports how many of the baseline top-10 features (with \|ρ\| > 0.1) change sign | course 5.2 asks whether "the direction and rank of SHAP importance" change; direction is checked as well as rank |
| Imputation scenarios | native NaN (baseline); complete-case (3,130 counties); training-fold median; MICE (`IterativeImputer`, m = 5, 10 iterations, posterior sampling, clipped to the training range). 14 counties (0.45%) have a missing feature: 9 CT planning regions (FCC), 4 counties with 0 Ookla tests (Miner SD, Buffalo SD, Hyde SD, Golden Valley ND), Loving TX (income). R² change ≤ 0.002, SHAP rank ρ ≥ 0.992. | course 5.1 |
| Imputation stress test | 15% of cells of 6 features deleted under MCAR / MAR (by `rucc_code`) / MNAR (low values), seed 467; `inc_x_edu` deleted with `log_median_income`. R² loss: MICE least under MCAR and MAR (0.015), native NaN least under MNAR (0.015), median worst (0.023). Complete-case would keep 1,203 to 1,651 counties. | the real data have too few missing cells to separate the methods (RQ6.2) |
| Microsoft as a feature | + `ms_usage_2020`: R² 0.636, SHAP rank ρ 0.962, enters at rank 3 of 27; + `usage_gap` too: ρ 0.951 (Microsoft rank 2 of 28). Not material; Microsoft stays out of the primary model | 2020 snapshot, partly restates the outcome |
| Form 477 as the outcome | tier-3 code vs ACS adoption: Spearman 0.622 (metro 0.689, adjacent 0.484, remote 0.344); Form 477-trained model: SHAP rank ρ 0.467 (material, a different outcome), `acs_age65_plus` reverses direction; its ranking captures 0.266 of the ACS household gap vs 0.384 (all 3,144 counties; on the 3,064 counties with connection counts, 0.263 vs 0.383). ACS stays the primary outcome; connections per household is a second Form 477 check (2026-11-30 section) | tests the 2026-11-21 deviation from the course's Form 477 preference |
| Flagged counties | excluding `ookla_low_sample` (200), `usage_gt_avail_flag` (59), `acs_high_moe` (7), all three (253 removed: 174 remote, 55 adjacent, 24 metro): R² 0.632 to 0.649, but the baseline on the same rows moves the same way (e.g. 0.650 vs 0.649); SHAP rank ρ ≥ 0.971; no top-5 change, no direction reversal | course 5.2, RQ6.3 |
| Winsorizing | 1st/99th percentile of the training block on 24 continuous features (not `rucc_code`, `technology_mix`); 1,447 of 75,456 cells (1.92%) clipped. LightGBM R² change −0.0002 (ρ 0.998); OLS 0.595 → 0.611. Interaction columns clipped like the others | course 5.2 |
| Priority variants | 16: 3 thresholds × 2 SVI measures × 2 weightings, 3 predicted-adoption (imputation) variants, 1 Form 477 (tier ≤ 2) variant. The config rule reproduces the 367 counties exactly | RQ5.3, H5 |
| Robust priority | priority in ≥ 80% of the 16 variants: **255** (all inside the baseline 367; 69.5%); likely (50-79%) 190; occasional 547; never 2,152; 992 ever flagged. Tier bins are closed on the left (`right=False`), so the 32 counties flagged in exactly 8 of 16 variants are "likely", matching step 11's 50% watch rule. Imputation variants agree at Jaccard 0.981 to 0.991, but the rule's inputs (`svi_overall`, `svi_socioeconomic`, `adoption_rate`, Form 477 code) have 0 missing values, so this is a weak test; household weighting: Jaccard 0.511 (541 counties). The 0.80 cut (a county must survive four in five variants) | H5: weighting not supported (Jaccard below 0.70); imputation not tested (no missing rule inputs) |
| Cross-source correlations | Spearman with 500-draw bootstrap intervals; overall 0.571 / 0.634 / 0.659 / 0.628 (FCC 25/3–Ookla, FCC 100/20–Ookla, FCC 25/3–Microsoft, Ookla–Microsoft); FCC 25/3–Ookla 0.641 metro vs 0.354 remote; no drop with SVI quartile | course 5.5, RQ4.1 |
| Usage-above-availability logit | 3,122 counties, 59 events; model A (4 SVI themes + `rucc_code`): rurality OR 2.14 (1.60-2.87), minority 2.52 (1.78-3.59), socioeconomic 0.63 (0.43-0.92); model B: SVI overall OR 0.96 (0.74-1.24); LR test of the themes χ² = 30.38, 4 df, p = 4.1e-06; ridge (C = 1) same signs | course 5.5 item 2, RQ4.3; Firth not available in statsmodels 0.15 |
| H3 test | discrepancy = percentile rank of FCC 100/20 − percentile rank of Ookla download (3,131 counties); Cliff's delta remote vs metro +0.212 (small), SVI Q4 vs Q1 −0.213; robust to FCC 25/3 (+0.212 / −0.228) and to dropping low-sample counties (+0.155 / −0.184). Rural half supported, high-SVI half not. Romano's cut-offs for Cliff's delta, 0.147 / 0.33 / 0.474 | BDC has availability shares, not advertised speeds: a proxy, stated in the report |
| Tract table | 85,396 ACS tracts parsed from the bulk files; ACS codes ≤ −222,222,222 → NaN; tracts with ≥ 100 households and an adoption rate: 83,083 in 3,140 counties. The 100-household minimum (smaller tracts have very noisy rates) | aggregation check (course 5.3) for the 8 ACS features only; FCC, SVI and Ookla have no tract data in the project |
| Aggregation results | within-county share of tract adoption variance 66.3% (50.5% after removing survey noise; noise = 50.1% of within-county variance); tract model R² 0.521 vs county 0.601 (same 8 features); tract-vs-county SHAP rank ρ 0.643; income and education rank 1-2 at both levels; **`acs_disability_rate` reverses its SHAP direction** (county +0.61, tract −0.93); BDC urban-minus-rural 100/20 gap on the project's grouping (All Wired and Licensed Fixed Wireless): 24.5 points in metro counties with ≥ 10% rural units vs 20.9 in other metro counties (2026-11-30 section) | RQ6.4, H6 (partly) |
| Temporal stability | not run: one ACS vintage (2018-2022) in `raw_data/acs`; the 2013-2017 wave exists but was not downloaded | course 5.4; limitation |
| SHAP rank uncertainty | cluster bootstrap over the 51 states (2,000 draws) next to block and seed ranges: ranks 1-2 certain, `svi_minority` and `rucc_code` in the top 5 in ≥ 99.9%, `log_pop_density` 86.6%, `acs_hispanic` 12.4%; 16 of 26 features have a rank interval ≤ 3 wide. States instead of the course's spatial folds | five folds give at most 126 distinct resamples |
| Appendix | `sensitivity_appendix.html`, 12 sections, 9 tables, 8 embedded figures, 1.26 MB, no external requests; H3 verdicts and direction sentences computed, not typed | course 6.3 deliverable (Phase 5) |

Validation: all asserts passed (row counts, determinism of `evaluate()`, TreeSHAP additivity and equality with LightGBM's `pred_contrib`, in-fold preprocessing, mask rates, priority rule = 367, Cuyahoga's county rate rebuilt from its 421 tracts, sum-of-squares identity, bootstrap ranks, appendix structure).

### 2026-11-29: 11 Composite index, priority matrix and reporting (Phase 6)

`scripts/11_policy/11_priority_and_report.ipynb`. Run 2026-11-29 through `python scripts/run_analysis.py --only 11 --in-place`: OK in 27 s. Outputs: `processed_data/analysis/county_scores.parquet` (3,144 × 14); `outputs/11_policy/` (`priority_matrix.csv/.md`, `priority_counties.csv` (466 rows), `model_card.md`, `policy_brief.md`, `h4_group_shares.csv`, `h4_concentration_curve.csv`, `dvs_validation.csv`, `dvs_weight_schemes.csv`, `requirements_additions.txt` (empty), 4 figures); `documentation/report_outline.md`; one line in `outputs/run_log.jsonl`.

| Decision | What was done | Reason |
|---|---|---|
| Index components | `svi_overall`; 1 − `adoption_rate`; 1 − `fcc_avail_100_20`; reversed `ookla_dl_mbps`; all oriented higher = more vulnerable. | Objective 2 (`digital_vulnerability_score`); social + connectivity sides, each from a documented source |
| Normalization | percentile rank (0, 1] | robust to skew and outliers (one fast county would compress min-max) |
| Weights and aggregation | equal weights (25% each, so connectivity carries 75%), arithmetic mean over available components, ≥ 3 of 4 components (13 counties use 3; none excluded). Equal weights: there is no outside basis for other weights, and random weights keep a mean Spearman of 0.914 | transparent baseline; geometric mean tested as an alternative |
| Score | mean 0.500, SD 0.203, range 0.023-0.986; rank 1 Issaquena County MS; Cuyahoga 0.321 (rank 2,478); deciles of 314-315 | |
| Validation | Cronbach's alpha 0.66 (connectivity only 0.76); PCA PC1 51.9%, PC2 28.3% (SVI 0.84 on PC2); six external indicators all in the expected direction, score stronger than SVI alone on all six; leave-one-out ρ 0.937-0.956 | OECD/JRC Handbook steps 4 and 9; rubric "Composite Index Development" |
| Weight uncertainty | 1,000 Dirichlet(1,1,1,1) draws, seed 467: mean Spearman 0.914 (min 0.549), top-decile retention 0.763 (min 0.413) for the top 315 counties (`ceil`, as in step 08), median 90% rank interval 1,022 places; two-pillar scheme ρ 0.897 / overlap 0.768. Publish deciles rather than exact ranks (median 90% rank interval 1,022 places) | Handbook step 7 |
| Score vs rule | top 367 by score: 219 rule counties; AUC 0.913 (partly circular) | consistency check |
| H4 | divide = households without a subscription (14,652,439 of 125,736,353, 11.7%). Rule counties: 11.7% of counties, 2.6% of households, 6.1% of the divide (95% CI 5.3-7.0%), enrichment 2.35 (2.27-2.45); top 367 by count: 60.5% of the divide, enrichment 0.89; metro 77.9% of the divide; Gini 0.218 | H4: not supported as stated; the per-household enrichment follows from the selection rule |
| SHAP families → levers | 26 features → 8 families (step 09) → demand / supply / needs; SVI-theme and race families never define a tier; barrier at ≤ −0.005 (0.5 points of predicted adoption) | additivity of SHAP; race must not be an eligibility rule |
| Tiers | 7 ordered rules: Affordability + access 206, Affordability-limited 117, Multiple-barrier 26, Infrastructure-poor rural 10, No dominant barrier 6, Rural-elderly 1, Needs-led (metro) 1. Seven tiers, so that every tier rule is literally true | course 6.1 has four rows; the data add "Affordability + access" (the largest) and two catch-all rows so every rule is literally true |
| Watch counties | not rule-priority but priority in ≥ 50% of the 16 step 10 variants: 99 | near misses for funders |
| Robustness file required | step 11 reads `priority_robustness.csv` and stops if it is missing | step 10 always runs before 11 in the pipeline |
| Tier map | lower 48 in EPSG:5070 with Alaska (8 priority counties) and Hawaii (0) as insets; legend outside the map; watch counties hatched over their tier color | a legend inside the map would cover counties in TX/NM, and every tier color must be easy to tell apart (rubric: labeled, readable charts) |
| Model card | written by code (1,233 words): the uncertainty line states step 08's design (cluster bootstrap over 51 states, 500 draws read from step 08's card, seed 467); regression table adds RMSE and MAE, classifier table F1; classifier caveat (label built from SVI and adoption; features rebuild `svi_overall` with random-CV R² 0.848, read from step 08's card; logistic AUC 0.949 vs tuned LightGBM 0.942, paired difference −0.007 (95% CI −0.020 to 0.005) from step 08's CI row); tuned minus default LightGBM R² 0.008 (95% CI −0.003 to 0.018), so tuning gives no clear gain (sentence chosen by the interval); points to `outputs/08_models/model_card.md` for per-model detail; targets, 26 / 20 features, as-of dates checked against this log, spatial and state-held-out CV, performance with CIs, robustness from step 10, limitations with counts (22 no Microsoft, 9 no BDC, 200 low-sample Ookla, 7 high-MOE, 59 usage > availability, the \$75.93 benchmark price), ethics | course 6.2 |
| Policy brief | six recommendations generated from the numbers; 640 words of prose, Flesch-Kincaid grade 7.9 (rough counter). The third summary bullet says the model links low adoption more to income and education than to missing wires, with the average lever pulls in priority counties (demand −6.0, supply −1.3 points); "about 2.4 times as likely" names its comparison (other counties, 0.274 / 0.112; 2.35 vs the national rate); the map caption carries the SHAP caveat; the model-check line says the AUC is optimistic. The six recommendations, worded as what the model links low adoption to | rubric "Policy Relevance", "Clarity for Diverse Audiences"; deduction "No policy recommendations" |
| Report outline | sections with measured numbers, 17 rubric criteria, the 6.3 checklist (19 file rows, all present), deduction checklist (5 automatic checks pass) | course 6.3 |
| Reproducibility check | `scripts/run_analysis.py` must compile and list 03a…11 in order; all 23 checked packages must be pinned at the installed version (`requirements_additions.txt` is empty) | course 6.2 reproducibility package |

Validation: all asserts passed (3,144 unique fips, SHAP row order, 367 priority counties, score range, hand-recomputed scores, external signs, Dirichlet weights, H4 totals, curve end points, family sums = feature sums, tier rules literally true, saved table read back, model card and brief claim guards, deduction checks, pins).

### 2026-11-29: `scripts/run_analysis.py` and `requirements.txt`

| Decision | What was done | Reason |
|---|---|---|
| One-command run | `scripts/run_analysis.py` executes the project notebooks in pipeline order 03a → 04 → 05a → 06a → 05b → 06b → 07 → 08 → 09 → 10 → 11 with `nbclient` (fresh kernel per notebook, working directory = the notebook's folder), stops at the first failure, prints a summary (step, status, seconds, error) and exits 1 on failure | course 6.2: "a `run_analysis.py` script that executes Phases 1-6 end-to-end" |
| Options | `--list` (dry run), `--skip-data` (skips the slow data steps 03a, 04, 05a), `--from`, `--only` (one or more steps), `--timeout` (default 7,200 s per cell), `--in-place` (save over the notebooks in `scripts/`; default saves executed copies to `outputs/executed_notebooks/`) | a failed run never overwrites a good notebook unless asked |
| Log | one JSON line per step in `outputs/run_analysis_log.jsonl` | course 0.3: log every run |
| Not included | downloads (01) and cleaning (02a-02g) | run once on the raw files; their outputs are the pipeline's inputs |
| Pins | `requirements.txt` pins 24 packages read from the venv (Python 3.13.17): ipykernel, numpy, pandas, pyarrow, python-dotenv, requests, pyyaml, geopandas 1.2.0, pyogrio, shapely, pyproj, libpysal, esda, mapclassify, scipy, statsmodels, scikit-learn, scikit-posthocs, lightgbm, shap, joblib, matplotlib, nbclient, nbformat | reproducibility: every imported package is pinned |

Validation: `--list` and `--list --skip-data --from 07` print the plan; a test with three temporary notebooks (ok, failing, ok) ran the first, stopped at the second with exit code 1, listed the third as not run and logged both; `--only 11 --in-place` ran notebook 11 for real (27 s).

### 2026-11-29: steps 10, 11 and `run_analysis.py`: shared definitions and checks

| Decision | What was done | Reason |
|---|---|---|
| Reasons kept in this log | notebooks 10 and 11 and their outputs (model card, brief, outline, appendix) state each decision; the title cells point to `documentation/processing_log.md` for the reasons | one place for every reason |
| H1 in the outline | the "Hypotheses H1-H6: verdicts" section reports H1 for all four outcomes from `outputs/06_eda/h1_svi_by_stratum.csv`: adoption ρ −0.376 (−0.405 to −0.345), FCC 25/3 −0.111, FCC 100/20 −0.092, Ookla +0.043; supported in every RUCC stratum only for adoption (availability positive in metro counties, speed not lower with SVI) | H1 names four outcomes, not adoption alone |
| H2-H6 verdicts in the outline | H2 from `h2_usage_gap_groups.csv` (support = positive difference, p < 0.05, Cliff's delta ≥ 0.147): SVI not supported (δ 0.03, p 0.30), income supported (δ 0.40), non-metro supported (δ 0.26); H3 proxy from `h3_discrepancy_tests.csv` (remote vs metro +0.212, SVI −0.213); H4 from `h4_group_shares.csv`; H5 from `priority_robustness.csv` (255 robust, weighting Jaccard 0.511); H6 from the step 10 aggregation tables (66.3% within-county, disability reverses direction). Final verdict wording: 2026-11-30 section | every hypothesis gets an explicit, file-based verdict |
| One lever definition | `LEVERS` and `THRESHOLD = -0.005` are defined once, in notebook 11 section 5a; the notebook and `priority_matrix.md` say so; step 09 aligns to it | consistent typology across steps |
| Top-10% count | `ceil(0.10 × 3,144)` = 315 in step 11, as in step 08 | one definition |
| H4 figure | the rate curve drawn wide and pale, the priority-first curve thin and dashed on top, plus a zoom inset on the first 5% of households; the annotation sits in the legend | so the priority-first curve is not hidden under the rate curve |
| Weight-scheme asserts | top set has 315 counties; every alternative weighting scheme has Spearman < 1 and > 0.8 | an assert must be able to fail |
| Findings cells | notebooks 10 and 11 end with a code cell that prints the findings from the variables, so the summary cannot drift from the run | numbers typed into markdown would not follow a re-run |
| Paths in outputs | notebooks print only the root folder's name and paths relative to it | saved outputs show no local paths |
| 6.3 checklist | adds `outputs/09_explain/shap_group_importance_adoption_rate.png` (written by step 09) | course asks for feature-group importance as PNG/PDF |
| `run_analysis.py` | step 12 (`scripts/12_report/12_report_figures.ipynb`) runs last when the notebook exists (optional step); a missing `requirements.txt` or missing notebook stops the run with a one-line message (exit 1), and an unreadable notebook is reported as a failed step, not a stack trace | a missing input must stop the run with a clear message; tested: missing requirements.txt → message, exit 1; `--only 12` with the notebook removed → message, exit 1; invalid notebook JSON → "cannot read notebook (NotJSONError)" |

Validation: `python scripts/run_analysis.py --only 10 11 --in-place` OK (50 s, 27 s); all asserts pass.


### 2026-11-29: 12 Report figures, key numbers and the technical report

`scripts/12_report/12_report_figures.ipynb`, run in place (about 30 s). It reads only saved outputs of steps 04-11 (no model is refitted) and writes `outputs/12_report/` (14 figures, `key_numbers.json`, `key_numbers.md`) and `documentation/technical_report.md` (filled from `scripts/12_report/technical_report_template.md`).

**What the report draws from:** `analysis_base.parquet`, `lisa_clusters.parquet`, `county_clusters.parquet`, `county_scores.parquet`, `oof_predictions.parquet`, the final geo file; the step 06-11 output tables (urban-rural gap, Moran's I, H1 strata, group tests, region/state/variance tables, cluster summary and model selection, performance and CI tables, OLS coefficients, SHAP importance/CI/families, H2 groups, sensitivity, priority variants and robustness, cross-source correlations, usage-flag logit, H3 tests, aggregation tables, H4 shares, priority matrix, index validation and weight schemes); the step 11 model card (as-of table); `outputs/run_log.jsonl`; the step 10 sensitivity appendix (HTML) and the step 11 model card for numbers stated only there; and, for 14 numbers that no output file holds (step 09: ALE effects x3, income SHAP zero crossing, speed_ratio R2, SHAP-cluster silhouette and PC1 share; step 10: tract-count vs spread rho; step 11: Gini, weight-draw minimum rho, top-decile retention and its size 315, rank-interval width, score AUC), the saved cell output of those notebooks, read by regular expression with the cell number recorded in the source.

**Figures** (`outputs/12_report/`, 200 dpi, numbered in the order the report first mentions them): fig01 adoption map; fig02 composite-index decile map; fig03 wired availability minus wired subscriptions map; fig04 urban-rural gap with 95% CIs; fig05 LISA map of adoption; fig06 SHAP importance with bootstrap intervals and family shares; fig07 R² / AUC by model and CV protocol with intervals; fig08 top-k capture curve; fig09 agreement between broadband measures by county group; fig10 K-means archetype map; fig11 archetype profile heatmap (medians in real units); fig12 priority-tier map (rule + watch counties); fig13 H4 concentration; fig14 sensitivity summary (ΔR², SHAP rank agreement, priority-rule Jaccard).

| Decision | What was done | Reason |
|---|---|---|
| Read-only step | every number and figure from saved outputs; the top-k curve recomputed from saved out-of-fold predictions and asserted equal to the step 08 table at 10% | no refitting; the report cannot drift from the analysis |
| Key-number registry | every number registered with value, text and source file (442 in `key_numbers.json`); template with placeholders only, filled by `format_map`; a missing placeholder raises an error | course rubric: no statistical or transcription errors; every number traceable |
| Cross-file agreement | 18 asserts where two files hold the same result (priority count in 4 places, robust count, watch count, tier counts ×2, H4 enrichment and share, index alpha, metro share of the divide, flagged-county counts ×2, 100/20 means in the policy brief, tuned R² vs the 09 run log, lever means and the 2.44 ratio vs the policy brief, Moran's I in the report outline): all agree | stop rather than publish a mismatch |
| Verdicts guarded | each hypothesis verdict and each strong claim ("gain", "includes zero", "not material") asserted against its numbers before writing | course 6.2; rubric deduction for interpretation errors |
| Hypothesis verdicts | the verdict words are defined once in the notebook and each is asserted against its numbers; final verdicts in the 2026-11-30 section and report Section 5.7 | numbers in report Section 5.7; checked against report_outline.md |
| Wording | the model links low adoption more to income and education than to access, with lever means 6.0 vs 1.3 points and access counting in 242 of 367; classifier caveat (features rebuild SVI, R2 0.85; logistic as good: -0.007, CI -0.020 to 0.005); tuning gain +0.0075 (CI -0.003 to 0.018) within noise; intervals = bootstrap over the 51 states; H4 ratios named (2.44 vs other counties, 2.35 vs national rate); robustness tiers 190 / 547; cluster-label caveat (Nome AK, 2% Hispanic, in the "High-Vulnerability Rural, High Hispanic Share" cluster); consensus 65% | each statement must match its numbers and caveats |
| Figure style | Okabe-Ito for categories, viridis for ordered values, PuOr for diverging; title, axis labels with units, legend or color bar, wrapped source note on every figure; SHAP caveat on Figures 6, 12 and 14 | rubric "poorly labeled visualizations" (-2 each); course 6.2 SHAP caption |
| Maps | all 3,144 counties; lower 48 in EPSG:5070, Alaska EPSG:3338, Hawaii ESRI:102007 as insets (not to scale); state outlines dissolved from full shapes; geometry simplified for drawing only; no-data counties hatched and counted | every county is shown, including Alaska's 8 priority counties |
| Class breaks | adoption map: round breaks with the lowest at the observed minimum; gap map: symmetric breaks around 0; index map: deciles | readable legends; deciles because the median 90% rank interval is 1,022 places |
| Profile heatmap | cluster medians of the observed (not imputed) values, colored by distance from the national median in IQRs | real units in every cell |
| Report text | limitations each with an implication; no causal verbs (asserted) | rubric Limitations Awareness, Clarity for Diverse Audiences |
| Constants kept in the notebook | materiality thresholds read from the step 10 code; low-sample cut 100 verified against the flag | not in `config/analysis.yaml` |
| Run log | one line in `outputs/run_log.jsonl`, replacing this notebook's earlier line | course 0.3 |

The price, the verdict words, the recommendations and the figure set were decided on 2026-11-30 (last section). The report text lives in the template; the generated file is never edited by hand.

Validation (asserts passed): 14 figures exist (> 50 KB), are embedded in the report and are numbered in order of first mention; every key number has a value and an existing source; no placeholder left; no causal phrases; every verdict condition holds; the cross-file checks agree; capture curve equals step 08 at 10%.

## 2026-11-30: checks against the course documents

The project was checked against the Project Outline, the course data guide, the course modeling guideline and the grading rubric. Each row below gives the decision, the reason and the counts. The pipeline then ran in place (steps 03a to 11 and `05b-final`, then steps 11, `05b-final` and 12 again), every step ok.

**Data and measures (step 04, final dataset 3,144 × 76)**

| Decision | What was done | Reason |
|---|---|---|
| Wired gap | column `broadband_gap_wired` = `fcc_avail_25_3` − `acs_wired_rate`: negative in 306 counties; `broadband_gap` (the "any type" gap) is kept and negative in 1,380; Spearman between the two 0.814 | `broadband_gap` subtracts unlike quantities (wired and licensed fixed-wireless availability minus adoption of any type, which includes cellular-only plans); the wired version is nearly like-for-like (its availability side also counts licensed fixed wireless, a median of 2.5 points of availability) |
| Price inside `affordability_index` | \$75.93 a month: the FCC 2022 reasonable-comparability benchmark for 25/3 Mbps with unlimited data (Public Notice DA 21-1588, released 2021-12-16, table on page 3) | a sourced national figure; it is a rate ceiling for subsidized carriers built from the Urban Rate Survey, not an average price, and the report says so. With one national price the index still ranks counties exactly like income |
| 2% yardstick | column `affordable_price_2pct` = 0.02 × median household income / 12 (median county \$101.56 a month); \$75.93 is above it in 331 of 3,143 counties | the FCC's 2%-of-income yardstick (Lifeline order FCC 16-38, paragraph 408) turns income into a county-specific affordable price |

**Analysis (steps 06b to 11)**

| Decision | What was done | Reason |
|---|---|---|
| Urban-rural availability gap within metro counties (step 10) | BDC urban/rural split uses the main grouping (All Wired and Licensed Fixed Wireless); Any Terrestrial as the sensitivity. Metro counties with 10%+ rural units vs other metro counties: median gap 24.5 vs 20.9 points (Any Terrestrial 19.4 vs 14.3; "Any Technology" gives 18.3 vs 11.1) | "Any Technology" includes satellite, the grouping rejected on 2026-11-21 |
| Form 477 connections per household (step 10) | sensitivity outcome, the course data guide's route for connection counts (2.2): `f477_res_conn_k` × 1,000 / ACS households (`outputs/10_robustness/f477_connection_rate.csv`). 3,064 counties with counts (80 withheld); 473 rates above 1 capped at 1; 1,506 flagged because rounding the counts to thousands moves the rate materially (step 10 rule). Spearman with ACS adoption 0.457 (0.577 without flagged counties); model R² 0.252; SHAP rank correlation with the ACS model 0.401 (material). Each ranking is scored on its own outcome's gap as well as on the ACS gap (`outcome_ranking_capture.csv`): on the counties with counts, ACS ranking on the ACS gap 0.383; tier ranking on the tier gap 0.267; connections ranking on the connections gap 0.281 | the counts are published in thousands, so rounding dominates the rate in half of the counties; that is why the tier code stays the main Form 477 check and the connections rate is a second check. Scoring every ranking on the ACS gap alone favored the ACS outcome by construction |
| Cluster label (step 07) | cluster 5 labeled "High-Vulnerability Rural, High Hispanic Share" | the cluster also holds Native-majority counties (for example Nome Census Area, AK), so the label names what the clustering features measure rather than one group |
| k = 7 (step 07) | a trade-off: k = 3 is best on silhouette (0.189), Calinski-Harabasz (816) and stability (0.967), and k = 3 and 4 are the only solutions where a diagonal Gaussian mixture agrees above ARI 0.7 (0.73, 0.72); k = 7 has the lowest Davies-Bouldin (1.565), the highest stability among k = 5-10 (0.900) and separates profiles that k = 3 and 4 merge | choosing k for "two priority-rich clusters" would use the outcome the clusters are later judged by |
| Index variants (step 11) | the course data guide's definition (3.2), z(SVI overall) + z(`broadband_gap`) with equal weights, included in the weight-scheme table as a named variant: Spearman 0.040 with the project index (top-decile overlap 10.5%); with the wired gap 0.214 (14.9%) | shows how far the documented difference from the data guide moves the ranking; the four-part index stays the headline because it scores low adoption and low availability as separate deficits |
| Validation labels (step 11) | only Microsoft usage (Spearman −0.745) and the Form 477 tier code (−0.779) are labeled external validation; income, the no-computer share, the cellular-only share and the bachelor's share are labeled convergent checks (`validation_type` column in `dvs_validation.csv`) | the convergent indicators come from the same ACS survey as adoption or overlap with SVI's inputs, so they are not independent |
| Model-based wording (step 11) | policy brief, priority matrix and model card say what the model links low adoption to; tier names are marked model-based; the 117 "Affordability-limited" counties are described by their measured availability (74% of locations at 100/20, 81% at 25/3, against 75% at 100/20 outside the list) | SHAP contributions are associations in the model, not causes or measured barriers |
| Maps and plots (steps 06b, 09, 11) | `lisa_adoption_svi_map.png` uses the same colors for high-high and low-low as the adoption LISA map; SHAP waterfall and beeswarm plots use readable feature names, raw values with units and the state in county titles; step 11's tier map has Alaska and Hawaii insets | the same category keeps one color across figures; plots must be readable without the code |
| OLS residual Moran's I (step 08) | k = 8 nearest neighbors on the counties' internal points projected to EPSG:5070, the equal-area projection step 06b also uses (06b's own weights are Queen contiguity on the polygons): 0.206, pseudo p 0.002 (0.200 with neighbors measured in degrees) | distances in degrees are distorted away from the equator |

**Running the project**

| Decision | What was done | Reason |
|---|---|---|
| Run order | 01 downloads; 02a first, then 02b, then 02c-02g (they read 02a's county list, 02g also 02b's file); then `run_analysis.py`: 03a, 04, 04b, 05a, 06a, 05b, 06b, 07, 08, 09, 10, 11, `05b-final`, 12 | 05b runs again after step 11 so the data dictionary documents the cluster and score tables and the composite index weights; step 12 reads saved outputs of steps 08-11, so runs use `--in-place` |
| Geometry without raw data | step 04b, `scripts/04_merge/build_geometry.py`: builds `county_digital_divide_geo.parquet` from the public TIGER 2022 county zip (downloaded if absent, checked against the manifest) and the tracked final dataset; output identical to step 04's file (Queen contiguity: 18,576 links) | the 124.7 MB geometry file is too large for git; `run_analysis.py --skip-data --in-place` runs steps 04b and 06a-12 from a fresh clone |
| Tracked inputs | `raw_data/fcc/bdc_us_fixed_broadband_summary_by_geography_D22_02may2025.zip` (6.0 MB) and `processed_data/analysis/tract_acs.parquet` (5.6 MB) are in git; step 10 uses the tract cache when the raw ACS files are absent | step 10 must run without the 1.2 GB of raw data |
| Runner and config | `run_analysis.py` exits with code 1 on an empty plan and logs unexpected errors as a failed step; 06a reads and checks `config/analysis.yaml` and never writes it; `requirements-lock.txt` holds the full environment (82 packages) | a run must fail loudly, and a config change must not be undone by a re-run |
| Download notebooks | a downloaded file replaces its row in `raw_data/download_manifest.csv` instead of adding one; the ACS Summary Files are in the download list; the ACS API notebook cross-checks the Summary Files (0 differing estimates in 9 tables) | a fresh download must pass the notebooks' own one-row-per-file check |

**Report and documents (steps 11 and 12)**

| Decision | What was done | Reason |
|---|---|---|
| Hypothesis verdicts | H3: not tested as stated (the location-level BDC files, which carry advertised speeds, were not downloaded; proxy reported for information). H4: not supported as stated (the 367 counties are 11.7% of counties and hold 6.1% of the divide; the per-household enrichment follows from the selection rule; the 367 counties with the most unconnected households hold 60.5%). H5: weighting not supported (household-weighted Jaccard 0.511, below a stated threshold of 0.70), imputation not tested (no missing rule inputs). H1, H2 and H6: partly supported, with what holds named (H1: adoption in every rurality class, availability outside metro counties only, speed not lower; H6: the mixed-metro part rests on a 3.7-point difference in medians without an interval, so it is called weak). The verdict words are defined once in step 12 and fill both the verdict table and the introduction's count | each verdict must follow from its numbers; step 12 asserts every condition before the text is written |
| Interpretation | SHAP results worded as associations in the model; the supply share may be understated (availability is measured after the adoption it is compared with, and ACS counts cellular-only plans); race coefficients read relative to the remaining groups, with their VIFs; p-values near 0.01 called suggestive because the OLS residuals are spatially clustered; LISA counts given with their false-discovery-rate counts (465 of 997 significant counties; low-low 167 of 406, high-high 277 of 516) | avoid over-reading the statistics |
| What was not done | the report states it: tract-level SVI, FCC availability and Ookla were not built in this project; the temporal check was not run (the 2013-2017 ACS wave exists); state-held-out CV is introduced as the less strict test "contrary to the usual framing", with the distance evidence (82 km vs 320 km) | the data for these checks exist; the report says they were not done |
| Figures | 14 report figures, numbered in the order the report first mentions them (`fig01_*.png` to `fig14_*.png`), including the agreement between the broadband measures by county group and the H4 concentration figure; Figure 3 maps the wired gap (wired service offered but not taken up), the measure the text reads that way | the RQ4 and H4 sections each need a figure; figures are numbered in reading order |
| Report text | American spelling; Jaccard, HC3 and ALE defined at first use; the high-sampling-error rule (CV above 0.30) stated in the data section; per-source values present; a comparison with published work and references (accessed 2026-11-30); the table of documented differences from the course documents is in the report's limitations section, with rows for the composite index, the price, the gap and the fiber share | the report must stand on its own |
| Outline | `documentation/report_outline.md` (step 11) follows the report's sections, says what each covers, and maps every rubric criterion to a report section | the outline mirrors the report section by section |

**Decisions confirmed on 2026-11-30** (each row above gives its reason): the Ookla low-sample cut of 100 tests; the 100 Mbps `speed_ratio` benchmark; the 5% `technology_mix` threshold; the strict usage-above-availability rule; Objective 1 definition A; the cross-source pass rule; explanation first as the goal; the quartile priority rule; log transforms of income and density only; all counties kept; average linkage for variable clustering; 1,000 bootstrap resamples for H1; RUCC classes; the metro/non-metro median gap; unweighted state medians; release dates left as `not recorded`; EPSG:5070 for calculations; Queen weights with island links; no imputation for spatial statistics; uncorrected LISA labels with FDR counts beside them; the 3-standard-deviation outlier cut; the 18 clustering features; income in place of `affordability_index`; `acs_white_nh` left out of the clustering; median imputation within RUCC class for clustering; 100 bootstrap resamples and the 0.8 stability cut; k = 7; unweighted K-means; the cluster labels; the cluster priority tier rule; z-scores on all counties for interactions; `speed_ratio` and `usage_gap` not used as features; the classifier without SVI columns; five spatial blocks; F1 at prevalence; household-weighted top-10% capture as the headline; inner scoring; the state bootstrap; final settings for out-of-fold SHAP; feature families; the discrepancy-model settings; three waterfalls per cluster; interaction settings; the SHAP lever threshold and alignment; ALE settings; the materiality rule; the imputation settings and stress test; ACS as the primary outcome; winsorizing settings; the 0.80 robustness cut; Cliff's delta cut-offs; the 100-household tract minimum; the composite index components, equal weights and deciles; the seven tiers; and the wording of the six recommendations.
