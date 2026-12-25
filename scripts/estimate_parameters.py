"""Measure the [data] parameters again from the raw series and test the forecasting models.

Run scripts/download_data.py first. Saves results/estimates.csv, forecast_contest.csv,
range_coverage.csv, event_study.csv and weekly_link.csv.
"""

import pandas as pd

from chipscenarios import backtest, data, estimate, events, figures, load_config
from chipscenarios.config import ROOT


def main():
    cfg, out = load_config(), ROOT / "results"
    out.mkdir(exist_ok=True)
    world, trade, prices = data.world_chip_sales(), data.malaysia_to_india(), data.share_prices()

    cycle = estimate.chip_cycle(estimate.quarterly_growth(world))
    cycle.pop("turbulent_probability")
    parts = {"Chip cycle": cycle, "Chip trend": estimate.chip_trend(world),
             "Palm oil price": estimate.palm_price(data.palm_oil_price()),
             "Trade beta": estimate.trade_beta(trade[8542], world),
             "Share prices": {"volatility": estimate.basket_volatility(prices)}}
    table = pd.DataFrame([(k, n, float(v)) for k, d in parts.items() for n, v in d.items()],
                         columns=["model", "parameter", "estimate"])
    table.to_csv(out / "estimates.csv", index=False, float_format="%.4g")
    print(table.round(4).to_string(index=False), "\n")

    contest = backtest.forecast_contest(trade[8542].loc["2022-01":"2026-10"])
    contest.to_csv(out / "forecast_contest.csv", float_format="%.1f")
    print("Typical error, months ahead\n", contest.round(0).to_string(), "\n")

    cover = pd.Series(backtest.range_coverage(world, cfg["world_chips"]), name="share_inside_80pct_range")
    cover.rename_axis("years_ahead").to_csv(out / "range_coverage.csv", float_format="%.3f")
    print(cover.round(2).to_string(), "\n")

    study = events.event_table(prices)
    study.to_csv(out / "event_study.csv", index=False, float_format="%.2f")
    (out / "figures").mkdir(exist_ok=True)
    figures.event_study(study, out / "figures" / "event_study.png")
    link = events.weekly_link(prices)
    link.to_csv(out / "weekly_link.csv", float_format="%.4f")
    print("Link between Malaysian packagers and Indian chip makers, weekly\n", link.round(2).to_string(), "\n")
    mean, z = events.milestone_test(study)
    pd.Series({"average_excess_return_pct": mean, "z_score": z}, name="value").to_csv(out / "milestone_test.csv", float_format="%.3f")
    print(study.pivot(index="event", columns="group", values="excess_return_pct").round(1).to_string())
    print(f"\nFour milestones, Malaysian packaging shares: {mean:+.1f}% beyond the market (z = {z:.1f})")


if __name__ == "__main__":
    main()
