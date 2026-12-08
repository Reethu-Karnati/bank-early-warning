import requests

banks = {4063: "MidFirst Bank", 57833: "Beal Bank USA", 24735: "Silicon Valley Bank"}
fields = "CERT,NCLNLS,NCGTYPAR,IDNCGTPR,ORE,RBCT1J,LNATRES"

for cert, name in banks.items():
    r = requests.get("https://api.fdic.gov/banks/financials",
                     params={"filters": f"CERT:{cert} AND REPDTE:20221231", "fields": fields}).json()
    d = r["data"][0]["data"]
    cushion = d["RBCT1J"] + d["LNATRES"]
    texas = (d["NCLNLS"] + d["ORE"]) / cushion * 100
    texas_adj = (d["NCLNLS"] - d["NCGTYPAR"] + d["ORE"]) / cushion * 100
    print(f"{name:22} | guaranteed share of bad loans: {d['IDNCGTPR']:5.1f}% "
          f"| Texas ratio: {texas:6.1f}% -> adjusted: {texas_adj:6.1f}%")