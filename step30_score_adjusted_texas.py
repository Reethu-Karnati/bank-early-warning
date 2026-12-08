import pandas as pd

banks = pd.read_csv("all_banks_2005_2011.csv")
banks = banks[banks["REPDTE"] == 20080630].copy()

print("Banks missing NCGTYPAR (treated as 0 guaranteed):", banks["NCGTYPAR"].isna().sum())
guaranteed = banks["NCGTYPAR"].fillna(0)

cushion = (banks["RBCT1J"] + banks["LNATRES"]).where(lambda c: c > 0)
banks["TEXAS"] = (banks["NCLNLS"] + banks["ORE"]) / cushion * 100
banks["TEXAS_ADJ"] = (banks["NCLNLS"] - guaranteed + banks["ORE"]) / cushion * 100

fails = pd.read_csv("failures_2008_2011.csv")
fails["FAILDATE"] = pd.to_datetime(fails["FAILDATE"], format="%m/%d/%Y")
cutoff = "2008-07-31"
banks = banks[~banks["CERT"].isin(fails[fails["FAILDATE"] <= cutoff]["CERT"])]
banks["bad_outcome"] = banks["CERT"].isin(fails[fails["FAILDATE"] > cutoff]["CERT"])

def score(group, label):
    total_bad = group["bad_outcome"].sum()
    base = group["bad_outcome"].mean() * 100
    print(f"\n=== {label}: {len(group)} banks, {total_bad} failed or rescued (base rate {base:.1f}%) ===")
    for col, name in [("TEXAS", "Texas > 50%"), ("TEXAS_ADJ", "Adjusted Texas > 50%")]:
        flagged = group[group[col] > 50]
        hits = flagged["bad_outcome"].sum()
        precision = hits / len(flagged) * 100 if len(flagged) else 0
        recall = hits / total_bad * 100 if total_bad else 0
        print(f"{name:22} flagged {len(flagged):4} | precision {precision:5.1f}% "
              f"| recall {recall:5.1f}% | lift {precision / base:4.1f}x")

score(banks[banks["ASSET"] >= 10000000], "Large banks (over $10B)")
score(banks, "All banks")