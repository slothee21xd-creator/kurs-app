import json
import urllib.request
from datetime import datetime, timezone

URL = "https://cbu.uz/ru/arkhiv-kursov-valyut/json/"
TARGET_CODES = [
    "USD", "EUR", "RUB", "KZT", "CNY", "GBP", "TRY",
    "AED", "KRW", "JPY", "CHF", "KGS", "TJS"
]

def main():
    req = urllib.request.Request(URL, headers={"User-Agent": "kurs-app-updater/1.0"})
    with urllib.request.urlopen(req, timeout=20) as resp:
        data = json.loads(resp.read().decode("utf-8"))

    rates = {}
    latest_date = ""
    for item in data:
        code = item.get("Ccy")
        if code in TARGET_CODES:
            nominal = float(item.get("Nominal") or 1)
            rate = float(item["Rate"]) / nominal
            diff = float(item.get("Diff") or 0)
            date_str = item.get("Date", "")
            if not latest_date and date_str:
                latest_date = date_str
            rates[code] = {
                "rate": round(rate, 4),
                "diff": round(diff, 4),
                "date": date_str,
            }

    payload = {
        "source": "cbu.uz",
        "date": latest_date,
        "updatedAt": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
        "currencies": rates,
    }

    with open("rates.json", "w", encoding="utf-8") as f:
        json.dump(payload, f, ensure_ascii=False, indent=2)
        f.write("\n")

    print(f"Updated rates.json for {latest_date} ({len(rates)} currencies)")

if __name__ == "__main__":
    main()
