import time
import duckdb
import requests
import pandas as pd

# Which banks do we need names for? Every large bank in the risk score.
con = duckdb.connect("banks.duckdb", read_only=True)
certs = con.execute(
    "select distinct cert from bank_risk_score where is_large_bank order by cert"
).fetchdf()["cert"].tolist()
con.close()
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