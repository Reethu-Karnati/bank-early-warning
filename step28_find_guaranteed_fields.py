import requests

candidates = [
    "https://api.fdic.gov/banks/docs/risview_properties.yaml",
    "https://api.fdic.gov/banks/docs//risview_properties.yaml",
    "https://banks.data.fdic.gov/docs/risview_properties.yaml",
]

text = None
for url in candidates:
    resp = requests.get(url)
    print(resp.status_code, url)
    if resp.status_code == 200 and len(resp.text) > 1000:
        text = resp.text
        break

if text:
    lines = text.splitlines()
    print("\nDictionary lines downloaded:", len(lines))
    for i, line in enumerate(lines):
        if "guarant" in line.lower():
            print("-" * 60)
            for j in range(max(0, i - 3), i + 1):
                print(lines[j])
else:
    print("\nNone of the addresses worked.")


# Show the full definition of IDNCGTPR (the 12 lines starting at its name)
for i, line in enumerate(lines):
    if line.strip().startswith("IDNCGTPR:"):
        print("\n=== Full definition ===")
        print("\n".join(lines[i:i + 12]))