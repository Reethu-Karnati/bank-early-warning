import requests
import pandas as pd

# Bad-loan ratio for every bank, June 30, 2008
payload = requests.get("https://api.fdic.gov/banks/financials",
                       params={"filters": "REPDTE:20080630",
                               "fields": "CERT,ASSET,NCLNLSR", "limit": 10000}).json()
banks = pd.DataFrame([item["data"] for item in payload["data"]])

# Failures and rescues, with real dates
fails = pd.read_csv("failures_2008_2011.csv")
fails["FAILDATE"] = pd.to_datetime(fails["FAILDATE"], format="%m/%d/%Y")

cutoff = "2008-07-31"
too_early = fails[fails["FAILDATE"] <= cutoff]["CERT"]   # failed before the report was available
later = fails[fails["FAILDATE"] > cutoff]["CERT"]

banks = banks[~banks["CERT"].isin(too_early)]             # leave them out of the test
banks["bad_outcome"] = banks["CERT"].isin(later)

def score(group, label):
    total_bad = group["bad_outcome"].sum()
    base = group["bad_outcome"].mean() * 100
    print(f"\n=== {label}: {len(group)} banks, {total_bad} failed or rescued (base rate {base:.1f}%) ===")
    for t in [3, 5, 7]:
        flagged = group[group["NCLNLSR"] > t]
        hits = flagged["bad_outcome"].sum()
        precision = hits / len(flagged) * 100 if len(flagged) else 0
        recall = hits / total_bad * 100 if total_bad else 0
        lift = precision / base if base else 0
        print(f"Bad loans > {t}%: flagged {len(flagged):4} | precision {precision:5.1f}% "
              f"| recall {recall:5.1f}% | lift {lift:4.1f}x")

score(banks[banks["ASSET"] >= 10000000], "Large banks (over $10B)")
score(banks, "All banks")
