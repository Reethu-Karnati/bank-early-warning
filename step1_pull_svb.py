import requests
import pandas as pd

url = "https://api.fdic.gov/banks/financials"
params = {
    "filters": "CERT:24735",
    "fields": "CERT,REPDTE,ASSET,DEP,NETINC,ROA,ROE",
    "sort_by": "REPDTE",
    "sort_order": "DESC",
    "limit": 10,
}

resp = requests.get(url, params=params)
rows = [item["data"] for item in resp.json()["data"]]
df = pd.DataFrame(rows)
print(df)
df.to_csv("svb_financials.csv", index=False)