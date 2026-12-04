import time
import requests

certs = [30746, 16571, 5146, 33966, 18708, 13718]

for cert in certs:
    inst = requests.get("https://api.fdic.gov/banks/institutions",
                        params={"filters": f"CERT:{cert}", "fields": "CERT,NAME,CITY,STALP,ACTIVE"}).json()
    info = inst["data"][0]["data"] if inst["data"] else {}

    fail = requests.get("https://api.fdic.gov/banks/failures",
                        params={"filters": f"CERT:{cert}"}).json()
    fail_date = fail["data"][0]["data"].get("FAILDATE") if fail["data"] else "not failed"

    print(cert, "|", info.get("NAME"), "|", info.get("CITY"), info.get("STALP"),
          "| active:", info.get("ACTIVE"), "| failed:", fail_date)
    time.sleep(0.5)
