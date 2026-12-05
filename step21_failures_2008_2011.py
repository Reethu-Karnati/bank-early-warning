import requests
import pandas as pd

params = {
    "filters": "FAILYR:[2008 TO 2011]",
    "fields": "CERT,NAME,FAILDATE,RESTYPE",
    "limit": 10000,
}
payload = requests.get("https://api.fdic.gov/banks/failures", params=params).json()
df = pd.DataFrame([item["data"] for item in payload["data"]])

print("API total:", payload["meta"]["total"], "| received:", len(df))
print(df["RESTYPE"].value_counts())
df.to_csv("failures_2008_2011.csv", index=False)
print("Saved to failures_2008_2011.csv")
