"""Download ACS 2018-2022 5-year tables from the Census table-based Summary File.

The Summary File needs no API key. It is the same official release as the
Census API pull in acs_api_download.ipynb, one pipe-delimited file per table
covering every geography, so the two downloads cross-check each other.
Files are saved whole and unmodified; county rows (GEO_ID starting
"0500000US") are selected later in scripts/02_clean/.

Year matches SVI 2022, which is built on this same ACS release.
Columns: <TABLE>_E### = estimate, <TABLE>_M### = 90% margin of error.
Labels for each ### are in ACS20225YR_Table_Shells.txt.

Each downloaded file gets one row in raw_data/download_manifest.csv, replacing
the file's earlier row if it has one.

Files are streamed to disk byte for byte with requests. pandas builds the
download list and writes the manifest; it never parses the .dat files here.

Run from the project root:  python scripts/01_download/download_acs_summary_file.py
"""
import hashlib
from datetime import datetime, timezone
from pathlib import Path

import pandas as pd
import requests

ROOT = Path(__file__).resolve().parents[2]
OUT = ROOT / "raw_data" / "acs"
MANIFEST = ROOT / "raw_data" / "download_manifest.csv"
MANIFEST_COLUMNS = ["folder", "file", "url", "observation_period",
                    "downloaded_utc", "bytes", "sha256"]
BASE = "https://www2.census.gov/programs-surveys/acs/summary_file/2022/table-based-SF"

TABLES = {
    "B28002": "Internet subscriptions (adoption)",
    "B28001": "Computers in household",
    "B19013": "Median household income",
    "B15003": "Educational attainment, 25+",
    "B03002": "Hispanic/Latino origin by race",
    "B18101": "Disability status by sex and age (guide's B18103 is vision difficulty only)",
    "B01003": "Total population",
    "B01001": "Sex by age (elderly share)",
    "B25003": "Housing tenure",
}
DOCS = ["ACS20225YR_Table_Shells.txt", "Geos20225YR.txt", "README.txt"]


def build_file_list() -> pd.DataFrame:
    """One row per file to download: name, url, observation period."""
    tables = pd.DataFrame({"file": pd.Series([f"acsdt5y2022-{t.lower()}.dat" for t in TABLES],
                                             dtype="str")})
    tables["url"] = BASE + "/data/5YRData/" + tables["file"]
    tables["observation_period"] = "ACS 5-year 2018-2022"

    docs = pd.DataFrame({"file": pd.Series(DOCS, dtype="str")})
    docs["url"] = BASE + "/documentation/" + docs["file"]
    docs["observation_period"] = "ACS 5-year 2018-2022 docs"

    files = pd.concat([tables, docs], ignore_index=True)
    files["folder"] = "acs"
    files["dest"] = files["file"].map(lambda name: OUT / name)
    return files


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
    OUT.mkdir(parents=True, exist_ok=True)
    files = build_file_list()
    files["exists"] = files["dest"].map(Path.exists)

    for name in files.loc[files["exists"], "file"]:
        print(f"skip (exists): {name}")

    for _, source in files.loc[~files["exists"]].iterrows():
        print(f"downloading {source['file']} ...", flush=True)
        download(source["url"], source["dest"])
        log_to_manifest(source, source["dest"])  # logged per file
        print(f"  done, {source['dest'].stat().st_size:,} bytes")

    print(f"downloaded {(~files['exists']).sum()}, skipped {files['exists'].sum()}")


if __name__ == "__main__":
    main()
