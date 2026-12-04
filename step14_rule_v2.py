import duckdb

con = duckdb.connect()

def run(csv_file, check_date):
    query = f"""
    WITH bank AS (
        SELECT CERT, REPDTE, DEP, ASSET,
               MAX(DEP) OVER (PARTITION BY CERT ORDER BY REPDTE
                              ROWS BETWEEN UNBOUNDED PRECEDING AND CURRENT ROW) AS peak_dep,
               FIRST_VALUE(DEP) OVER (PARTITION BY CERT ORDER BY REPDTE) AS first_dep
        FROM read_csv_auto('{csv_file}')
    )
    SELECT CERT,
           ROUND(ASSET / 1e6, 1) AS assets_billions,
           ROUND(peak_dep / first_dep, 2) AS growth_x,
           ROUND((DEP / peak_dep - 1) * 100, 1) AS below_peak_pct
    FROM bank
    WHERE REPDTE = {check_date}
      AND ASSET >= 10000000          -- over $10B assets now
      AND first_dep >= 1000000       -- NEW: at least $1B deposits at the start
      AND peak_dep / first_dep > 2
      AND DEP / peak_dep - 1 < -0.10
    ORDER BY ASSET DESC
    """
    df = con.execute(query).fetchdf()
    print(f"\n=== {csv_file} on {check_date}: {len(df)} flagged ===")
    print(df.to_string(index=False))

run("all_banks_2020_2023.csv", 20221231)
run("all_banks_2005_2011.csv", 20080630)
