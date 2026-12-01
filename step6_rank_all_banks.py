import pandas as pd

df = pd.read_csv("all_banks_2020_2023.csv")
df = df.sort_values(["CERT", "REPDTE"])

# Each bank's running peak, and how far below it each quarter is
df["PEAK_DEP"] = df.groupby("CERT")["DEP"].cummax()
df["BELOW_PEAK_PCT"] = (df["DEP"] / df["PEAK_DEP"] - 1) * 100

# Look only at Dec 31, 2022
q4 = df[df["REPDTE"] == 20221231].copy()
print("Banks in Dec 2022:", len(q4))
print("More than 10% below peak:", (q4["BELOW_PEAK_PCT"] < -10).sum())
print("More than 20% below peak:", (q4["BELOW_PEAK_PCT"] < -20).sum())

# Where do our three banks rank? (lower % = fell further than most banks)
q4["RANK_PCT"] = q4["BELOW_PEAK_PCT"].rank(pct=True) * 100
watch = [24735, 57053, 628]   # SVB, Signature, JPMorgan
print(q4[q4["CERT"].isin(watch)][["CERT", "BELOW_PEAK_PCT", "RANK_PCT"]].round(1))