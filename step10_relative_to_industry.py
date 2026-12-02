import duckdb

con = duckdb.connect("banks.duckdb")

query = """
WITH bank AS (
    SELECT CERT, REPDTE, DEP,
           MAX(DEP) OVER (PARTITION BY CERT ORDER BY REPDTE
                          ROWS BETWEEN UNBOUNDED PRECEDING AND CURRENT ROW) AS peak_dep
    FROM raw_financials
),
industry AS (
    SELECT REPDTE, SUM(DEP) AS ind_dep
    FROM raw_financials
    GROUP BY REPDTE
),
industry_peak AS (
    SELECT REPDTE, ind_dep,
           MAX(ind_dep) OVER (ORDER BY REPDTE
                              ROWS BETWEEN UNBOUNDED PRECEDING AND CURRENT ROW) AS ind_peak
    FROM industry
)
SELECT
    b.CERT,
    ROUND((b.DEP / b.peak_dep - 1) * 100, 1)        AS bank_below_peak,
    ROUND((i.ind_dep / i.ind_peak - 1) * 100, 1)    AS industry_below_peak,
    ROUND(((b.DEP / b.peak_dep) - (i.ind_dep / i.ind_peak)) * 100, 1) AS worse_than_industry
FROM bank b
JOIN industry_peak i ON b.REPDTE = i.REPDTE
WHERE b.REPDTE = 20221231
"""

df = con.execute(query).fetchdf()

print(df[df["CERT"].isin([24735, 57053, 628])])
for gap in [-5, -8, -10]:
    print(f"Banks more than {abs(gap)} points worse than industry:", (df["worse_than_industry"] < gap).sum())