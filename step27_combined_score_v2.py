import duckdb
import pandas as pd

con = duckdb.connect()

def run(fin_csv, mergers_csv, check_date, outcomes_csv=None, cutoff=None):
    query = f"""
    WITH fin AS (SELECT * FROM read_csv_auto('{fin_csv}')),
    bank AS (
        SELECT *,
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
        SELECT m.ACQ_CERT AS CERT, SUM(s.start_dep) AS absorbed_start_dep
        FROM read_csv_auto('{mergers_csv}') m
        JOIN start_dep s ON s.CERT = m.OUT_CERT
        GROUP BY m.ACQ_CERT
    )
    SELECT b.CERT,
           ROUND(b.ASSET / 1e6, 1) AS assets_billions,
           b.first_dep,
           ROUND(b.peak_dep / (b.first_dep + COALESCE(a.absorbed_start_dep, 0)), 2) AS growth_v3,
           ROUND((b.DEP / b.peak_dep - 1) * 100, 1) AS below_peak_pct,
           ROUND((b.NCLNLS + b.ORE) / NULLIF(b.RBCT1J + b.LNATRES, 0) * 100, 1) AS texas_ratio
    FROM bank b
    LEFT JOIN absorbed a ON a.CERT = b.CERT
    WHERE b.REPDTE = {check_date}
      AND b.ASSET >= 10000000
    """
    df = con.execute(query).fetchdf()

    df["deposit_signal"] = (df["first_dep"] >= 1000000) & (df["growth_v3"] > 2) & (df["below_peak_pct"] < -10)
    df["capital_signal"] = df["texas_ratio"] > 50
    df["flagged"] = df["deposit_signal"] | df["capital_signal"]

    if outcomes_csv:
        fails = pd.read_csv(outcomes_csv)
        fails["FAILDATE"] = pd.to_datetime(fails["FAILDATE"], format="%m/%d/%Y")
        df = df[~df["CERT"].isin(fails[fails["FAILDATE"] <= cutoff]["CERT"])]
        df["outcome"] = df["CERT"].map(fails[fails["FAILDATE"] > cutoff].set_index("CERT")["RESTYPE"]).fillna("-")

    print(f"\n=== {check_date}: {len(df)} large banks ===")
    print("Deposit signal:", df["deposit_signal"].sum(),
          "| Capital signal (Texas > 50%):", df["capital_signal"].sum(),
          "| Either:", df["flagged"].sum())
    cols = ["CERT", "assets_billions", "growth_v3", "below_peak_pct", "texas_ratio",
            "deposit_signal", "capital_signal"] + (["outcome"] if outcomes_csv else [])
    print(df[df["flagged"]].sort_values("assets_billions", ascending=False)[cols].to_string(index=False))

run("all_banks_2020_2023.csv", "mergers_2020_2022.csv", 20221231)
run("all_banks_2005_2011.csv", "mergers_2005_2008.csv", 20080630,
    outcomes_csv="failures_2008_2011.csv", cutoff="2008-07-31")