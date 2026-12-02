import duckdb

con = duckdb.connect("banks.duckdb")

query = """
WITH bank AS (
    SELECT CERT, REPDTE, DEP, ASSET,
           MAX(DEP) OVER (PARTITION BY CERT ORDER BY REPDTE
                          ROWS BETWEEN UNBOUNDED PRECEDING AND CURRENT ROW) AS peak_dep,
           FIRST_VALUE(DEP) OVER (PARTITION BY CERT ORDER BY REPDTE) AS first_dep
    FROM raw_financials
)
SELECT CERT,
       ROUND(ASSET / 1e6, 1)                   AS assets_billions,
       ROUND(peak_dep / first_dep, 1)          AS growth_x,
       ROUND((DEP / peak_dep - 1) * 100, 1)    AS below_peak_pct
FROM bank
WHERE REPDTE = 20221231
  AND ASSET >= 10000000          -- $10B (ASSET is in thousands)
"""

df = con.execute(query).fetchdf()
flagged = df[(df["growth_x"] > 2) & (df["below_peak_pct"] < -10)]

print("Banks over $10B:", len(df))
print("Flagged by combined rule:", len(flagged))
print(flagged.sort_values("assets_billions", ascending=False).to_string(index=False))