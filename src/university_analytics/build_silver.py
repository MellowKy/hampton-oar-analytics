"""Build the silver layer: conformed, typed tables in DuckDB.

Reads bronze CSVs untouched and writes data/silver/university_analytics.duckdb
with one table per component at a documented grain, keyed by UNITID and
year. Imputation-flag columns (X-prefixed in IPEDS) are dropped; measure
columns are cast to numbers. Data tests run after the build and fail the
command if a grain or key check breaks.

Usage: python -m university_analytics.build_silver [--year 2023]
"""

from __future__ import annotations

import argparse
from pathlib import Path

import duckdb

from university_analytics.pull_ipeds import ROOT, file_stem

SILVER_DB = ROOT / "data" / "silver" / "university_analytics.duckdb"

# table -> (component, select expressions, grain keys)
TABLES = {
    "institution": (
        "directory",
        ("UNITID, INSTNM AS institution_name, CITY AS city, STABBR AS state, "
        "SECTOR AS sector, ICLEVEL AS level, CONTROL AS control, "
        "HBCU AS hbcu, LOCALE AS locale"),
        ["UNITID"],
    ),
    "enrollment": (
        "enrollment",
        ("UNITID, EFALEVEL AS level_code, LINE AS line, SECTION AS section, "
        "EFTOTLT AS total, EFTOTLM AS men, EFTOTLW AS women"),
        ["UNITID", "level_code", "line", "section"],
    ),
    "completions": (
        "completions",
        ("UNITID, CIPCODE AS cip_code, MAJORNUM AS major_number, "
        "AWLEVEL AS award_level, CTOTALT AS total_awards"),
        ["UNITID", "cip_code", "major_number", "award_level"],
    ),
    "admissions": (
        "admissions",
        ("UNITID, APPLCN AS applicants, ADMSSN AS admissions, ENRLT AS enrolled, "
        "SATVR25 AS sat_reading_25, SATMT25 AS sat_math_25, ACTCM25 AS act_25"),
        ["UNITID"],
    ),
    "financial_aid": (
        "financial_aid",
        ("UNITID, UAGRNTP AS grant_aid_pct, UAGRNTA AS avg_grant_aid, "
        "NPT412 AS net_price_0_30k"),
        ["UNITID"],
    ),
    "finance": (
        "finance",
        ("UNITID, F1B01 AS tuition_revenue, F1B25 AS total_revenue, "
        "F1C011 AS instruction_expense, F1D01 AS total_assets"),
        ["UNITID"],
    ),
    "graduation_rates": (
        "graduation_rates",
        ("UNITID, GRTYPE AS cohort_type, CHRTSTAT AS cohort_status, "
        "SECTION AS section, COHORT AS cohort, LINE AS line, GRTOTLT AS total"),
        ["UNITID", "cohort_type", "cohort_status", "section", "cohort", "line"],
    ),
}


def build(year: int, bronze_dir: Path | None = None, db_path: Path | None = None) -> dict:
    bronze_dir = bronze_dir or ROOT / "data" / "bronze"
    db_path = db_path or SILVER_DB
    db_path.parent.mkdir(parents=True, exist_ok=True)
    con = duckdb.connect(str(db_path))
    counts = {}
    for table, (component, select, _grain) in TABLES.items():
        csv_path = bronze_dir / component / str(year) / f"{file_stem(component, year)}.csv"
        if not csv_path.exists():
            raise FileNotFoundError(f"bronze missing: {csv_path} (run pull_ipeds first)")
        con.execute(
            f"CREATE OR REPLACE TABLE {table} AS "
            f"SELECT {year} AS year, {select} "
            f"FROM read_csv_auto('{csv_path}', header=true)"
        )
        counts[table] = con.execute(f"SELECT count(*) FROM {table}").fetchone()[0]
    _run_tests(con)
    con.close()
    return counts


def _run_tests(con: duckdb.DuckDBPyConnection) -> None:
    for table, (_component, _select, grain) in TABLES.items():
        keys = ", ".join(grain)
        dupes = con.execute(
            f"SELECT count(*) FROM (SELECT {keys} FROM {table} "
            f"GROUP BY {keys} HAVING count(*) > 1)"
        ).fetchone()[0]
        if dupes:
            raise AssertionError(f"{table}: {dupes} duplicate grain keys")
        null_keys = con.execute(
            f"SELECT count(*) FROM {table} WHERE UNITID IS NULL"
        ).fetchone()[0]
        if null_keys:
            raise AssertionError(f"{table}: {null_keys} rows with null UNITID")
    orphans = con.execute(
        "SELECT count(*) FROM admissions a "
        "LEFT JOIN institution i USING (UNITID) WHERE i.UNITID IS NULL"
    ).fetchone()[0]
    if orphans:
        raise AssertionError(f"admissions: {orphans} UNITIDs missing from institution")


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--year", type=int, default=2023)
    args = parser.parse_args()
    for table, rows in build(args.year).items():
        print(f"{table}: {rows} rows")
    print("data tests: grain, key, and referential checks passed")


if __name__ == "__main__":
    main()
