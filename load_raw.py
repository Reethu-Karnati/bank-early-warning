import duckdb

con = duckdb.connect("banks.duckdb")

con.execute("""
    CREATE OR REPLACE TABLE raw_financials AS
    SELECT * FROM read_csv_auto('all_banks_2020_2023.csv')
""")
con.execute("""
    CREATE OR REPLACE TABLE raw_mergers AS
    SELECT * FROM read_csv_auto('mergers_2020_2022.csv')
""")

con.execute("""
    CREATE OR REPLACE TABLE raw_institutions AS
    SELECT * FROM read_csv_auto('institutions_large.csv')
""")

for table in ["raw_financials", "raw_mergers", "raw_institutions"]:
    rows = con.execute(f"SELECT COUNT(*) FROM {table}").fetchone()[0]
    cols = [c[0] for c in con.execute(f"DESCRIBE {table}").fetchall()]
    print(f"{table}: {rows} rows | columns: {', '.join(cols)}")

con.close()