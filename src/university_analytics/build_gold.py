"""Build the gold layer: BI marts with peer medians.

Reads silver tables and writes gold marts into the same DuckDB file:
- institution_profile: one row per institution with headline measures
  (enrollment, admissions funnel rates, awards, aid/net price, finance
  per enrolled student) plus peer-group medians. Peer group is sector +
  level + control from the IPEDS directory.
- completions_by_program: awards by institution and CIP code.

Every mart answers a leadership question: how do we compare with peers
like us? Medians are computed within the peer group, never hand-entered.

Usage: python -m university_analytics.build_gold
"""

from __future__ import annotations

from pathlib import Path

import duckdb

from university_analytics.build_silver import SILVER_DB

PROFILE_SQL = """
CREATE OR REPLACE TABLE gold_institution_profile AS
WITH enrolled AS (
    SELECT UNITID, total AS enrollment_total
    FROM enrollment
    WHERE level_code = 1 AND line = 29 AND section = 3
),
awards AS (
    SELECT UNITID, sum(total_awards) AS awards_total
    FROM completions
    WHERE major_number = 1
    GROUP BY UNITID
),
base AS (
    SELECT
        i.year, i.UNITID, i.institution_name, i.city, i.state,
        i.sector, i.level, i.control, i.hbcu,
        e.enrollment_total,
        a.applicants, a.admissions, a.enrolled,
        CASE WHEN a.applicants > 0
             THEN round(100.0 * a.admissions / a.applicants, 1) END AS admit_rate_pct,
        CASE WHEN a.admissions > 0
             THEN round(100.0 * a.enrolled / a.admissions, 1) END AS yield_rate_pct,
        w.awards_total,
        f.grant_aid_pct, f.avg_grant_aid, f.net_price_0_30k,
        fin.tuition_revenue, fin.total_revenue, fin.instruction_expense,
        CASE WHEN e.enrollment_total > 0
             THEN round(fin.total_revenue / e.enrollment_total) END
             AS revenue_per_student,
        CASE WHEN e.enrollment_total > 0
             THEN round(fin.instruction_expense / e.enrollment_total) END
             AS instruction_per_student
    FROM institution i
    LEFT JOIN enrolled e USING (UNITID)
    LEFT JOIN admissions a USING (UNITID)
    LEFT JOIN awards w USING (UNITID)
    LEFT JOIN financial_aid f USING (UNITID)
    LEFT JOIN finance fin USING (UNITID)
)
SELECT *,
    median(enrollment_total) OVER peer AS peer_median_enrollment,
    median(admit_rate_pct) OVER peer AS peer_median_admit_rate_pct,
    median(net_price_0_30k) OVER peer AS peer_median_net_price_0_30k,
    median(revenue_per_student) OVER peer AS peer_median_revenue_per_student,
    count(*) OVER peer AS peer_group_size
FROM base
WINDOW peer AS (PARTITION BY sector, level, control)
"""

COMPLETIONS_SQL = """
CREATE OR REPLACE TABLE gold_completions_by_program AS
SELECT c.year, c.UNITID, i.institution_name, c.cip_code, c.award_level,
       sum(c.total_awards) AS awards
FROM completions c
JOIN institution i USING (UNITID)
WHERE c.major_number = 1
GROUP BY ALL
"""


def build(db_path: Path | None = None) -> dict:
    con = duckdb.connect(str(db_path or SILVER_DB))
    con.execute(PROFILE_SQL)
    con.execute(COMPLETIONS_SQL)
    counts = {
        table: con.execute(f"SELECT count(*) FROM {table}").fetchone()[0]
        for table in ("gold_institution_profile", "gold_completions_by_program")
    }
    institutions = con.execute("SELECT count(*) FROM institution").fetchone()[0]
    if counts["gold_institution_profile"] != institutions:
        raise AssertionError("gold profile grain broken: not one row per institution")
    con.close()
    return counts


def main() -> None:
    for table, rows in build().items():
        print(f"{table}: {rows} rows")


if __name__ == "__main__":
    main()
