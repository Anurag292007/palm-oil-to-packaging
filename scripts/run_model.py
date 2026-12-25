"""Run every part of the model that needs no downloads, and save tables and figures.

    python scripts/run_model.py            full run, about 20 seconds
    python scripts/run_model.py --quick    20,000 paths, for trying out a change
"""

import argparse
import time

import numpy as np
import pandas as pd

from chipscenarios import figures, game, load_config, options, plants, risk, scenarios, simulate
from chipscenarios.config import DEFAULT, ROOT

YEARS = (2027, 2030, 2032, 2035, 2040)


def odds_tables(cfg):
    sc = cfg["scenarios"]
    long = scenarios.long_term_odds(sc["short_odds"], sc["links"])
    joint = pd.DataFrame(scenarios.joint_odds(sc["short_odds"], sc["links"]), sc["short"], sc["long"])
    draws = scenarios.redraw_odds(sc["short_odds"], sc["links"], sc["odds_concentration"], seed=cfg["run"]["seed"])
    top = draws.argmax(axis=1)
    summary = pd.DataFrame({
        "chance_pct": 100 * long,
        "low_pct": 100 * np.quantile(draws, 0.05, axis=0), "high_pct": 100 * np.quantile(draws, 0.95, axis=0),
        "most_likely_in_pct_of_draws": [100 * (top == k).mean() for k in range(4)],
    }, index=sc["long"])
    return summary, 100 * joint


def projection_table(f, p, cfg):
    finished = cfg["trade"]["finished_chips_2026"] / cfg["trade"]["chips_and_computers_2026"]
    rows = []

    def add(name, year, values):
        rows.append({"measure": name, "year": year, "low": values[0], "middle": values[1], "high": values[2]})

    for y in YEARS:
        add("World chip sales, US$ trillion", y, f.range("world", y))
        add("Chips and computers, US$ bn", y, f.range("chips", y))
        add("Finished chips alone, US$ bn", y, finished * f.range("chips", y))
        add("Palm oil, US$ bn", y, f.range("palm", y))
        c = list(p["year"]).index(y)
        add("Indian packaging, million units a day", y, np.quantile(p["packaging"][:, c], [0.1, 0.5, 0.9]))
        add("Dholera, thousand wafers a month", y, np.quantile(p["dholera"][:, c], [0.1, 0.5, 0.9]))
    return pd.DataFrame(rows)


def by_scenario_table(f, cfg):
    rows = []
    for k, name in enumerate(cfg["scenarios"]["long"]):
        for y in (2030, 2035, 2040):
            low, mid, high = f.range("chips", y, f.long == k)
            rows.append({"scenario": name, "year": y, "low": low, "middle": mid, "high": high,
                         "chance_exceeds_palm_pct": 100 * f.chance_chips_exceed_palm(y, f.long == k)})
    return pd.DataFrame(rows)


def by_short_scenario_table(f, cfg):
    """Chips and computers in 2029 for each short-term scenario (Section 9.2)."""
    rows = [(name, *f.range("chips", 2029, f.short == k)) for k, name in enumerate(cfg["scenarios"]["short"])]
    return pd.DataFrame(rows, columns=["scenario", "low", "middle", "high"])


def sensitivity_table(cfg, n):
    """Change one assumption at a time and hold the rest in proportion (Figure 18)."""
    s, l = cfg["scenarios"]["short_odds"], cfg["scenarios"]["links"]
    link = lambda v: scenarios.set_link(l, 0, 0, v)
    cases = {
        "Paper's assumptions": (s, l),
        "S1 to L1 link: 27%": (s, link(0.27)), "S1 to L1 link: 57%": (s, link(0.57)),
        "S1 odds: 27%": (scenarios.set_one(s, 0, 0.27), l), "S1 odds: 57%": (scenarios.set_one(s, 0, 0.57), l),
        "Both at 57%": (scenarios.set_one(s, 0, 0.57), link(0.57)),
        "India moves faster (S3 26%, S1 to L1 link 27%)": (scenarios.set_one(s, 2, 0.26), link(0.27)),
        "Outside pushback": ([0.38, 0.28, 0.10, 0.24], [
            [0.32, 0.32, 0.20, 0.16], l[1], [0.12, 0.50, 0.22, 0.16], [0.15, 0.20, 0.17, 0.48]]),
    }
    rows = []
    for name, (short, links) in cases.items():
        long = scenarios.long_term_odds(short, links)
        f = simulate.simulate_trade(cfg, n=n, short_odds=short, links=links)
        rows.append({"case": name, "partnership_pct": 100 * long[0], "coexistence_pct": 100 * long[1],
                     "long_stall_pct": 100 * long[2], "shock_pct": 100 * long[3],
                     "chips_exceed_palm_2035_pct": 100 * f.chance_chips_exceed_palm(2035)})
    return pd.DataFrame(rows)


def main():
    ask = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ask.add_argument("--quick", action="store_true", help="use 20,000 paths")
    ask.add_argument("--config", default=DEFAULT, help="another assumptions file")
    ask.add_argument("--no-figures", action="store_true")
    args = ask.parse_args()
    began = time.time()
    cfg = load_config(args.config)
    if args.quick:
        cfg["run"]["paths"] = cfg["run"]["plant_paths"] = 20_000
    out = ROOT / "results"
    out.mkdir(exist_ok=True)

    f = simulate.simulate_trade(cfg)
    p = plants.simulate_plants(cfg)
    odds, joint = odds_tables(cfg)
    o, g = cfg["option"], cfg["game"]

    tables = {
        "scenario_odds": odds, "joint_odds": joint,
        "projections": projection_table(f, p, cfg), "projections_by_scenario": by_scenario_table(f, cfg),
        "projections_2029_by_short_scenario": by_short_scenario_table(f, cfg),
        "chance_chips_exceed_palm": pd.DataFrame({
            "year": f.years, "all_scenarios_pct": [100 * f.chance_chips_exceed_palm(y) for y in f.years],
            "finished_chips_alone_pct": [100 * f.chance_chips_exceed_palm(
                y, chips_scale=cfg["trade"]["finished_chips_2026"] / cfg["trade"]["chips_and_computers_2026"])
                for y in f.years],
            **{f"{name[:2]}_pct": [100 * f.chance_chips_exceed_palm(y, f.long == k) for y in f.years]
               for k, name in enumerate(cfg["scenarios"]["long"])}}),
        "what_drives_uncertainty": pd.DataFrame(
            {y: simulate.what_drives_uncertainty(f, y) for y in (2027, 2030, 2035, 2040)}).T.mul(100),
        "bad_year_2027": pd.DataFrame(risk.bad_2027(cfg, f), index=["sales_now", "value_at_risk", "average_loss_beyond"]).T,
        "stress_tests": pd.Series(risk.stress_tests(cfg), name="change_us_bn").to_frame(),
        "sensitivity": sensitivity_table(cfg, cfg["run"]["paths"]),
        "ownership_and_patience": pd.DataFrame(
            [(s, game.patience_needed(s, g["after_2030"])) for s in (0, 0.1, 0.2, 0.3, 1 / 3)],
            columns=["share_owned", "patience_needed"]),
    }
    delay, delay_sd = plants.updated_delay(**cfg["delays"])
    half = [(p["jagiroad"][:, list(p["year"]).index(y)] >= cfg["plants"]["jagiroad"]["capacity"] / 2).mean()
            for y in (2030, 2031, 2032)]
    tables["single_numbers"] = pd.Series({
        "usual_plant_delay_months": delay, "usual_plant_delay_spread": delay_sd,
        "jagiroad_half_full_by_2030_pct": 100 * half[0], "jagiroad_half_full_by_2031_pct": 100 * half[1],
        "jagiroad_half_full_by_2032_pct": 100 * half[2],
        "need_for_outside_packaging_shrinks_pct_a_year": 100 * plants.erosion_rate(p, cfg["plants"]["approved_capacity"]),
        "worth_needed_per_dollar": options.worth_needed(o["interest"], o["erosion"], o["volatility"]),
        "worth_needed_if_uncertainty_cut_by_third": options.worth_needed(o["interest"], o["erosion"], o["volatility"] * 2 / 3),
        "worth_needed_if_plants_fill_slowly": options.worth_needed(o["interest"], 0.05, o["volatility"]),
        "worth_needed_with_2030_deadline": options.worth_needed_by_deadline(
            o["interest"], o["erosion"], o["volatility"], o["years_to_deadline"]),
    }, name="value").to_frame()

    for name, table in tables.items():
        table.to_csv(out / f"{name}.csv", index=table.index.dtype != "int64" or name == "what_drives_uncertainty",
                     float_format="%.4g")
    if not args.no_figures:
        figures.draw_all(cfg, f, p, tables, out / "figures")

    print(odds.round(1).to_string(), "\n")
    print(tables["projections"].query("year in (2030, 2040)").round(1).to_string(index=False), "\n")
    print(tables["single_numbers"].round(2).to_string())
    print(f"\nGame before 2030 settles at: {', '.join(game.stable_outcomes(g['before_2030']))}")
    print(f"Game after 2030 settles at:  {', '.join(game.stable_outcomes(g['after_2030']))}")
    print(f"\n{cfg['run']['paths']:,} paths in {time.time() - began:.0f} seconds. Tables and figures are in results/")


if __name__ == "__main__":
    main()
