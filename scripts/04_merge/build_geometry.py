"""Build the map file processed_data/final/county_digital_divide_geo.parquet without the raw-data rebuild.

Step 04 writes this file at the end of the merge: the county polygons from the TIGER/Line 2022 county
shapefile (via 02g), joined to the analysis-ready dataset. The file is about 125 MB, too big for git,
so a fresh clone does not have it. This script makes the same file from two inputs only:

    raw_data/geographic/tl_2022_us_county.zip       public Census download (83 MB), fetched if absent
    processed_data/final/county_digital_divide.parquet   tracked in git

No API key and no hand downloads. The geometry is not simplified: the analysis steps build Queen
neighbours from it (18,576 links), and simplified shapes change those links.

The zip is checked against its size and SHA-256 in raw_data/download_manifest.csv before use.
If the map file already exists and its table equals the final dataset, nothing is rebuilt
(use --force to rebuild anyway).

Usage (from the project root, with the project's virtual environment active):
    python scripts/04_merge/build_geometry.py            # build if missing or out of date
    python scripts/04_merge/build_geometry.py --force    # always rebuild
    python scripts/04_merge/build_geometry.py --out other.parquet   # write somewhere else (for checks)
"""
import argparse
import hashlib
import shutil
import sys
import urllib.request
from pathlib import Path

import geopandas as gpd
import pandas as pd

ROOT = Path(__file__).resolve().parents[2]
MANIFEST = ROOT / "raw_data" / "download_manifest.csv"
ZIP_FOLDER, ZIP_NAME = "geographic", "tl_2022_us_county.zip"
FINAL = ROOT / "processed_data" / "final" / "county_digital_divide.parquet"
OUT = ROOT / "processed_data" / "final" / "county_digital_divide_geo.parquet"
CRS_EPSG = 4269          # NAD83, as published by the Census and kept by 02g and 04


def sha256(path):
    h = hashlib.sha256()
    with open(path, "rb") as fh:
        for block in iter(lambda: fh.read(1 << 20), b""):
            h.update(block)
    return h.hexdigest()


def tiger_zip():
    """Return the path of the TIGER county zip, downloading it if absent; check it against the manifest."""
    manifest = pd.read_csv(MANIFEST, dtype=str)
    row = manifest[(manifest["folder"] == ZIP_FOLDER) & (manifest["file"] == ZIP_NAME)]
    assert len(row) == 1, f"expected one manifest row for {ZIP_FOLDER}/{ZIP_NAME}, found {len(row)}"
    row = row.iloc[0]
    path = ROOT / "raw_data" / ZIP_FOLDER / ZIP_NAME
    if not path.exists():
        path.parent.mkdir(parents=True, exist_ok=True)
        part = path.with_name(path.name + ".part")
        print(f"Downloading {ZIP_NAME} ({int(row['bytes']) / 1e6:.0f} MB) from {row['url']}", flush=True)
        with urllib.request.urlopen(row["url"], timeout=300) as resp, open(part, "wb") as fh:
            shutil.copyfileobj(resp, fh, 1 << 20)
        part.replace(path)
    size, digest = path.stat().st_size, sha256(path)
    assert size == int(row["bytes"]), f"{ZIP_NAME}: {size} bytes, manifest says {row['bytes']}. Delete {path} and run again to download it afresh."
    assert digest == row["sha256"], f"{ZIP_NAME}: SHA-256 differs from the manifest. Delete {path} and run again to download it afresh."
    print(f"{ZIP_NAME}: size and SHA-256 match the manifest")
    return path


def up_to_date(out, final):
    """True when the map file exists and holds exactly the final dataset plus a geometry for every county."""
    if not out.exists():
        return False
    try:
        geo = gpd.read_parquet(out)
    except Exception:                                    # unreadable or partial file: rebuild it
        return False
    table = pd.DataFrame(geo.drop(columns="geometry"))
    return (geo.crs is not None and geo.crs.to_epsg() == CRS_EPSG and geo.geometry.notna().all()
            and list(geo.columns[:2]) == ["fips", "geometry"] and table.equals(final))


def build(out):
    final = pd.read_parquet(FINAL)
    assert final["fips"].is_unique and final["fips"].str.len().eq(5).all()

    # 02g: read the shapefile from the zip, keep the study counties in TIGER order, check the shapes
    raw = gpd.read_file(tiger_zip(), columns=["GEOID"])
    assert len(raw) == 3235 and raw.crs.to_epsg() == CRS_EPSG
    tiger = raw[raw["GEOID"].isin(set(final["fips"]))].reset_index(drop=True)
    assert len(tiger) == len(final) and set(tiger["GEOID"]) == set(final["fips"]), "TIGER and final county lists differ"
    assert tiger.is_valid.all() and not tiger.is_empty.any()
    geom = gpd.GeoDataFrame({"fips": tiger["GEOID"], "geometry": tiger.geometry}, crs=raw.crs)

    # 04: merge the final table onto the shapes, same call and order as step 04
    geo = geom.merge(final, on="fips", how="left", validate="one_to_one")
    out.parent.mkdir(parents=True, exist_ok=True)
    geo.to_parquet(out, index=False)

    check = gpd.read_parquet(out)
    assert isinstance(check, gpd.GeoDataFrame) and check.crs.to_epsg() == CRS_EPSG
    assert check.shape == (len(final), final.shape[1] + 1) and check.geometry.notna().all()
    assert check["fips"].tolist() == final["fips"].tolist(), "row order differs from the final dataset"
    pd.testing.assert_frame_equal(pd.DataFrame(check.drop(columns="geometry")), final)
    print(f"Wrote {out.relative_to(ROOT).as_posix() if out.is_relative_to(ROOT) else out.name}: "
          f"{check.shape[0]:,} rows x {check.shape[1]} columns, EPSG:{CRS_EPSG}, {out.stat().st_size / 1e6:.1f} MB")


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--force", action="store_true", help="rebuild even when the map file is up to date")
    ap.add_argument("--out", type=Path, default=OUT, help="output path (default: processed_data/final/county_digital_divide_geo.parquet)")
    args = ap.parse_args(argv)
    out = args.out.resolve()
    final = pd.read_parquet(FINAL)
    if not args.force and up_to_date(out, final):
        print(f"{out.name} is up to date with {FINAL.name} ({len(final):,} counties); nothing to do")
        return 0
    build(out)
    return 0


if __name__ == "__main__":
    sys.exit(main())
