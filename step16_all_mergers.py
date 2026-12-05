import sys
import requests
import pandas as pd

# Usage: python step16_all_mergers.py 2005-01-01 2008-06-30
start_date, end_date = sys.argv[1], sys.argv[2]

params = {
    "filters": f"(CHANGECODE:221 OR CHANGECODE:223) AND EFFDATE:[{start_date} TO {end_date}]",
    "fields": "ACQ_CERT,OUT_CERT,OUT_INSTNAME,EFFDATE",
    "limit": 10000,
}
payload = requests.get("https://api.fdic.gov/banks/history", params=params).json()
df = pd.DataFrame([item["data"] for item in payload["data"]])

out = f"mergers_{start_date[:4]}_{end_date[:4]}.csv"
print("API total:", payload["meta"]["total"], "| received:", len(df))
df.to_csv(out, index=False)
print("Saved to", out)