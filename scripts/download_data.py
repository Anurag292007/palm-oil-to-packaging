"""Download the raw series into data/raw. Takes several minutes: UN Comtrade is slow.

The files are not part of this repository because their owners set the terms of use.
Series are revised, so later downloads can differ slightly from the paper.
"""

import csv
import json
import re
import time
import urllib.request

from chipscenarios.data import RAW

FRED = "https://fred.stlouisfed.org/graph/fredgraph.csv?id=PPOILUSDM"
WSTS = "https://www.wsts.org/67/Historical-Billings-Report"
COMTRADE = ("https://comtradeapi.un.org/public/v1/preview/C/{freq}/HS?reporterCode=458&period={period}"
            "&partnerCode=699&cmdCode=8542,8471,8473,1511&flowCode=X")
YAHOO = "https://query1.finance.yahoo.com/v8/finance/chart/{ticker}?period1=1672531200&period2={end}&interval=1d"
TICKERS = {"INARI": "0166.KL", "UNISEM": "5005.KL", "MPI": "3867.KL", "KELINGTON": "0151.KL", "VITROX": "0097.KL",
           "KAYNES": "KAYNES.NS", "CGPOWER": "CGPOWER.NS", "KLCI": "%5EKLSE", "NIFTY": "%5ENSEI", "SOX": "%5ESOX"}

# Yahoo turns away unnamed scripts, so say what this is. FRED prefers Python's own default.
NAMED = {"User-Agent": "chipscenarios/1.0 (academic research script)"}


def get(url, headers=None, tries=6):
    for k in range(tries):
        try:
            request = urllib.request.Request(url, headers=headers or {})
            return urllib.request.urlopen(request, timeout=60).read()
        except Exception as problem:
            last = problem
            time.sleep(5 * (k + 1))
    raise RuntimeError(f"could not download {url}: {last}")


def palm_oil():
    (RAW / "palm_oil_price.csv").write_bytes(get(FRED))


def chip_sales():
    page = get(WSTS).decode("utf-8", "ignore")
    link = re.search(r'href="([^"]*Historical-Billings-Report[^"]*\.xlsx)"', page).group(1)
    (RAW / "wsts.xlsx").write_bytes(get(link if link.startswith("http") else "https://www.wsts.org" + link))


def trade(first=2021, last=(2026, 10)):
    periods = [("A", str(y)) for y in range(2016, 2026)]
    periods += [("M", f"{y}{m:02d}") for y in range(first, last[0] + 1) for m in range(1, 13) if (y, m) <= last]
    with open(RAW / "comtrade.csv", "w", newline="") as f:
        out = csv.writer(f)
        out.writerow(["freq", "period", "hs", "usd"])
        for freq, period in periods:
            for row in json.loads(get(COMTRADE.format(freq=freq, period=period)))["data"]:
                out.writerow([freq, row["period"], row["cmdCode"], row["primaryValue"]])
            time.sleep(1)


def shares(end="1798156800"):
    with open(RAW / "prices.csv", "w", newline="") as f:
        out = csv.writer(f)
        out.writerow(["name", "date", "adjclose"])
        for name, ticker in TICKERS.items():
            d = json.loads(get(YAHOO.format(ticker=ticker, end=end), NAMED))["chart"]["result"][0]
            for stamp, price in zip(d["timestamp"], d["indicators"]["adjclose"][0]["adjclose"]):
                if price:
                    day = time.strftime("%Y-%m-%d", time.gmtime(stamp + d["meta"]["gmtoffset"]))
                    out.writerow([name, day, price])
            time.sleep(4)


if __name__ == "__main__":
    RAW.mkdir(parents=True, exist_ok=True)
    for step in (palm_oil, chip_sales, shares, trade):
        print(f"downloading: {step.__name__}", flush=True)
        step()
    print(f"saved in {RAW}")
