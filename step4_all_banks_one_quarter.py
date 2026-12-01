import requests
import pandas as pd

url = "https://api.fdic.gov/banks/financials"
params = {
    "filters": "REPDTE:20221231",
    "fields": "CERT,REPDTE,ASSET,DEP",
    "limit": 10000,
}

resp = requests.get(url, params=params)
payload = resp.json()
rows = [item["data"] for item in payload["data"]]
df = pd.DataFrame(rows)

print("Total banks reported by API:", payload["meta"]["total"])
print("Rows received:", len(df))
print(df.head())
df.to_csv("all_banks_20221231.csv", index=False)