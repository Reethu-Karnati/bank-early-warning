import time
import requests
import pandas as pd

url = "https://api.fdic.gov/banks/financials"
quarters = ["20200331", "20200630", "20200930", "20201231",
            "20210331", "20210630", "20210930", "20211231",
            "20220331", "20220630", "20220930", "20221231",
            "20230331"]

all_rows = []
for q in quarters:
    params = {"filters": f"REPDTE:{q}", "fields": "CERT,REPDTE,ASSET,DEP", "limit": 10000}
    payload = requests.get(url, params=params).json()
    rows = [item["data"] for item in payload["data"]]
    print(q, "API total:", payload["meta"]["total"], "| received:", len(rows))
    all_rows.extend(rows)
    time.sleep(1)

df = pd.DataFrame(all_rows)
df.to_csv("all_banks_2020_2023.csv", index=False)
print("Total rows saved:", len(df))