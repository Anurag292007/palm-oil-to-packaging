"""Put this code's results next to the numbers printed in the paper.

Reads results/*.csv, so run run_model.py and estimate_parameters.py first.
Saves results/comparison_with_paper.csv and .md.

    same      rounds to the number in the paper
    close     within 5%, or within 2 points for a percentage
    differs   anything else
"""

import pandas as pd

from chipscenarios.config import ROOT
from chipscenarios.events import EVENTS

OUT = ROOT / "results"


def table(name, **kwargs):
    return pd.read_csv(OUT / f"{name}.csv", **kwargs)


# Table 8 of the paper: low, middle and high for 2027, 2030, 2032, 2035, 2040
TABLE_8 = {
    "World chip sales, US$ trillion": (1, [(1.2, 1.9, 2.9), (0.9, 1.6, 3.4), (0.9, 1.6, 4.1), (1.0, 1.7, 5.2), (1.3, 2.1, 7.8)]),
    "Chips and computers, US$ bn": (1, [(2.0, 3.2, 4.9), (1.4, 2.8, 6.1), (1.2, 2.8, 7.1), (1.1, 2.9, 9.0), (1.0, 3.4, 13.6)]),
    "Finished chips alone, US$ bn": (1, [(1.4, 2.1, 3.3), (0.9, 1.9, 4.1), (0.8, 1.9, 4.8), (0.7, 2.0, 6.1), (0.7, 2.3, 9.1)]),
    "Palm oil, US$ bn": (1, [(2.2, 3.1, 4.2), (1.9, 3.1, 4.9), (1.9, 3.3, 5.2), (2.1, 3.5, 5.6), (2.3, 3.9, 6.4)]),
    "Indian packaging, million units a day": (0, [(3, 4, 6), (25, 34, 41), (41, 51, 59), (56, 69, 83), (62, 78, 96)]),
    "Dholera, thousand wafers a month": (0, [(0, 0, 0), (1, 5, 10), (8, 19, 26), (14, 32, 38), (16, 37, 42)]),
}
# Table B3: chips and computers by long-term scenario for 2030, 2035, 2040
TABLE_B3 = {
    "L1": [(1.6, 3.3, 7.1), (1.9, 4.7, 13.7), (2.6, 7.3, 25.8)], "L2": [(1.3, 2.7, 5.9), (1.0, 2.6, 7.5), (0.9, 2.7, 9.4)],
    "L3": [(1.3, 2.5, 5.5), (0.9, 2.3, 6.5), (0.8, 2.2, 7.7)], "L4": [(1.3, 2.7, 5.9), (1.1, 2.8, 8.3), (1.0, 3.2, 12.2)],
}


def model_checks():
    odds = table("scenario_odds", index_col=0)
    for name, paper in zip(odds.index, (24.3, 35.0, 24.2, 16.5)):
        yield "Table B1", f"Odds of {name}, %", paper, 1, odds.loc[name, "chance_pct"], True
    for k, low, high, top in ((0, 14, 36, 15), (1, 24, 47, 71)):
        r = odds.iloc[k]
        yield "Section 9.6", f"{odds.index[k][:2]} odds, low end of 90% range", low, 0, r["low_pct"], True
        yield "Section 9.6", f"{odds.index[k][:2]} odds, high end of 90% range", high, 0, r["high_pct"], True
        yield "Section 9.6", f"{odds.index[k][:2]} is most likely, % of draws", top, 0, r["most_likely_in_pct_of_draws"], True

    t = table("projections").set_index(["measure", "year"])
    for name, (places, rows) in TABLE_8.items():
        for year, triple in zip((2027, 2030, 2032, 2035, 2040), rows):
            for label, paper in zip(("low", "middle", "high"), triple):
                yield "Table 8", f"{name}, {year}, {label}", paper, places, t.loc[(name, year), label], False

    t = table("projections_by_scenario")
    t["key"] = t["scenario"].str[:2]
    t = t.set_index(["key", "year"])
    for key, rows in TABLE_B3.items():
        for year, triple in zip((2030, 2035, 2040), rows):
            for label, paper in zip(("low", "middle", "high"), triple):
                yield "Table B3", f"Chips and computers in {key}, {year}, {label}", paper, 1, t.loc[(key, year), label], False

    t = table("chance_chips_exceed_palm", index_col="year")
    for year, paper in {2027: 52, 2030: 44, 2032: 43, 2035: 44, 2040: 45}.items():
        yield "Table 8", f"Chance chips and computers exceed palm oil, {year}, %", paper, 0, t.loc[year, "all_scenarios_pct"], True
    for year, paper in {2027: 19, 2030: 24, 2035: 28}.items():
        yield "Section 9.5", f"Chance finished chips exceed palm oil, {year}, %", paper, 0, t.loc[year, "finished_chips_alone_pct"], True
    for key, pair in {"L1": (64, 75), "L2": (38, 36), "L3": (32, 29)}.items():
        for year, paper in zip((2035, 2040), pair):
            yield "Section 9.5", f"Same chance in {key}, {year}, %", paper, 0, t.loc[year, f"{key}_pct"], True

    t = table("what_drives_uncertainty", index_col=0)
    for year, chips, politics in ((2030, 44, 8), (2040, 35, 25)):
        yield "Section 11.4", f"Uncertainty from the world chip cycle, {year}, %", chips, 0, t.loc[year, "World chip cycle"], True
        yield "Section 11.4", f"Uncertainty from politics, {year}, %", politics, 0, t.loc[year, "Politics: which scenario"], True

    t = table("bad_year_2027", index_col=0)
    for name, var, beyond in (("Chips and computers", 1.20, 1.44), ("Palm oil", 1.63, 1.91), ("Both together", 2.04, 2.48)):
        yield "Table 12", f"{name}: loss in the worst year of twenty, US$ bn", var, 2, t.loc[name, "value_at_risk"], False
        yield "Table 12", f"{name}: average loss beyond that, US$ bn", beyond, 2, t.loc[name, "average_loss_beyond"], False

    t = table("stress_tests", index_col=0)["change_us_bn"]
    for name, paper in zip(t.index, (-0.9, -1.6, -2.4, -1.0, -1.0)):
        yield "Table 13", f"{name}, US$ bn", paper, 1, t[name], False

    t = table("sensitivity", index_col=0)
    for name, first, last in (("S1 to L1 link: 27%", 18, 42), ("S1 to L1 link: 57%", 31, 45), ("S1 odds: 27%", 20, 41),
                              ("S1 odds: 57%", 29, 47), ("Both at 57%", 37, None),
                              ("India moves faster (S3 26%, S1 to L1 link 27%)", 17, 41)):
        yield "Section 9.6", f"{name}: partnership, %", first, 0, t.loc[name, "partnership_pct"], True
        if last:
            yield "Section 9.6", f"{name}: chips exceed palm oil in 2035, %", last, 0, t.loc[name, "chips_exceed_palm_2035_pct"], True

    for column, paper in (("partnership_pct", 19), ("coexistence_pct", 30), ("long_stall_pct", 27), ("shock_pct", 23)):
        yield "Section 9.6", f"Outside pushback: {column[:-4].replace('_', ' ')}, %", paper, 0, t.loc["Outside pushback", column], True

    t = table("projections_2029_by_short_scenario")
    for k, paper in enumerate((3.5, 2.5, 2.4)):
        yield "Section 9.2", f"Chips and computers in S{k + 1}, 2029, middle", paper, 1, t["middle"][k], False
    for label, paper in (("low", 1.3), ("high", 5.1)):
        yield "Section 9.2", f"Chips and computers in S4, 2029, {label}", paper, 1, t[label][3], False

    s = table("single_numbers", index_col=0)["value"]
    for key, where, label, paper, places, pct in (
            ("usual_plant_delay_months", "Section 10.1", "Usual plant delay, months", 14.3, 1, False),
            ("usual_plant_delay_spread", "Section 10.1", "Spread of that delay, months", 2.8, 1, False),
            ("jagiroad_half_full_by_2030_pct", "Section 10.2", "Jagiroad half full by 2030, %", 22, 0, True),
            ("jagiroad_half_full_by_2031_pct", "Section 10.2", "Jagiroad half full by 2031, %", 61, 0, True),
            ("jagiroad_half_full_by_2032_pct", "Section 10.2", "Jagiroad half full by 2032, %", 84, 0, True),
            ("need_for_outside_packaging_shrinks_pct_a_year", "Section 11.6", "Erosion of a joint plant's value, % a year", 19.4, 1, True),
            ("worth_needed_per_dollar", "Section 11.6", "Worth needed for each dollar of cost", 1.49, 2, False),
            ("worth_needed_if_uncertainty_cut_by_third", "Section 11.6", "The same, uncertainty cut by a third", 1.23, 2, False),
            ("worth_needed_if_plants_fill_slowly", "Section 11.6", "The same, plants fill slowly", 3.43, 2, False),
            ("worth_needed_with_2030_deadline", "Section 11.6", "The same, deadline of mid-2030", 1.43, 2, False)):
        yield where, label, paper, places, s[key], pct
    t = table("ownership_and_patience").set_index("share_owned")["patience_needed"]
    for share, paper in ((0.0, 0.50), (0.2, 0.29), (0.3333, 0.0)):
        yield "Section 8.1", f"Patience needed with {share:.0%} shared ownership", paper, 2, t[share], False


def data_checks():
    e = table("estimates").set_index("parameter")["estimate"]
    for key, label, paper, places, scale in (
            ("calm_mean", "Calm market: growth a quarter, %", 3.3, 1, 100), ("calm_sd", "Calm market: spread", 4.5, 1, 100),
            ("turbulent_mean", "Turbulent market: growth a quarter, %", 0.2, 1, 100),
            ("turbulent_sd", "Turbulent market: spread", 15, 0, 100),
            ("leave_calm", "Chance of leaving calm, % a quarter", 6, 0, 100),
            ("leave_turbulent", "Chance of leaving turbulence, % a quarter", 30, 0, 100),
            ("half_life", "Half-life of a palm oil price spike, years", 2.0, 1, 1),
            ("price_volatility", "Palm oil price volatility, % a year", 26, 0, 100),
            ("beta", "Beta of chip exports to India on world sales", 0.86, 2, 1), ("beta_sd", "Its standard error", 0.17, 2, 1),
            ("volatility", "Volatility of Malaysian packaging shares, %", 37.9, 1, 100)):
        yield "Section 11", label, paper, places, scale * e[key], scale == 100
    t = table("forecast_contest", index_col=0)
    paper = {"No change from this month": (27, 41, 55), "Past trend continues": (27, 41, 52),
             "Average of the last three months": (30, 43, 59), "Exponential smoothing": (35, 42, 54),
             "ARIMA (0,1,1)": (33, 46, 59), "Kalman filter with trend": (32, 41, 49)}
    for rule, values in paper.items():
        for months, value in zip(("1", "3", "6"), values):
            yield "Table 11", f"{rule}: error at {months} month(s)", value, 0, t.loc[rule, months], False
    t = table("range_coverage", index_col=0).iloc[:, 0]
    for ahead, value in zip((1, 2, 3, 4), (75, 79, 89, 94)):
        yield "Section 11.3", f"80% range held the truth, {ahead} year(s) ahead, %", value, 0, 100 * t[ahead], True
    t = table("event_study").set_index(["group", "event"])["excess_return_pct"]
    for group, values in {
            "Malaysian packaging": (0.0, -1.9, 1.9, -1.4, 5.5, 7.0, 0.7),
            "Malaysian equipment": (1.1, -2.0, 2.0, 0.0, 2.1, 6.3, -2.0),
            "Indian chip makers": (7.1, 7.1, -0.1, -0.3, 1.5, -0.3, -4.4)}.items():   # corrected 25 December 2026
        for event, value in zip(EVENTS, values):
            yield "Figure 24", f"{group}, {event}, %", value, 1, t[(group, event)], True
    t = table("weekly_link", index_col=0)      # coefficients corrected 25 December 2026
    for period, coefficient, p in (("2023-24", 0.18, 0.02), ("2025-26", 0.04, 0.68)):
        yield "Section 11.7", f"Weekly link with Indian chip makers, {period}", coefficient, 2, t.loc[period, "coefficient"], False
        yield "Section 11.7", f"Its p value, {period}", p, 2, t.loc[period, "p_value"], False
    yield "Section 11.7", "Weekly link: p value of the change", 0.28, 2, t.loc["change", "p_value"], False
    t = table("milestone_test", index_col=0)["value"]
    yield "Section 11.7", "Packaging shares, average of four milestones, %", 3.6, 1, t.iloc[0], True
    yield "Section 11.7", "Its z score", 1.6, 1, t.iloc[1], False


def verdict(paper, model, places, is_percentage):
    if round(model, places) + 0.0 == round(paper, places) + 0.0:
        return "same"
    gap = abs(model - paper)
    return "close" if gap <= (2 if is_percentage else 0.05 * abs(paper)) + 1e-9 else "differs"


def main():
    checks = list(model_checks())
    have_data = (OUT / "estimates.csv").exists()
    if have_data:
        checks += list(data_checks())
    rows = [{"where": w, "item": i, "paper": p, "this_code": round(m, d + 1), "verdict": verdict(p, m, d, pct)}
            for w, i, p, d, m, pct in checks]
    t = pd.DataFrame(rows)
    t.to_csv(OUT / "comparison_with_paper.csv", index=False)
    n = t["verdict"].value_counts()
    lines = ["# This code next to the paper", "",
             f"{len(t)} published numbers checked: **{n.get('same', 0)} the same**, "
             f"**{n.get('close', 0)} close**, **{n.get('differs', 0)} different**.", "",
             "*Same* means it rounds to the printed number. *Close* means within 5%, or within 2 points for a percentage.", "",
             "| Where | Item | Paper | This code | Verdict |", "|---|---|---:|---:|---|"]
    order = {"differs": 0, "close": 1, "same": 2}
    for r in t.sort_values("verdict", key=lambda v: v.map(order), kind="stable").itertuples():
        lines.append(f"| {r.where} | {r.item.replace("$", chr(92) + "$")} | {r.paper:g} | {r.this_code:g} | {r.verdict} |")
    (OUT / "comparison_with_paper.md").write_text("\n".join(lines) + "\n", encoding="utf-8")
    print(lines[2].replace("*", ""))
    print(t[t["verdict"] == "differs"].to_string(index=False))
    if not have_data:
        print("Data checks skipped: run download_data.py and estimate_parameters.py to include them.")


if __name__ == "__main__":
    main()
