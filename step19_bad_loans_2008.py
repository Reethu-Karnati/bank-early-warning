import requests
import pandas as pd

params = {
    "filters": "REPDTE:20080630",
    "fields": "CERT,ASSET,NCLNLSR",
    "limit": 10000,
}
payload = requests.get("https://api.fdic.gov/banks/financials", params=params).json()
df = pd.DataFrame([item["data"] for item in payload["data"]])

print("API total:", payload["meta"]["total"], "| received:", len(df))
print("Banks with a bad-loan ratio:", df["NCLNLSR"].notna().sum())
print("\nBad-loan ratio (%) across all banks:")
print(df["NCLNLSR"].describe().round(2))

large = df[df["ASSET"] >= 10000000].sort_values("NCLNLSR", ascending=False)
print("\nLarge banks (over $10B) with the highest bad-loan ratio:")
print(large.head(10).to_string(index=False))