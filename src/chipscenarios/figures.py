"""Charts for the README and results folder."""

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

from . import game, options

INK, MUTED, GRID = "#191919", "#666666", "#e4e4e4"
BLUE, ORANGE, AQUA = "#257de0", "#f47230", "#00b894"
PALE_BLUE, PALE_ORANGE = "#9dc8f7", "#f9c3a2"

plt.rcParams.update({
    "font.family": "sans-serif", "font.sans-serif": ["Liberation Sans", "Arial", "Helvetica", "DejaVu Sans"],
    "font.size": 11, "text.color": INK, "axes.labelcolor": MUTED, "xtick.color": MUTED, "ytick.color": MUTED,
    "axes.edgecolor": GRID, "axes.spines.top": False, "axes.spines.right": False, "axes.spines.left": False,
    "axes.grid": True, "axes.grid.axis": "y", "grid.color": GRID, "grid.linewidth": 0.8, "axes.axisbelow": True,
    "xtick.major.size": 0, "ytick.major.size": 0, "xtick.major.pad": 8, "axes.titlesize": 12, "axes.titleweight": "bold",
    "axes.titlelocation": "left", "axes.titlepad": 12, "figure.dpi": 100, "savefig.dpi": 160,
    "savefig.facecolor": "white", "lines.linewidth": 2, "lines.solid_capstyle": "round",
})


def _save(fig, folder, name):
    fig.savefig(folder / f"{name}.png", bbox_inches="tight", pad_inches=0.2)
    plt.close(fig)


def _fan(ax, years, values, colour, label_years, fmt="{:.1f}", start=None, label_at=(0, 10, "center")):
    low, mid, high = np.quantile(values, [0.1, 0.5, 0.9], axis=0)
    years = list(years)
    if start is not None:
        years, low, mid, high = [2026] + years, *(np.concatenate([[start], a]) for a in (low, mid, high))
    ax.fill_between(years, low, high, color=colour, alpha=0.12, linewidth=0)
    ax.plot(years, mid, color=colour)
    for y in label_years:
        v = mid[years.index(y)]
        ax.plot(y, v, "o", ms=8, color=colour, mec="white", mew=2)
        ax.annotate(fmt.format(v), (y, v), xytext=label_at[:2], textcoords="offset points", ha=label_at[2],
                    fontweight="bold")


def trade_projection(cfg, f, folder):
    fig, axes = plt.subplots(1, 2, figsize=(10, 3.9), sharey=True)
    tr = cfg["trade"]
    _fan(axes[0], f.years, np.exp(f.chips_log), BLUE, (2030, 2035, 2040), start=tr["chips_and_computers_2026"])
    _fan(axes[1], f.years, np.exp(f.palm_log), ORANGE, (2030, 2035, 2040), start=tr["palm_oil_2026"])
    axes[0].set_title("Chips and computers, US$ billion")
    axes[1].set_title("Palm oil, US$ billion")
    for ax in axes:
        ax.set(xlim=(2026, 2040.4), ylim=(0, 14.5), xticks=[2026, 2030, 2035, 2040])
    fig.text(0.125, -0.04, "Line: middle estimate. Shading: the range that should hold eight times in ten. "
             "Malaysia's sales to India.", color=MUTED, fontsize=10)
    _save(fig, folder, "trade_projection")


def chance_by_scenario(cfg, tables, folder):
    t = tables["chance_chips_exceed_palm"]
    fig, axes = plt.subplots(1, 4, figsize=(11, 3), sharey=True)
    for k, (ax, name) in enumerate(zip(axes, cfg["scenarios"]["long"])):
        ax.axhline(50, color=MUTED, lw=1.5, ls=(0, (4, 2.7)))
        ax.plot(t["year"], t["all_scenarios_pct"], color="#c9c9c9")
        ax.plot(t["year"], t[f"L{k + 1}_pct"], color=BLUE)
        end = t[f"L{k + 1}_pct"].iloc[-1]
        ax.plot(2040, end, "o", ms=8, color=BLUE, mec="white", mew=2, clip_on=False)
        above = end > t["all_scenarios_pct"].iloc[-1]
        ax.annotate(f"{end:.0f}%", (2040, end), xytext=(0, 10 if above else -20), textcoords="offset points",
                    ha="center", fontweight="bold")
        ax.set_title(name.replace(" ", "\n", 1).replace("Institutional partnership", "Partnership")
                     .replace("Competitive coexistence", "Coexistence"), fontsize=11)
        ax.set(ylim=(0, 100), xticks=[2030, 2040], xlim=(2027, 2041), yticks=[0, 25, 50, 75, 100])
    axes[0].set_yticklabels(["0", "25", "50", "75", "100%"])
    fig.text(0.125, -0.08, "Blue: chance in this scenario. Grey: all scenarios together. Dashed: even odds, 50%.",
             color=MUTED, fontsize=10)
    _save(fig, folder, "chance_by_scenario")


def plant_ramp_up(cfg, p, folder):
    fig, axes = plt.subplots(1, 2, figsize=(10, 3.9))
    below = (9, -15, "left")
    _fan(axes[0], p["year"], p["packaging"], BLUE, (2030, 2035), "{:.0f}", label_at=below)
    _fan(axes[1], p["year"], p["dholera"], BLUE, (2030, 2035), "{:.0f}", label_at=below)
    caps = (cfg["plants"]["approved_capacity"], cfg["plants"]["dholera"]["capacity"])
    for ax, cap, title, name, top in zip(
            axes, caps, ("Packaging, million units a day", "Dholera, thousand wafers a month"),
            ("Approved by 2026", "Design capacity"), (108, 60)):
        ax.axhline(cap, color=MUTED, lw=1.5, ls=(0, (4, 2.7)))
        ax.text(2026.2, cap + top * 0.015, f"{name}: {cap:.0f}", color=MUTED, fontsize=10)
        ax.set_title(title)
        ax.set(xlim=(2026, 2040.2), ylim=(0, top), xticks=[2026, 2030, 2035, 2040])
    _save(fig, folder, "plant_ramp_up")


def drivers(tables, folder):
    t = tables["what_drives_uncertainty"]
    colours = [BLUE, AQUA, PALE_BLUE, ORANGE, PALE_ORANGE]
    fig, ax = plt.subplots(figsize=(10, 3.2))
    for row, year in enumerate(t.index):
        left = 0
        for (cause, value), colour in zip(t.loc[year].items(), colours):
            ax.barh(row, value, left=left, height=0.55, color=colour, edgecolor="white", linewidth=2,
                    label=cause if row == 0 else None)
            if value >= 5:
                ax.text(left + value / 2, row, f"{value:.0f}", ha="center", va="center",
                        color="white" if colour == BLUE else INK)
            left += value
    ax.set(yticks=range(len(t)), yticklabels=t.index, xlim=(0, 100), xticks=[0, 25, 50, 75, 100])
    ax.set_xticklabels(["0", "25", "50", "75", "100%"])
    ax.invert_yaxis()
    ax.grid(False, axis="y")
    ax.tick_params(axis="y", labelcolor=INK)
    ax.legend(loc="upper left", bbox_to_anchor=(-0.01, -0.14), ncols=3, frameon=False, handlelength=1.2, fontsize=10)
    _save(fig, folder, "what_drives_uncertainty")


def ownership(cfg, folder):
    pay = cfg["game"]["after_2030"]
    s = np.linspace(0, 0.5, 251)
    fig, ax = plt.subplots(figsize=(6.4, 3.8))
    ax.plot(100 * s, [game.patience_needed(x, pay) for x in s], color=BLUE)
    for x, dx in ((0, 14), (0.2, 14), (1 / 3, 14)):
        v = game.patience_needed(x, pay)
        ax.plot(100 * x, v, "o", ms=8, color=BLUE, mec="white", mew=2, clip_on=False)
        ax.annotate(f"{v:.2f}", (100 * x, v), xytext=(dx, 6), textcoords="offset points", ha="center", fontweight="bold")
    ax.set(xlim=(0, 50), ylim=(0, 0.6), xticks=[0, 10, 20, 30, 40, 50], yticks=[0, 0.2, 0.4, 0.6],
           xlabel="Share owned in each other, %")
    ax.set_title("Patience needed for cooperation to last (0 = none)")
    _save(fig, folder, "ownership_and_patience")


def value_of_waiting(cfg, folder):
    o = cfg["option"]
    v = np.linspace(0.1, 0.6, 200)
    fig, ax = plt.subplots(figsize=(6.4, 3.8))
    ax.plot(100 * v, [options.worth_needed(o["interest"], o["erosion"], x) for x in v], color=BLUE)
    for x, text in ((o["volatility"], "today"), (o["volatility"] * 2 / 3, "uncertainty cut by a third")):
        y = options.worth_needed(o["interest"], o["erosion"], x)
        ax.plot(100 * x, y, "o", ms=8, color=BLUE, mec="white", mew=2)
        ax.annotate(f"US\\${y:.2f}, {text}", (100 * x, y), xytext=(8, -16), textcoords="offset points", ha="left", fontweight="bold")
    ax.set(xlim=(10, 60), ylim=(1, 2.4), xlabel="Uncertainty, % a year")
    ax.set_title("What a joint plant must be worth for each dollar it costs")
    _save(fig, folder, "value_of_waiting")


def event_study(table, path, size=(6.93, 3.63), dpi=200):
    """Figure 24 of the paper: return beyond the market around seven events."""
    import pandas as pd

    colours = {"Malaysian packaging": BLUE, "Malaysian equipment": AQUA, "Indian chip makers": ORANGE}
    events = list(dict.fromkeys(table["event"]))
    fig, ax = plt.subplots(figsize=size, dpi=dpi)
    for g, (group, colour) in enumerate(colours.items()):
        t = table[table["group"] == group].set_index("event").loc[events]
        y = np.arange(len(events)) + (g - 1) * 0.24
        reach = 1.96 * t["error_pct"]
        ax.hlines(y, t["excess_return_pct"] - reach, t["excess_return_pct"] + reach, color=colour, alpha=0.6, lw=1.7)
        ax.plot(t["excess_return_pct"], y, "o", ms=6.6, color=colour, mec="white", mew=1.2, zorder=3)
        ax.plot([], [], "-o", ms=6.6, lw=1.7, color=colour, label=group)
    ax.axvline(0, color=INK, lw=1)
    names = [f"{e} ({pd.Timestamp(d):%b %Y})" for e, d in table.drop_duplicates("event")[["event", "date"]].values]
    ax.set(yticks=range(len(events)), xticks=[-10, -5, 0, 5, 10, 15], xlim=(-13.5, 17.6), ylim=(len(events) - 0.45, -0.55))
    ax.set_yticklabels(names, color=INK)
    ax.set_xticklabels(["\N{MINUS SIGN}10", "\N{MINUS SIGN}5", "0", "5", "10", "15"])
    ax.set_xlabel("Return beyond the market, %, four trading days, with 95% range")
    ax.tick_params(axis="y", labelsize=8.6, pad=4)
    ax.tick_params(axis="x", labelsize=9.6, pad=5)
    ax.xaxis.label.set_size(9.4)
    for side in ("left", "bottom"):
        ax.spines[side].set(visible=True, color="#c9cdd3")
    ax.grid(False, axis="y")
    ax.grid(True, axis="x")
    fig.legend(loc="lower center", ncols=3, frameon=False, fontsize=8.8, handletextpad=0.7, columnspacing=2.4)
    fig.subplots_adjust(left=0.335, right=0.985, top=0.985, bottom=0.215)
    fig.savefig(path, dpi=dpi)
    plt.close(fig)


def draw_all(cfg, futures, plant_paths, tables, folder):
    folder.mkdir(parents=True, exist_ok=True)
    trade_projection(cfg, futures, folder)
    chance_by_scenario(cfg, tables, folder)
    plant_ramp_up(cfg, plant_paths, folder)
    drivers(tables, folder)
    ownership(cfg, folder)
    value_of_waiting(cfg, folder)
