import duckdb

con = duckdb.connect()

def run(fin_csv, mergers_csv, check_date):
    query = f"""
    WITH fin AS (SELECT * FROM read_csv_auto('{fin_csv}')),
    bank AS (
        SELECT CERT, REPDTE, DEP, ASSET,
               MAX(DEP) OVER (PARTITION BY CERT ORDER BY REPDTE
                              ROWS BETWEEN UNBOUNDED PRECEDING AND CURRENT ROW) AS peak_dep,
               FIRST_VALUE(DEP) OVER (PARTITION BY CERT ORDER BY REPDTE) AS first_dep
        FROM fin
    ),
    start_dep AS (
        SELECT CERT, DEP AS start_dep
        FROM (SELECT CERT, DEP, ROW_NUMBER() OVER (PARTITION BY CERT ORDER BY REPDTE) AS rn FROM fin)
        WHERE rn = 1
    ),
    absorbed AS (
        SELECT m.ACQ_CERT AS CERT, COUNT(*) AS mergers, SUM(s.start_dep) AS absorbed_start_dep
        FROM read_csv_auto('{mergers_csv}') m
        JOIN start_dep s ON s.CERT = m.OUT_CERT
        GROUP BY m.ACQ_CERT
    )
    SELECT b.CERT,
           ROUND(b.ASSET / 1e6, 1) AS assets_billions,
           COALESCE(a.mergers, 0) AS mergers,
           ROUND(b.peak_dep / b.first_dep, 2) AS growth_v2,
           ROUND(b.peak_dep / (b.first_dep + COALESCE(a.absorbed_start_dep, 0)), 2) AS growth_v3,
           ROUND((b.DEP / b.peak_dep - 1) * 100, 1) AS below_peak_pct
    FROM bank b
    LEFT JOIN absorbed a ON a.CERT = b.CERT
    WHERE b.REPDTE = {check_date}
      AND b.ASSET >= 10000000
      AND b.first_dep >= 1000000
      AND b.DEP / b.peak_dep - 1 < -0.10
    ORDER BY b.ASSET DESC
    """
    df = con.execute(query).fetchdf()
    v2 = df[df["growth_v2"] > 2]
    v3 = df[df["growth_v3"] > 2]
    print(f"\n=== Check date {check_date} ===")
    print("Rule v2 flags:", len(v2), "| Rule v3 flags:", len(v3))
    print(v2.to_string(index=False))

run("all_banks_2020_2023.csv", "mergers_2020_2022.csv", 20221231)
run("all_banks_2005_2011.csv", "mergers_2005_2008.csv", 20080630)