import sys
import time
import requests
import pandas as pd

# Usage: python ingest_fdic.py 2005 2011
start_year, end_year = int(sys.argv[1]), int(sys.argv[2])
url = "https://api.fdic.gov/banks/financials"
quarter_ends = ["0331", "0630", "0930", "1231"]

all_rows = []
for year in range(start_year, end_year + 1):
    for qe in quarter_ends:
        q = f"{year}{qe}"
        params = {"filters": f"REPDTE:{q}", "fields": "CERT,REPDTE,ASSET,DEP,NCLNLSR,NCLNLS,NCGTYPAR,ORE,RBCT1J,LNATRES", "limit": 10000}
        payload = requests.get(url, params=params).json()
        rows = [item["data"] for item in payload["data"]]
        print(q, "API total:", payload["meta"]["total"], "| received:", len(rows))
        all_rows.extend(rows)
        time.sleep(1)

df = pd.DataFrame(all_rows)
out = f"all_banks_{start_year}_{end_year}.csv"
df.to_csv(out, index=False)
print("Saved", len(df), "rows to", out)