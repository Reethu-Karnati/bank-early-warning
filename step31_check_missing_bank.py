import requests
import pandas as pd

cert = 58339
base = "https://api.fdic.gov/banks"

# 1. Does the institutions endpoint know this bank at all?
inst = requests.get(f"{base}/institutions", params={"filters": f"CERT:{cert}"}).json()
print("Institutions records:", inst["meta"]["total"])
if inst["data"]:
    d = inst["data"][0]["data"]
    print({k: d.get(k) for k in ["NAME", "CITY", "STALP", "ACTIVE", "ENDEFYMD"]})

# 2. What do its quarterly reports look like in our data?
fin = pd.read_csv("all_banks_2020_2023.csv")
print("\nQuarters in our data:")
print(fin[fin["CERT"] == cert][["REPDTE", "ASSET", "DEP"]].to_string(index=False))

# 3. Any structural events (mergers, name changes, closures)?
hist = requests.get(f"{base}/history", params={"filters": f"CERT:{cert}",
                    "fields": "EFFDATE,CHANGECODE_DESC,INSTNAME", "limit": 20}).json()
print("\nHistory events:", hist["meta"]["total"])
for item in hist["data"]:
    h = item["data"]
    print(h.get("EFFDATE"), "|", h.get("CHANGECODE_DESC"), "|", h.get("INSTNAME"))