import requests

fields = "CERT,REPDTE,NCLNLSR,NCLNLS,ORE,RBCT1J,LNATRES,EQ"
payload = requests.get("https://api.fdic.gov/banks/financials",
                       params={"filters": "CERT:57833 AND REPDTE:20221231",
                               "fields": fields}).json()

record = payload["data"][0]["data"] if payload["data"] else {}
for name in fields.split(","):
    print(f"{name:10} -> {record.get(name, 'NOT RETURNED')}")