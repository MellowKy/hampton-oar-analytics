import duckdb

from university_analytics.build_gold import build


def _seed(path):
    con = duckdb.connect(str(path))
    con.execute(
        "CREATE TABLE institution (year INT, UNITID INT, institution_name VARCHAR, "
        "city VARCHAR, state VARCHAR, sector INT, level INT, control INT, hbcu INT)"
    )
    con.execute("INSERT INTO institution VALUES (2023,1,'A','X','VA',1,1,1,2),"
                "(2023,2,'B','Y','VA',1,1,1,2)")
    con.execute("CREATE TABLE enrollment (UNITID INT, level_code INT, line INT, "
                "section INT, total INT)")
    con.execute("INSERT INTO enrollment VALUES (1,1,29,3,1000),(2,1,29,3,3000)")
    con.execute("CREATE TABLE admissions (UNITID INT, applicants INT, admissions INT, "
                "enrolled INT)")
    con.execute("INSERT INTO admissions VALUES (1,100,50,25),(2,200,100,40)")
    con.execute("CREATE TABLE completions (year INT, UNITID INT, cip_code VARCHAR, "
                "major_number INT, award_level INT, total_awards INT)")
    con.execute("INSERT INTO completions VALUES (2023,1,'52',1,5,120)")
    con.execute("CREATE TABLE financial_aid (UNITID INT, grant_aid_pct INT, "
                "avg_grant_aid INT, net_price_0_30k INT)")
    con.execute("INSERT INTO financial_aid VALUES (1,80,5000,9000)")
    con.execute("CREATE TABLE finance (UNITID INT, tuition_revenue BIGINT, "
                "total_revenue BIGINT, instruction_expense BIGINT)")
    con.execute("INSERT INTO finance VALUES (1,1000000,2000000,500000)")
    con.close()


def test_gold_profile_rates_and_peer_median(tmp_path):
    db = tmp_path / "silver.duckdb"
    _seed(db)
    counts = build(db)
    assert counts["gold_institution_profile"] == 2
    con = duckdb.connect(str(db), read_only=True)
    row = con.execute(
        "SELECT admit_rate_pct, yield_rate_pct, peer_median_enrollment, "
        "revenue_per_student FROM gold_institution_profile WHERE UNITID = 1"
    ).fetchone()
    assert row == (50.0, 50.0, 2000.0, 2000)
