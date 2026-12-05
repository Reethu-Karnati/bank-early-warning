import requests
import pandas as pd

params = {
    "filters": "(CHANGECODE:221 OR CHANGECODE:223) AND EFFDATE:[2020-01-01 TO 2022-12-31]",
    "fields": "ACQ_CERT,OUT_CERT,OUT_INSTNAME,EFFDATE",
    "limit": 10000,
}
payload = requests.get("https://api.fdic.gov/banks/history", params=params).json()
df = pd.DataFrame([item["data"] for item in payload["data"]])

print("API total:", payload["meta"]["total"], "| received:", len(df))
print(df.head(10).to_string(index=False))
df.to_csv("mergers_2020_2022.csv", index=False)