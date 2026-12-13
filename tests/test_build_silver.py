import csv

import duckdb
import pytest

from university_analytics.build_silver import TABLES, build
from university_analytics.pull_ipeds import file_stem

HEADERS = {
    "directory": ["UNITID", "INSTNM", "CITY", "STABBR", "SECTOR", "ICLEVEL",
                  "CONTROL", "HBCU", "LOCALE"],
    "enrollment": ["UNITID", "EFALEVEL", "LINE", "SECTION", "EFTOTLT", "EFTOTLM", "EFTOTLW"],
    "completions": ["UNITID", "CIPCODE", "MAJORNUM", "AWLEVEL", "CTOTALT"],
    "admissions": ["UNITID", "APPLCN", "ADMSSN", "ENRLT", "SATVR25", "SATMT25", "ACTCM25"],
    "financial_aid": ["UNITID", "UAGRNTP", "UAGRNTA", "NPT412"],
    "finance": ["UNITID", "F1B01", "F1B25", "F1C011", "F1D01"],
    "graduation_rates": ["UNITID", "GRTYPE", "CHRTSTAT", "SECTION", "COHORT", "LINE", "GRTOTLT"],
}


def _write_bronze(root, duplicate_institution=False):
    for component, headers in HEADERS.items():
        path = root / component / "2023" / f"{file_stem(component, 2023)}.csv"
        path.parent.mkdir(parents=True, exist_ok=True)
        rows = [[1] + [1] * (len(headers) - 1)]
        if duplicate_institution and component == "directory":
            rows.append(rows[0])
        with path.open("w", newline="") as handle:
            writer = csv.writer(handle)
            writer.writerow(headers)
            writer.writerows(rows)


def test_build_creates_all_tables(tmp_path):
    bronze = tmp_path / "bronze"
    _write_bronze(bronze)
    counts = build(2023, bronze_dir=bronze, db_path=tmp_path / "silver.duckdb")
    assert set(counts) == set(TABLES)
    assert all(rows == 1 for rows in counts.values())
    con = duckdb.connect(str(tmp_path / "silver.duckdb"), read_only=True)
    assert con.execute("SELECT year FROM institution").fetchone()[0] == 2023


def test_duplicate_grain_fails(tmp_path):
    bronze = tmp_path / "bronze"
    _write_bronze(bronze, duplicate_institution=True)
    with pytest.raises(AssertionError, match="duplicate grain"):
        build(2023, bronze_dir=bronze, db_path=tmp_path / "silver.duckdb")
