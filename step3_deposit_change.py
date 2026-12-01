import pandas as pd

df = pd.read_csv("failed_banks_financials.csv")

# Oldest quarter first, within each bank
df = df.sort_values(["BANK_NAME", "REPDTE"])

# % change in deposits vs the previous quarter
df["DEP_CHANGE_PCT"] = df.groupby("BANK_NAME")["DEP"].pct_change() * 100

# Flag quarters where deposits fell more than 5%
df["WARNING"] = df["DEP_CHANGE_PCT"] < -5
# Highest deposits so far, and how far below that peak each quarter is
df["PEAK_DEP"] = df.groupby("BANK_NAME")["DEP"].cummax()
df["BELOW_PEAK_PCT"] = (df["DEP"] / df["PEAK_DEP"] - 1) * 100

print(df[["BANK_NAME", "REPDTE", "DEP_CHANGE_PCT", "BELOW_PEAK_PCT"]].round(1).to_string(index=False))