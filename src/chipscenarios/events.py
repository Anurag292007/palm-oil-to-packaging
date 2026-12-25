"""Do Malaysian chip shares fall on news of Indian progress? (Section 11.7, Equation 7)"""

import numpy as np
import pandas as pd
import statsmodels.api as sm

GROUPS = {
    "Malaysian packaging": (["INARI", "UNISEM", "MPI"], "KLCI"),
    "Malaysian equipment": (["KELINGTON", "VITROX"], "KLCI"),
    "Indian chip makers": (["KAYNES", "CGPOWER"], "NIFTY"),
}
# First trading day on which the market could react
EVENTS = {
    "Tata and CG plants approved": "2024-03-01",
    "India-Malaysia chip note": "2026-02-09",
    "Semicon 2.0 approved": "2026-07-16",
    "Kelington wins Dholera job": "2026-09-14",
    "Nexperia picks Tata": "2026-09-18",
    "Jagiroad pilot run": "2026-10-05",
    "US licence rule": "2026-11-20",
}
MILESTONES = ["Tata and CG plants approved", "Semicon 2.0 approved", "Nexperia picks Tata", "Jagiroad pilot run"]


def daily_returns(prices, index):
    """Returns on the days a local market was open, next to the last American close before each."""
    names = sorted({n for shares, market in GROUPS.values() if market == index for n in shares})
    p = prices[names + [index, "SOX"]].copy()
    p["SOX"] = p["SOX"].ffill().shift(1)
    return np.log(p[p[index].notna()].ffill()).diff().dropna()


def excess_return(prices, group, day, before=1, after=2, window=120, gap=20):
    """Return beyond the market from one day before the event to two days after, with its error.

    The market model is fitted on 120 trading days ending about a month before the event.
    """
    names, index = GROUPS[group]
    r = daily_returns(prices, index)
    shares = r[names].mean(axis=1)
    x = np.column_stack([np.ones(len(r)), r[index], r["SOX"]])
    i = r.index.searchsorted(pd.Timestamp(day))
    fit = slice(i - gap - window, i - gap)
    coef, *_ = np.linalg.lstsq(x[fit], shares.values[fit], rcond=None)
    miss = shares.values[fit] - x[fit] @ coef
    sd = np.sqrt(miss @ miss / (window - 3))
    event = slice(i - before, i + after + 1)
    total = (shares.values[event] - x[event] @ coef).sum()
    return total, sd * np.sqrt(before + after + 1)


def event_table(prices):
    rows = []
    for event, day in EVENTS.items():
        for group in GROUPS:
            value, error = excess_return(prices, group, day)
            rows.append({"event": event, "date": day, "group": group,
                         "excess_return_pct": 100 * value, "error_pct": 100 * error})
    return pd.DataFrame(rows)


def weekly_link(prices, periods=(("2023", "2024"), ("2025", "2026"))):
    """Do Malaysian packagers rise and fall with Indian chip makers in ordinary weeks?

    Allows for both local stock markets and for American chip shares. Newey-West errors,
    four lags. The last number is the p value for a change between the two periods.
    """
    malaysia, india = daily_returns(prices, "KLCI"), daily_returns(prices, "NIFTY")
    d = pd.DataFrame({
        "packagers": malaysia[GROUPS["Malaysian packaging"][0]].mean(axis=1).resample("W-FRI").sum(),
        "indian": india[GROUPS["Indian chip makers"][0]].mean(axis=1).resample("W-FRI").sum(),
        "KLCI": malaysia["KLCI"].resample("W-FRI").sum(), "NIFTY": india["NIFTY"].resample("W-FRI").sum(),
        "SOX": malaysia["SOX"].resample("W-FRI").sum()}).dropna()
    x = sm.add_constant(d.drop(columns="packagers"))

    def fit(rows, regressors):
        return sm.OLS(d.loc[rows, "packagers"], regressors.loc[rows]).fit(cov_type="HAC", cov_kwds={"maxlags": 4})

    out = {}
    for first, last in periods:
        f = fit(slice(first, last), x)
        out[f"{first}-{last[2:]}"] = (f.params["indian"], f.pvalues["indian"])
    later = (d.index >= periods[1][0]).astype(float)
    both = pd.concat([x, x.mul(later, axis=0).add_suffix("_later")], axis=1)
    out["change"] = (np.nan, fit(slice(None), both).pvalues["indian_later"])
    return pd.DataFrame(out, index=["coefficient", "p_value"]).T


def milestone_test(table, group="Malaysian packaging"):
    """Average excess return over the four Indian milestones, and its z score."""
    t = table[(table["group"] == group) & table["event"].isin(MILESTONES)]
    z = (t["excess_return_pct"] / t["error_pct"]).sum() / len(t) ** 0.5
    return t["excess_return_pct"].mean(), z
