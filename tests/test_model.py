"""Checks that need no downloads. Run with: pytest"""

import numpy as np
import pytest

from chipscenarios import game, load_config, options, plants, risk, scenarios, simulate


@pytest.fixture(scope="module")
def cfg():
    return load_config()


@pytest.fixture(scope="module")
def futures(cfg):
    return simulate.simulate_trade(cfg, n=60_000)


# --- scenario odds -----------------------------------------------------------

def test_partnership_odds_worked_example(cfg):
    odds = scenarios.long_term_odds(cfg["scenarios"]["short_odds"], cfg["scenarios"]["links"])
    assert odds == pytest.approx([0.2428, 0.3500, 0.2420, 0.1652], abs=1e-4)
    assert odds.sum() == pytest.approx(1)


def test_changing_one_odd_keeps_the_rest_in_proportion():
    new = scenarios.set_one([0.42, 0.30, 0.16, 0.12], 2, 0.26)
    assert new.sum() == pytest.approx(1)
    assert new[2] == pytest.approx(0.26)
    assert new[0] / new[1] == pytest.approx(0.42 / 0.30)


def test_outside_pushback_case():
    odds = scenarios.long_term_odds([0.38, 0.28, 0.10, 0.24], [
        [0.32, 0.32, 0.20, 0.16], [0.08, 0.30, 0.48, 0.14], [0.12, 0.50, 0.22, 0.16], [0.15, 0.20, 0.17, 0.48]])
    assert odds == pytest.approx([0.19, 0.30, 0.27, 0.23], abs=0.005)


def test_drawn_paths_follow_the_odds(cfg, futures):
    odds = scenarios.long_term_odds(cfg["scenarios"]["short_odds"], cfg["scenarios"]["links"])
    drawn = np.bincount(futures.long, minlength=4) / len(futures.long)
    assert drawn == pytest.approx(odds, abs=0.01)


def test_odds_that_do_not_add_up_are_refused(tmp_path, cfg):
    text = (load_config.__defaults__[0]).read_text(encoding="utf-8")
    bad = tmp_path / "bad.toml"
    bad.write_text(text.replace("[0.42, 0.30, 0.16, 0.12]", "[0.52, 0.30, 0.16, 0.12]"), encoding="utf-8")
    with pytest.raises(ValueError):
        load_config(bad)


# --- game --------------------------------------------------------------------

def test_cooperation_before_2030_and_rivalry_after(cfg):
    assert game.stable_outcomes(cfg["game"]["before_2030"]) == ["partner_open"]
    assert game.stable_outcomes(cfg["game"]["after_2030"]) == ["alone_guard"]


@pytest.mark.parametrize("share", [0, 0.1, 0.2, 0.3])
def test_patience_matches_the_formula_in_the_paper(cfg, share):
    assert game.patience_needed(share, cfg["game"]["after_2030"]) == pytest.approx((1 - 3 * share) / (2 - 3 * share))


def test_one_third_ownership_ends_the_temptation(cfg):
    assert game.patience_needed(1 / 3, cfg["game"]["after_2030"]) == pytest.approx(0, abs=1e-9)
    assert game.patience_needed(0.5, cfg["game"]["after_2030"]) == 0


# --- plants ------------------------------------------------------------------

def test_delay_worked_example(cfg):
    mean, spread = plants.updated_delay(**cfg["delays"])
    assert mean == pytest.approx(14.3, abs=0.05)
    assert spread == pytest.approx(2.8, abs=0.05)


def test_ramp_up_worked_example():
    units = 48 * plants.share_in_use(np.array([1, 2, 3, 4]), 5.5, 0.76)
    assert units == pytest.approx([4.5, 12.0, 19.5, 25.6], abs=0.06)
    assert plants.share_in_use(-1, 5.5, 0.76) == 0


def test_plants_never_exceed_capacity(cfg):
    p = plants.simulate_plants(cfg, n=5_000)
    assert p["jagiroad"].max() < cfg["plants"]["jagiroad"]["capacity"]
    assert p["dholera"].max() < cfg["plants"]["dholera"]["capacity"]
    assert (np.diff(p["packaging"], axis=1) >= -1e-9).all()


# --- options -----------------------------------------------------------------

def test_waiting_worked_example(cfg):
    o = cfg["option"]
    assert options.worth_needed(o["interest"], o["erosion"], o["volatility"]) == pytest.approx(1.49, abs=0.005)
    assert options.worth_needed(o["interest"], 0.05, o["volatility"]) == pytest.approx(3.43, abs=0.01)


def test_tree_agrees_with_black_scholes():
    args = (1.2, 1.0, 0.07, 0.194, 0.379, 3.5)
    assert options.tree_value(*args, early=False) == pytest.approx(options.black_scholes(*args), rel=2e-3)


def test_tree_agrees_with_simulation():
    args = (1.2, 1.0, 0.07, 0.194, 0.379, 3.5)
    assert options.simulated_value(*args) == pytest.approx(options.tree_value(*args), rel=0.02)


def test_more_uncertainty_raises_the_bar():
    bars = [options.worth_needed(0.07, 0.194, v) for v in (0.1, 0.2, 0.3, 0.4)]
    assert bars == sorted(bars)


# --- trade projections -------------------------------------------------------

def test_same_seed_gives_same_result(cfg):
    a, b = (simulate.simulate_trade(cfg, n=2_000) for _ in range(2))
    assert np.array_equal(a.chips_log, b.chips_log)


def test_changing_the_odds_leaves_world_markets_alone(cfg):
    a = simulate.simulate_trade(cfg, n=2_000)
    b = simulate.simulate_trade(cfg, n=2_000, short_odds=[0.25] * 4)
    assert np.array_equal(a.world_log, b.world_log)
    assert np.array_equal(a.price_log, b.price_log)


@pytest.mark.parametrize("name, year, paper", [
    ("world", 2030, (0.9, 1.6, 3.4)), ("chips", 2027, (2.0, 3.2, 4.9)), ("chips", 2030, (1.4, 2.8, 6.1)),
    ("chips", 2040, (1.0, 3.4, 13.6)), ("palm", 2030, (1.9, 3.1, 4.9)),
])
def test_projections_stay_close_to_table_8(futures, name, year, paper):
    assert futures.range(name, year) == pytest.approx(paper, rel=0.08)


def test_partnership_is_the_only_path_with_better_than_even_odds(futures):
    chances = [futures.chance_chips_exceed_palm(2040, futures.long == k) for k in range(4)]
    assert chances[0] > 0.7
    assert max(chances[1:]) < 0.5


def test_causes_add_up(futures):
    assert sum(simulate.what_drives_uncertainty(futures, 2030).values()) == pytest.approx(1)


def test_holding_both_goods_lowers_the_risk(cfg, futures):
    t = risk.bad_2027(cfg, futures)
    assert t["Both together"][1] < t["Chips and computers"][1] + t["Palm oil"][1]
    assert t["Both together"][1] == pytest.approx(2.04, abs=0.08)


def test_stress_tests_match_table_13(cfg):
    assert list(risk.stress_tests(cfg).values()) == pytest.approx([-0.9, -1.6, -2.45, -1.0, -1.0], abs=0.06)
