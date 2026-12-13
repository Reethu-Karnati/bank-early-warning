import time
import requests
import pandas as pd

# Which banks do we need names for? Every bank over $10B in any quarter of the raw data.
# (ASSET is in thousands, so 10,000,000 = $10B)
fin = pd.read_csv("all_banks_2020_2023.csv")
certs = sorted(fin.loc[fin["ASSET"] >= 10000000, "CERT"].unique().tolist())
print("Large banks needing names:", len(certs))

rows = []
for i in range(0, len(certs), 50):                     # 50 banks per API call
    batch = certs[i:i + 50]
    f = " OR ".join(f"CERT:{c}" for c in batch)
    payload = requests.get("https://api.fdic.gov/banks/institutions",
                           params={"filters": f, "fields": "CERT,NAME,CITY,STALP",
                                   "limit": 100}).json()
    rows.extend(item["data"] for item in payload["data"])
    time.sleep(0.5)

df = pd.DataFrame(rows)
print("Names received:", len(df))
df.to_csv("institutions_large.csv", index=False)
print(df.head().to_string(index=False))

# Data check: which banks did the API not return a name for?
missing = sorted(set(certs) - set(df["CERT"]))
print("Banks with no name returned:", missing)