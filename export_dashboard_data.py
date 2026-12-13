import os
import duckdb

os.makedirs("dashboard_data", exist_ok=True)
con = duckdb.connect("banks.duckdb", read_only=True)

con.execute("""
    COPY (
        SELECT report_date, cert, bank_name, city, state,
               total_assets_usd, growth_adjusted_x, below_peak_pct, texas_ratio_pct,
               deposit_signal, capital_signal, risk_flag
        FROM bank_risk_score
        WHERE is_large_bank
    ) TO 'dashboard_data/bank_risk_score_large.parquet' (FORMAT PARQUET)
""")

rows = con.execute(
    "SELECT COUNT(*) FROM 'dashboard_data/bank_risk_score_large.parquet'"
).fetchone()[0]
size_kb = os.path.getsize("dashboard_data/bank_risk_score_large.parquet") / 1024
print(f"Exported {rows} rows ({size_kb:.0f} KB) to dashboard_data/bank_risk_score_large.parquet")
con.close()