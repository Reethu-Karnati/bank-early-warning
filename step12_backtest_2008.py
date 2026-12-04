import duckdb

con = duckdb.connect()   # temporary in-memory database for this test

query = """
WITH bank AS (
    SELECT CERT, REPDTE, DEP, ASSET,
           MAX(DEP) OVER (PARTITION BY CERT ORDER BY REPDTE
                          ROWS BETWEEN UNBOUNDED PRECEDING AND CURRENT ROW) AS peak_dep,
           FIRST_VALUE(DEP) OVER (PARTITION BY CERT ORDER BY REPDTE) AS first_dep
    FROM read_csv_auto('all_banks_2005_2011.csv')
)
SELECT CERT,
       ROUND(ASSET / 1e6, 1)                 AS assets_billions,
       ROUND(peak_dep / NULLIF(first_dep, 0), 2)  AS growth_x,
       ROUND((DEP / NULLIF(peak_dep, 0) - 1) * 100, 1) AS below_peak_pct
FROM bank
WHERE REPDTE = 20080630
  AND ASSET >= 10000000
"""

df = con.execute(query).fetchdf()
flagged = df[(df["growth_x"] > 2) & (df["below_peak_pct"] < -10)]

print("Banks over $10B on 2008-06-30:", len(df))
print("Flagged by combined rule:", len(flagged))
print(flagged.sort_values("assets_billions", ascending=False).to_string(index=False))