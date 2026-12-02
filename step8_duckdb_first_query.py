import duckdb

con = duckdb.connect("banks.duckdb")   # creates a database file

# Load the CSV into a real table
con.execute("""
    CREATE OR REPLACE TABLE raw_financials AS
    SELECT * FROM read_csv_auto('all_banks_2020_2023.csv')
""")

# First SQL question: how many banks reported each quarter?
result = con.execute("""
    SELECT REPDTE, COUNT(*) AS banks, ROUND(SUM(DEP) / 1e9, 1) AS total_deposits_trillions
    FROM raw_financials
    GROUP BY REPDTE
    ORDER BY REPDTE
""").fetchdf()

print(result)
