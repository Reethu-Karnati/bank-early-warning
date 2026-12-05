import requests
import pandas as pd

params = {
    "filters": "ACQ_CERT:1105 AND EFFDATE:[2020-01-01 TO 2022-12-31]",
    "fields": "EFFDATE,CHANGECODE,CHANGECODE_DESC,OUT_CERT,OUT_INSTNAME",
    "sort_by": "EFFDATE",
    "sort_order": "DESC",
    "limit": 50,
}
payload = requests.get("https://api.fdic.gov/banks/history", params=params).json()
df = pd.DataFrame([item["data"] for item in payload["data"]])

print("Events where First Interstate was the acquirer, 2020-2022:", payload["meta"]["total"])
print(df[["EFFDATE", "CHANGECODE", "CHANGECODE_DESC", "OUT_CERT", "OUT_INSTNAME"]].to_string(index=False))