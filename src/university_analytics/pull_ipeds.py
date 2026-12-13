"""Scripted IPEDS pull into the bronze layer.

Downloads the published IPEDS complete data files (public, NCES) for the
components the engine uses — directory, enrollment, completions,
admissions, financial aid, finance, graduation rates — and lands them
untouched in data/bronze/<component>/<year>/ with a manifest recording
source URL, rows, and SHA-256. Raw files are never edited in place;
silver and gold are built from bronze.

Usage: python -m university_analytics.pull_ipeds [--year 2023]
"""

from __future__ import annotations

import argparse
import csv
import hashlib
import io
import json
import urllib.request
import zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
BASE_URL = "https://nces.ed.gov/ipeds/datacenter/data"

# Component -> IPEDS file stem template. Finance and aid lag a year in
# IPEDS naming (2022-23 files carry the 2223 suffix).
COMPONENTS = {
    "directory": "HD{year}",
    "enrollment": "EF{year}A",
    "completions": "C{year}_A",
    "admissions": "ADM{year}",
    "financial_aid": "SFA{prev2}{year2}",
    "finance": "F{prev2}{year2}_F1A",
    "graduation_rates": "GR{year}",
}


def file_stem(component: str, year: int) -> str:
    return COMPONENTS[component].format(
        year=year, prev2=str(year - 1)[-2:], year2=str(year)[-2:]
    )


def pull_component(component: str, year: int, bronze_dir: Path) -> dict:
    stem = file_stem(component, year)
    url = f"{BASE_URL}/{stem}.zip"
    with urllib.request.urlopen(url, timeout=120) as response:
        payload = response.read()
    with zipfile.ZipFile(io.BytesIO(payload)) as archive:
        csv_name = next(n for n in archive.namelist() if n.lower().endswith(".csv"))
        raw = archive.read(csv_name)
    dest = bronze_dir / component / str(year) / f"{stem}.csv"
    dest.parent.mkdir(parents=True, exist_ok=True)
    dest.write_bytes(raw)
    rows = sum(1 for _ in csv.reader(io.StringIO(raw.decode("utf-8", errors="replace")))) - 1
    return {
        "component": component,
        "year": year,
        "file": stem,
        "source_url": url,
        "rows": rows,
        "sha256": hashlib.sha256(raw).hexdigest(),
        "path": str(dest.relative_to(ROOT)) if dest.is_relative_to(ROOT) else str(dest),
    }


def pull_all(year: int, bronze_dir: Path | None = None) -> list[dict]:
    bronze_dir = bronze_dir or ROOT / "data" / "bronze"
    manifest = [pull_component(c, year, bronze_dir) for c in COMPONENTS]
    bronze_dir.mkdir(parents=True, exist_ok=True)
    (bronze_dir / "manifest.json").write_text(
        json.dumps(manifest, indent=2) + "\n", encoding="utf-8"
    )
    return manifest


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--year", type=int, default=2023)
    args = parser.parse_args()
    for entry in pull_all(args.year):
        print(f"{entry['component']}: {entry['file']} {entry['rows']} rows -> {entry['path']}")


if __name__ == "__main__":
    main()
