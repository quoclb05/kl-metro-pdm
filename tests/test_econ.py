import numpy as np
import pandas as pd

from src.econ import costs, params

TABLE = {"x": {"porto": {"dist": "pert", "low": 1, "mode": 2, "high": 5}},
         "y": {"porto": {"dist": "fixed", "value": 3}}}


MISSED = (np.nan, np.nan)


def base(n=1):
    one = np.ones(n)
    return {k: v * one for k, v in dict(VTTS=10, w_s=2, w_w=2, N_on=100, N_trip=200, h=0.1, D_str=0.5,
                                        N_blk=500, D_blk=0.2, K=5, K_PM=2, T_act=2, C_op=5000,
                                        C_corr=1000, C_PM=800, C_insp=200, C_wear=20, C_comp=20000,
                                        q_esc=0.3).items()}


def test_sample_bounds_and_seed():
    a = params.sample(TABLE, "porto", 10_000, seed=1)
    b = params.sample(TABLE, "porto", 10_000, seed=1)
    assert np.array_equal(a["x"], b["x"]) and a["x"].min() >= 1 and a["x"].max() <= 5
    assert np.all(a["y"] == 3)


def test_unit_costs():
    p = base()
    assert np.isclose(costs.cf(p), 10 * (2 * 100 * 0.5 + 500 * 0.2 + 2 * 5 * 200 * 0.1) + 5000)
    assert np.isclose(costs.ctp(p, "a"), 800 + 10 * 2 * 2 * 200 * 0.1)
    assert np.isclose(costs.ctp(p, "b"), 800) and np.isclose(costs.cfa(p, "b"), 200)


def test_earlier_alert_costs_less():
    p, d = base(), 10.0
    late, early = costs.incident(p, d, (3.0, 8)), costs.incident(p, d, (9.0, 8))
    assert early < late < costs.incident(p, d, MISSED) + costs.ctp(p)
    assert np.isclose(costs.incident(p, d, (d + 2, 8)), costs.ctp(p))  # alert before onset: no exposure


def test_net_benefit_sign():
    p = base()
    nb = costs.net_benefit(p, [10.0], [MISSED], [(8.0, 8)], n_fa=0)
    assert nb > 0
    assert np.isclose(costs.net_benefit(p, [10.0], [(8.0, 8)], [(8.0, 8)], n_fa=3), -3 * costs.cfa(p))


def test_lps_stays_in_service():
    p = base()
    assert np.isclose(costs.net_benefit(p, [10.0], [(3.0, 8)], [MISSED], n_fa=0), 0)  # LPS still catches it
    assert np.isclose(costs.net_benefit(p, [10.0], [(3.0, 8)], [(1.0, 8)], n_fa=0), 0)  # LPS alerts first


def test_hours_to_close():
    t = pd.Series(pd.to_datetime(["2020-05-29 23:30", "2020-04-18 00:30", "2020-07-15 13:00", "2020-06-05 04:00"]))
    assert np.allclose(costs.hours_to_close(t, 6, 1), [1.5, 0.5, 12, 0])  # 04:00: not in service


def test_policy_b_withdraws_at_end_of_service():
    p = base()
    assert costs.incident(p, 10.0, (9.0, 1), "b") < costs.incident(p, 10.0, (9.0, 6), "b")
