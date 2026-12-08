"""Download the public, directly linkable raw sources into raw_data/.

Analysis anchor year: 2022 (SVI 2022 is the newest SVI release and is built
on ACS 2018-2022 5-year estimates, so every other source is aligned to it).

Raw files are immutable: this script skips any file that already exists and
writes one row per downloaded file to raw_data/download_manifest.csv (url,
download time, size, sha256), replacing the file's earlier row if it has one,
so every raw file can be traced to its source.

The ACS Summary Files (raw_data/acs/*.dat and their documentation) come from
the companion script download_acs_summary_file.py; the notebook
public_downloads.ipynb downloads both sets.

Files are streamed to disk byte for byte with requests. pandas holds the
source list and writes the manifest; it never parses the downloaded files,
because reading and re-writing them would change their bytes.

Run from the project root:  python scripts/01_download/download_public.py
"""
import hashlib
from datetime import datetime, timezone
from pathlib import Path

import pandas as pd
import requests

ROOT = Path(__file__).resolve().parents[2]
RAW = ROOT / "raw_data"
MANIFEST = RAW / "download_manifest.csv"
MANIFEST_COLUMNS = ["folder", "file", "url", "observation_period",
                    "downloaded_utc", "bytes", "sha256"]

SOURCES = pd.DataFrame(
    [
        # County base maps. 2022 matches ACS/SVI 2022 (Connecticut planning regions);
        # 2020 kept for Microsoft 2020 data, which uses the old 8 CT counties.
        ("geographic", "tl_2022_us_county.zip",
         "https://www2.census.gov/geo/tiger/TIGER2022/COUNTY/tl_2022_us_county.zip",
         "TIGER/Line 2022 vintage"),
        ("geographic", "tl_2020_us_county.zip",
         "https://www2.census.gov/geo/tiger/TIGER2020/COUNTY/tl_2020_us_county.zip",
         "TIGER/Line 2020 vintage"),
        # USDA ERS Rural-Urban Continuum Codes (county-level rurality; RUCA is tract-level)
        ("geographic", "Ruralurbancontinuumcodes2023.csv",
         "https://ers.usda.gov/sites/default/files/_laserfiche/DataFiles/53251/Ruralurbancontinuumcodes2023.csv",
         "RUCC 2023 (2020 Census + ACS 2016-2020)"),
        # CDC/ATSDR SVI 2022, United States (national ranking), county level
        ("svi", "SVI_2022_US_county.csv",
         "https://svi.cdc.gov/Documents/Data/2022/csv/states_counties/SVI_2022_US_county.csv",
         "SVI 2022 (ACS 2018-2022)"),
        ("svi", "SVI2022Documentation.pdf",
         "https://www.atsdr.cdc.gov/place-health/media/pdfs/2024/10/SVI2022Documentation.pdf",
         "SVI 2022 documentation"),
        # Microsoft Airband broadband usage, county level (latest public snapshot)
        ("microsoft", "broadband_data_2020October.csv",
         "https://raw.githubusercontent.com/microsoft/USBroadbandUsagePercentages/master/dataset/broadband_data_2020October.csv",
         "Microsoft usage, October 2020"),
        ("microsoft", "README.md",
         "https://raw.githubusercontent.com/microsoft/USBroadbandUsagePercentages/master/README.md",
         "Microsoft repo README (method and limitations)"),
        # Ookla fixed broadband tiles, 2022 Q4 (Oct-Dec), matches FCC BDC Dec 2022
        ("ookla", "2022-10-01_performance_fixed_tiles.parquet",
         "https://ookla-open-data.s3.amazonaws.com/parquet/performance/type=fixed/year=2022/quarter=4/2022-10-01_performance_fixed_tiles.parquet",
         "Ookla fixed, 2022 Q4"),
    ],
    columns=["folder", "file", "url", "observation_period"],
)


def sha256(path: Path) -> str:
    """SHA-256 of a file, read in 1 MB chunks so big files don't fill memory."""
    h = hashlib.sha256()
    with path.open("rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def download(url: str, dest: Path) -> None:
    """Stream url to dest via a .part file, renamed only when complete."""
    tmp = dest.with_suffix(dest.suffix + ".part")
    headers = {"User-Agent": "research-download/1.0"}
    with requests.get(url, headers=headers, stream=True, timeout=600) as r:
        r.raise_for_status()
        with tmp.open("wb") as f:
            for chunk in r.iter_content(chunk_size=1 << 20):
                f.write(chunk)
    tmp.replace(dest)


def log_to_manifest(source, dest: Path) -> None:
    """Record one saved file in the manifest: replace the file's earlier row if it has one, else add a row.

    The tracked manifest already lists every raw file, so a download on a fresh clone must replace that
    row, not add a second one (the validation needs exactly one row per file). When an earlier row exists,
    its SHA-256 is compared with the new file's, and a difference is printed: the source has changed.
    """
    row = {
        "folder": source["folder"],
        "file": source["file"],
        "url": source["url"],
        "observation_period": source["observation_period"],
        "downloaded_utc": datetime.now(timezone.utc).isoformat(timespec="seconds"),
        "bytes": str(dest.stat().st_size),
        "sha256": sha256(dest),
    }
    if MANIFEST.exists():
        manifest = pd.read_csv(MANIFEST, dtype=str, keep_default_na=False)
    else:
        manifest = pd.DataFrame(columns=MANIFEST_COLUMNS)
    same = (manifest["folder"] == row["folder"]) & (manifest["file"] == row["file"])
    if same.any():
        first, *extra = manifest.index[same]
        same_sha = manifest.loc[first, "sha256"] == row["sha256"]
        print("  manifest row replaced: " + ("same SHA-256 as the earlier download" if same_sha else
              "SHA-256 differs from the earlier download, so the source file has changed since then"))
        manifest = manifest.drop(index=extra)                 # any duplicate rows fold into one
        manifest.loc[first, MANIFEST_COLUMNS] = [row[c] for c in MANIFEST_COLUMNS]
    else:
        manifest = pd.concat([manifest, pd.DataFrame([row], columns=MANIFEST_COLUMNS)], ignore_index=True)
    part = MANIFEST.with_name(MANIFEST.name + ".part")        # write the whole file, then swap it in
    manifest[MANIFEST_COLUMNS].to_csv(part, index=False, lineterminator="\n")
    part.replace(MANIFEST)


def main() -> None:
    sources = SOURCES.copy()
    sources["dest"] = [RAW / folder / name
                       for folder, name in zip(sources["folder"], sources["file"])]
    sources["exists"] = sources["dest"].map(Path.exists)

    for dest in sources.loc[sources["exists"], "dest"]:
        print(f"skip (exists): {dest.relative_to(RAW).as_posix()}")

    for _, source in sources.loc[~sources["exists"]].iterrows():
        dest = source["dest"]
        dest.parent.mkdir(parents=True, exist_ok=True)
        print(f"downloading {source['folder']}/{source['file']} ...", flush=True)
        download(source["url"], dest)
        log_to_manifest(source, dest)  # logged per file, so a later crash can't orphan it
        print(f"  done, {dest.stat().st_size:,} bytes")

    print(f"downloaded {(~sources['exists']).sum()}, skipped {sources['exists'].sum()}")


if __name__ == "__main__":
    main()
