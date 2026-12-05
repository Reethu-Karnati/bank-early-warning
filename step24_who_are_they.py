import requests

for cert in [4063, 57833]:
    inst = requests.get("https://api.fdic.gov/banks/institutions",
                        params={"filters": f"CERT:{cert}",
                                "fields": "NAME,CITY,STALP,ACTIVE,ASSET"}).json()
    print(cert, "|", inst["data"][0]["data"] if inst["data"] else "not found")