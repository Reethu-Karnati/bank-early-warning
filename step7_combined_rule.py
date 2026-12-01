import pandas as pd

df = pd.read_csv("all_banks_2020_2023.csv")
df = df.sort_values(["CERT", "REPDTE"])

df["PEAK_DEP"] = df.groupby("CERT")["DEP"].cummax()
df["BELOW_PEAK_PCT"] = (df["DEP"] / df["PEAK_DEP"] - 1) * 100

# Boom growth: peak deposits vs the bank's first quarter in our data
df["FIRST_DEP"] = df.groupby("CERT")["DEP"].transform("first")
df["GROWTH_X"] = df["PEAK_DEP"] / df["FIRST_DEP"]

q4 = df[df["REPDTE"] == 20221231].copy()

deep_fall = q4["BELOW_PEAK_PCT"] < -10
boom = q4["GROWTH_X"] > 2
both = q4[deep_fall & boom]

print("Deep fall only:", deep_fall.sum())
print("Boom only:", boom.sum())
print("BOTH signals:", len(both))
print(both[["CERT", "ASSET", "GROWTH_X", "BELOW_PEAK_PCT"]]
      .sort_values("ASSET", ascending=False).round(1).head(15).to_string(index=False))


import time
import requests

names = []
for cert in both["CERT"]:
    r = requests.get("https://api.fdic.gov/banks/institutions",
                     params={"filters": f"CERT:{cert}", "fields": "CERT,NAME,CITY,STALP,ACTIVE"})
    names.extend(item["data"] for item in r.json()["data"])
    time.sleep(0.5)

watchlist = both.merge(pd.DataFrame(names), on="CERT", how="left")
watchlist = watchlist.sort_values("ASSET", ascending=False)
watchlist.to_csv("watchlist_dec2022.csv", index=False)
print(watchlist[["CERT", "NAME", "CITY", "STALP", "ACTIVE", "GROWTH_X", "BELOW_PEAK_PCT"]]
      .round(1).head(15).to_string(index=False))