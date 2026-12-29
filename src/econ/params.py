"""Load the parameter table and draw Monte Carlo samples."""
import numpy as np
import yaml


def load(path):
    with open(path, encoding="utf-8") as f:
        return yaml.safe_load(f)["params"]


def service_hours(path, site):
    """(start, end) of service, clock hours."""
    with open(path, encoding="utf-8") as f:
        return yaml.safe_load(f)["service_hours"][site]


def draw(spec, n, rng):
    d = spec["dist"]
    if d == "fixed":
        return np.full(n, float(spec["value"]))
    if d == "uniform":
        return rng.uniform(spec["low"], spec["high"], n)
    if d == "triangular":
        return rng.triangular(spec["low"], spec["mode"], spec["high"], n)
    if d == "pert":
        lo, m, hi = spec["low"], spec["mode"], spec["high"]
        a = 1 + 4 * (m - lo) / (hi - lo)
        b = 1 + 4 * (hi - m) / (hi - lo)
        return lo + (hi - lo) * rng.beta(a, b, n)
    if d == "lognormal":
        return spec["median"] * np.exp(np.log(spec["gsd"]) * rng.standard_normal(n))
    if d == "beta":
        return rng.beta(spec["a"], spec["b"], n)
    raise ValueError(f"unknown dist {d}")


def sample(table, site, n, seed=0):
    rng = np.random.default_rng(seed)
    return {k: draw(v[site], n, rng) for k, v in table.items()}


def placeholders(table):
    return [k for k, v in table.items() if v.get("status") == "placeholder"]
