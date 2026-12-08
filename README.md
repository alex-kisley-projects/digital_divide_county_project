# Digital Divide Across U.S. Counties

IST 467 course project. A reproducible county-level dataset (3,144 counties, 50 states and DC) that joins CDC SVI, FCC Broadband Data Collection and Form 477, Microsoft Airband, Ookla Speedtest, ACS and USDA rural-urban codes on a TIGER/Line base map, followed by exploratory and spatial analysis, county clustering, models with spatial cross-validation, SHAP explanations and a list of priority counties. Analysis anchor year: **2022** (reasoning in `documentation/processing_log.md`).

> **Fastest way to re-run the analysis** (from a fresh clone, no raw data, no API key, about 7 minutes):
>
> ```powershell
> py -3.13 -m venv .venv
> .venv\Scripts\Activate.ps1
> pip install -r requirements.txt
> python scripts/run_analysis.py --skip-data --in-place
> ```
>
> This runs step 04b (builds the county map file; downloads the public 83 MB TIGER county zip once) and then steps 06a to 12 from the tracked analysis-ready dataset. `--list` shows the plan without running anything.

## Where to start

| You want | Open |
|---|---|
| The written report | `documentation/technical_report.md` |
| The analysis-ready dataset | `processed_data/final/county_digital_divide.parquet` (3,144 × 76, one row per county, key `fips`) |
| Every variable, with source, as-of date, units and missing rate | `documentation/data_dictionary.md` |
| Every data decision and its reason | `documentation/processing_log.md` |
| The data quality report | `outputs/quality_report.html` |
| The plan for the analysis (one page) | `documentation/modeling_frame.md` |
| Policy brief, priority matrix, model card | `outputs/11_policy/` |
| The rubric criteria and course deliverables, mapped to files | `documentation/report_outline.md` |
| Differences from the course documents, and the limitations | `documentation/technical_report.md`, Section 8 |

## Setup

```powershell
py -3.13 -m venv .venv
.venv\Scripts\Activate.ps1
pip install -r requirements.txt   # or requirements-lock.txt for the exact package set, dependencies included
Copy-Item .env.example .env       # only for the ACS API download: paste your Census API key into .env
```

`requirements.txt` pins the packages the code imports; `requirements-lock.txt` is the full `pip freeze` of the same environment (Python 3.13.17). In VS Code, pick the `.venv` kernel for notebooks.

## Pipeline

| Step | Folder | Output |
|---|---|---|
| 1. Download raw data | `scripts/01_download/` | `raw_data/` and `raw_data/download_manifest.csv` |
| 2. Clean each source (02a-02g) | `scripts/02_clean/` | `processed_data/cleaned/` |
| 3. Aggregate Ookla tiles to counties | `scripts/03_aggregate/` | `processed_data/aggregated/ookla_county.parquet` |
| 4. Merge onto the county base map, derived variables | `scripts/04_merge/` | `processed_data/final/county_digital_divide.parquet` and `county_digital_divide_geo.parquet` |
| 4b. Build the county map file without the raw data | `scripts/04_merge/build_geometry.py` | `processed_data/final/county_digital_divide_geo.parquet` |
| 5. Quality report and data dictionary | `scripts/05_qa/` | `outputs/quality_report.html`, `documentation/data_dictionary.md` |
| 6. Setup, profiling, spatial clusters (Moran's I, LISA) | `scripts/06_eda/` | `outputs/06_eda/` |
| 7. County types (clustering) | `scripts/07_clusters/` | `outputs/07_clusters/` |
| 8. Models with spatial cross-validation | `scripts/08_models/` | `outputs/08_models/` |
| 9. SHAP explanations | `scripts/09_explain/` | `outputs/09_explain/` |
| 10. Robustness and sensitivity | `scripts/10_robustness/` | `outputs/10_robustness/` |
| 11. Composite index, priority counties, policy brief | `scripts/11_policy/` | `outputs/11_policy/`, `processed_data/analysis/county_scores.parquet` |
| 12. Report figures and the technical report | `scripts/12_report/` | `outputs/12_report/`, `documentation/technical_report.md` |

## Running it

**Analysis only (steps 06a-12).** The command in the box above. Everything it needs is in git except the county map file, which step 04b rebuilds: it reads the public TIGER/Line 2022 county zip (downloaded into `raw_data/geographic/` if absent and checked against the size and SHA-256 in the manifest) and joins it to the tracked final dataset. The geometry is not simplified, so the spatial weights match the full pipeline exactly. Use `--in-place`: step 12 takes some key numbers from the saved outputs of the 08-11 notebooks in `scripts/`, so they must be saved there. Settings shared by the analysis notebooks (seed 467, targets, feature lists, cross-validation, search space) are in `config/analysis.yaml`; the notebooks read it and never write it.

**Full rebuild from the raw data** (1.2 GB, not in git):

1. **Raw data.** `scripts/01_download/public_downloads.ipynb` downloads every directly linkable source (TIGER, RUCC, SVI, Microsoft, Ookla and the ACS Summary Files) and checks all raw files against the manifest; `acs_api_download.ipynb` pulls the same ACS 2018-2022 county tables through the Census API (needs `.env`) and cross-checks them against the Summary Files. `download_public.py` and `download_acs_summary_file.py` are the same public downloads as plain scripts. Files that exist are skipped; a downloaded file replaces its row in the manifest. Four FCC files are downloaded by hand because the FCC sites block scripts (the fifth, the BDC county summary that step 10 reads, is in git); their pages are listed in `public_downloads.ipynb` and their checksums in `raw_data/download_manifest.csv`.
2. **Cleaning.** Run the seven notebooks in `scripts/02_clean/`: **02a first, then 02b, then the rest** (02c-02g, any order). 02b-02g read the county list from 02a's `svi_county.parquet`, and 02g also reads 02b's RUCC file. Each writes one file to `processed_data/cleaned/` (02g writes two).
3. **Everything else, one command:**

```powershell
python scripts/run_analysis.py --in-place            # steps 03a to 12; --list shows the plan, --from 08 resumes
```

`run_analysis.py` runs each notebook in a fresh kernel and stops at the first failure (exit code 1; also when no step matches the options). It runs the data dictionary (05b) twice, after 06a and again after 11, so the dictionary also covers the county clusters and the composite index. Each model run is logged in `outputs/run_log.jsonl`, each pipeline step in `outputs/run_analysis_log.jsonl`.

## Data

Raw files are never edited; all changes happen in `processed_data/`. Raw and processed data are mostly not in git because they are large and re-creatable. The exceptions are small:

| File in git | Size | Why |
|---|---|---|
| `processed_data/final/county_digital_divide.parquet` | 1.3 MB | The analysis-ready dataset (deliverable) |
| `processed_data/analysis/county_scores.parquet` | 0.1 MB | Composite `digital_vulnerability_score`, `priority_intervention` and priority tiers (deliverable) |
| `processed_data/analysis/tract_acs.parquet` | 5.6 MB | Tract-level ACS cache for step 10 (built from the 0.6 GB ACS Summary Files when they are present) |
| `raw_data/fcc/bdc_us_fixed_broadband_summary_by_geography_D22_02may2025.zip` | 6.0 MB | FCC BDC county availability for step 10; a browser-only download |
| `raw_data/download_manifest.csv` | 8 KB | URL, download time, size and SHA-256 of every raw file |

The county map file `processed_data/final/county_digital_divide_geo.parquet` (125 MB) is too big for git; step 04 writes it in a full rebuild and step 04b rebuilds it otherwise.
