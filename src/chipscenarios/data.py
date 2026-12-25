"""Loads the raw series saved by scripts/download_data.py."""

from pathlib import Path

import pandas as pd

from .config import ROOT

RAW = ROOT / "data" / "raw"


def _need(path):
    if not Path(path).exists():
        raise FileNotFoundError(f"{path} is missing. Run: python scripts/download_data.py")
    return path


def world_chip_sales(path=RAW / "wsts.xlsx"):
    """Monthly world chip sales in US$ billion, from the WSTS historical billings report."""
    sheet = pd.read_excel(_need(path), sheet_name="Monthly Data", header=None)
    year, out = None, {}
    for row in sheet.itertuples(index=False):
        if isinstance(row[0], (int, float)) and 1980 < row[0] < 2100:
            year = int(row[0])
        elif str(row[0]).strip() == "Worldwide" and year:
            for month, value in enumerate(row[1:13], 1):
                if isinstance(value, (int, float)) and value > 0:
                    out[pd.Period(f"{year}-{month:02d}", "M")] = value / 1e6
    return pd.Series(out, name="world").sort_index()


def palm_oil_price(path=RAW / "palm_oil_price.csv"):
    """Monthly palm oil price in US$ a tonne (IMF series on FRED)."""
    s = pd.read_csv(_need(path), index_col=0, parse_dates=True).iloc[:, 0].dropna()
    s.index = s.index.to_period("M")
    return s


def malaysia_to_india(path=RAW / "comtrade.csv", frequency="M"):
    """Malaysia's exports to India by HS code, US$ million (UN Comtrade, Malaysia reporting)."""
    t = pd.read_csv(_need(path))
    t = t[t["freq"] == frequency].pivot_table(index="period", columns="hs", values="usd", aggfunc="sum") / 1e6
    t.index = pd.PeriodIndex(t.index.astype(str), freq=frequency) if frequency == "M" else t.index
    return t.sort_index()


def share_prices(path=RAW / "prices.csv", last="2026-12-23"):
    """Daily adjusted closing prices, one column per share or index, up to the paper's cut-off."""
    p = pd.read_csv(_need(path), parse_dates=["date"])
    return p.pivot(index="date", columns="name", values="adjclose").sort_index().loc[:last]
