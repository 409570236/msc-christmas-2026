import json, re
from datetime import datetime, timezone, timedelta
from urllib.request import Request, urlopen
from html import unescape

URL = "https://www.cathaybk.com.tw/cathaybk/personal/product/deposit/currency-billboard/?force=web"
req = Request(URL, headers={"User-Agent": "Mozilla/5.0"})
html = urlopen(req, timeout=30).read().decode("utf-8", "ignore")
text = re.sub(r"<[^>]+>", " ", html)
text = re.sub(r"\\s+", " ", unescape(text))
m = re.search(r"日圓\\s*JPY(.{0,1800}?)人民幣", text)
if not m:
    m = re.search(r"日圓\\s*JPY(.{0,1800})", text)
if not m:
    raise SystemExit("Could not locate JPY section on Cathay official rate page")
section = m.group(1)
cash = re.search(r"現鈔匯率\\s+([0-9.]+)\\s+([0-9.]+)", section)
if not cash:
    raise SystemExit("Could not parse JPY cash buy/sell rate")
rate = float(cash.group(2))
if not 0.05 < rate < 1:
    raise SystemExit(f"Unexpected JPY cash selling rate: {rate}")
now = datetime.now(timezone(timedelta(hours=8)))
data = {
    "currency": "JPY",
    "rate": rate,
    "rate_type": "cash_sell",
    "source": URL,
    "updated_at": now.isoformat(timespec="seconds"),
    "updated_date": now.date().isoformat()
}
with open("rates.json", "w", encoding="utf-8") as f:
    json.dump(data, f, ensure_ascii=False, indent=2)
print(json.dumps(data, ensure_ascii=False))
