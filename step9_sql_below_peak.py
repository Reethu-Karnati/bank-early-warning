import duckdb

con = duckdb.connect("banks.duckdb")

result = con.execute("""
    WITH with_peak AS (
        SELECT
            CERT,
            REPDTE,
            DEP,
            MAX(DEP) OVER (
                PARTITION BY CERT
                ORDER BY REPDTE
                ROWS BETWEEN UNBOUNDED PRECEDING AND CURRENT ROW
            ) AS peak_dep
        FROM raw_financials
    )
    SELECT
        CERT,
        ROUND((DEP / peak_dep - 1) * 100, 1) AS below_peak_pct
    FROM with_peak
    WHERE REPDTE = 20221231
      AND CERT IN (24735, 57053, 628)
""").fetchdf()
print(result)

count = con.execute("""
    WITH with_peak AS (
        SELECT CERT, REPDTE, DEP,
               MAX(DEP) OVER (PARTITION BY CERT ORDER BY REPDTE
                              ROWS BETWEEN UNBOUNDED PRECEDING AND CURRENT ROW) AS peak_dep
        FROM raw_financials
    )
    SELECT COUNT(*) FROM with_peak
    WHERE REPDTE = 20221231 AND (DEP / peak_dep - 1) * 100 < -10
""").fetchone()[0]
print("Banks more than 10% below peak:", count)