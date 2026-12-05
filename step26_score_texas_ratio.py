import pandas as pd

banks = pd.read_csv("all_banks_2005_2011.csv")
banks = banks[banks["REPDTE"] == 20080630].copy()

# Texas ratio = (bad loans + repossessed property) / (core capital + loss reserves) * 100
cushion = banks["RBCT1J"] + banks["LNATRES"]
banks["TEXAS_RATIO"] = (banks["NCLNLS"] + banks["ORE"]) / cushion.where(cushion > 0) * 100
print("Banks with no Texas ratio (missing or zero cushion):", banks["TEXAS_RATIO"].isna().sum())

fails = pd.read_csv("failures_2008_2011.csv")
fails["FAILDATE"] = pd.to_datetime(fails["FAILDATE"], format="%m/%d/%Y")
cutoff = "2008-07-31"
banks = banks[~banks["CERT"].isin(fails[fails["FAILDATE"] <= cutoff]["CERT"])]
banks["bad_outcome"] = banks["CERT"].isin(fails[fails["FAILDATE"] > cutoff]["CERT"])

def score(group, label):
    total_bad = group["bad_outcome"].sum()
    base = group["bad_outcome"].mean() * 100
    print(f"\n=== {label}: {len(group)} banks, {total_bad} failed or rescued (base rate {base:.1f}%) ===")
    rules = {
        "Bad loans > 5%":     group["NCLNLSR"] > 5,
        "Texas ratio > 50%":  group["TEXAS_RATIO"] > 50,
        "Texas ratio > 75%":  group["TEXAS_RATIO"] > 75,
        "Texas ratio > 100%": group["TEXAS_RATIO"] > 100,
    }
    for name, mask in rules.items():
        flagged = group[mask]
        hits = flagged["bad_outcome"].sum()
        precision = hits / len(flagged) * 100 if len(flagged) else 0
        recall = hits / total_bad * 100 if total_bad else 0
        lift = precision / base if base else 0
        print(f"{name:20} flagged {len(flagged):4} | precision {precision:5.1f}% "
              f"| recall {recall:5.1f}% | lift {lift:4.1f}x")

score(banks[banks["ASSET"] >= 10000000], "Large banks (over $10B)")
score(banks, "All banks")