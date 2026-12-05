import time
import requests

certs = [31027, 30968, 29730, 4063, 33966, 29776, 32247, 33143, 34968, 623]

for cert in certs:
    inst = requests.get("https://api.fdic.gov/banks/institutions",
                        params={"filters": f"CERT:{cert}", "fields": "NAME,CITY,STALP"}).json()
    info = inst["data"][0]["data"] if inst["data"] else {}

    fail = requests.get("https://api.fdic.gov/banks/failures",
                        params={"filters": f"CERT:{cert}"}).json()
    if fail["data"]:
        rec = fail["data"][0]["data"]
        outcome = f"{rec.get('RESTYPE')} on {rec.get('FAILDATE')}"   # FAILURE or ASSISTANCE
    else:
        outcome = "no failure or assistance"

    print(cert, "|", info.get("NAME"), "|", info.get("CITY"), info.get("STALP"), "|", outcome)
    time.sleep(0.5)
    