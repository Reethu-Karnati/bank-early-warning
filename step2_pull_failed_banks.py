import time
import requests
import pandas as pd

url = "https://api.fdic.gov/banks/financials"
banks = banks = {24735: "Silicon Valley Bank", 57053: "Signature Bank", 59017: "First Republic Bank", 628: "JPMorgan Chase"}
all_rows = []
for cert, name in banks.items():
    params = {
        "filters": f"CERT:{cert} AND REPDTE:[20200101 TO 20230331]",
        "fields": "CERT,REPDTE,ASSET,DEP,NETINC,ROA,ROE",
        "sort_by": "REPDTE",
        "sort_order": "DESC",
        "limit": 20,       
    }
    resp = requests.get(url, params=params)
    rows = [item["data"] for item in resp.json()["data"]]
    for r in rows:
        r["BANK_NAME"] = name
    all_rows.extend(rows)
    print(f"{name}: {len(rows)} quarters")
    time.sleep(1)   # be polite to the API

df = pd.DataFrame(all_rows)
df.to_csv("failed_banks_financials.csv", index=False)
print(df[["BANK_NAME", "REPDTE", "DEP"]].head(36))