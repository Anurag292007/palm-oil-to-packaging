"""Reads config/assumptions.toml."""

import tomllib
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
DEFAULT = ROOT / "config" / "assumptions.toml"


def load_config(path=DEFAULT):
    """Return the assumptions as a nested dictionary and check the odds add up."""
    with open(path, "rb") as f:
        cfg = tomllib.load(f)
    sc = cfg["scenarios"]
    if abs(sum(sc["short_odds"]) - 1) > 1e-9:
        raise ValueError("short_odds must add up to 1")
    for name, row in zip(sc["short"], sc["links"]):
        if abs(sum(row) - 1) > 1e-9:
            raise ValueError(f"the links for {name} must add up to 1")
    return cfg


def years(cfg):
    """The projection years, 2027 to 2040, as a list."""
    return list(range(cfg["run"]["first_year"], cfg["run"]["last_year"] + 1))
