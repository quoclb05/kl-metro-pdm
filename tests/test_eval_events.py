"""G2 Table 6: minimal scenarios for the event evaluator."""
import pandas as pd
import pytest

from src.eval.events import evaluate_events, labels_available, pooled_fa_rate

T0, T1 = pd.Timestamp("2020-01-01"), pd.Timestamp("2020-01-11")
IDX = pd.date_range(T0, T1, freq="1min")
S = pd.Timestamp("2020-01-05 12:00")
E = S + pd.Timedelta("6h")
EVENTS = pd.DataFrame({"id": [1], "start": [S], "end": [E]})


def alerts_at(*times):
    a = pd.Series(False, index=IDX)
    a.loc[[pd.Timestamp(t) for t in times]] = True
    return a


def run(alerts, gaps=(), masks=()):
    return evaluate_events(alerts, EVENTS, list(gaps), T0, T1, masks=list(masks))


def test_1_pre_onset():
    ev, _ = run(alerts_at(S - pd.Timedelta("3h")))
    assert ev.outcome[0] == "pre_onset"
    assert ev.L_onset_h[0] == pytest.approx(3)


def test_2_timely_after_onset():
    ev, _ = run(alerts_at(S + pd.Timedelta("30min")))
    assert ev.outcome[0] == "timely"
    assert ev.L_onset_h[0] == pytest.approx(-0.5)
    assert ev.L_func_h[0] == pytest.approx(5.5)


def test_3_late():
    ev, _ = run(alerts_at(E - pd.Timedelta("1h")))
    assert ev.outcome[0] == "late"
    assert not ev.timely[0]


def test_4_missed():
    ev, s = run(alerts_at())
    assert ev.outcome[0] == "missed"
    assert s["n_fa"] == 0


def test_5_merge_episodes():
    t = pd.Timestamp("2020-01-02 10:00")
    _, s = run(alerts_at(t, t + pd.Timedelta("20min")))
    assert s["n_episodes"] == 1


@pytest.mark.parametrize("unit", ["s", "us", "ns"])
def test_5b_merge_any_time_unit(unit):
    t = pd.Timestamp("2020-01-02 10:00")
    a = alerts_at(t, t + pd.Timedelta("20min"), t + pd.Timedelta("2h"))
    a.index = a.index.as_unit(unit)
    _, s = run(a)
    assert s["n_episodes"] == 2


def test_6_false_alarm_rate():
    gap = (pd.Timestamp("2020-01-08"), pd.Timestamp("2020-01-09"))
    _, s = run(alerts_at("2020-01-02 10:00"), gaps=[gap])
    assert s["n_fa"] == 1
    assert s["data_days"] == pytest.approx(9)
    assert s["fa_per_30d"] == pytest.approx(30 / 9)
    assert pooled_fa_rate([s, s]) == pytest.approx(30 * 2 / 18)


def test_7_masked_and_stable_zone():
    mask = (pd.Timestamp("2020-01-02 09:00"), pd.Timestamp("2020-01-02 11:00"))
    gap = (pd.Timestamp("2020-01-03 08:00"), pd.Timestamp("2020-01-03 09:00"))
    a = alerts_at("2020-01-02 10:00", "2020-01-03 09:10")
    ev, s = run(a, gaps=[gap], masks=[mask])
    assert s["n_fa"] == 0
    assert ev.outcome[0] == "missed"


def test_8_buffer_after_event():
    _, s = run(alerts_at(E + pd.Timedelta("3h")))
    assert s["n_fa"] == 0


def test_9_not_evaluable():
    gap = (S - pd.Timedelta("7h"), E + pd.Timedelta("1h"))
    ev, _ = run(alerts_at(), gaps=[gap])
    assert ev.outcome[0] == "not_evaluable"


def test_10_label_delay():
    y = pd.Series(1, index=IDX)
    t, d = pd.Timestamp("2020-01-05 12:00"), "6h"
    got = labels_available(y, t, d)
    assert got.index.max() == t - pd.Timedelta(d)
    assert (got.index <= t - pd.Timedelta(d)).all()


def test_11_onset_not_evaluable_func_ok():
    gap = (S - pd.Timedelta("7h"), S)
    ev, _ = run(alerts_at(S + pd.Timedelta("1h")), gaps=[gap])
    assert ev.outcome[0] == "timely"
    assert pd.isna(ev.L_onset_h[0])
    assert ev.L_func_h[0] == pytest.approx(5)


def test_12_pre_alert_kept_with_low_pre_coverage():
    gap = (S - pd.Timedelta("7h"), S - pd.Timedelta("2h"))
    ev, _ = run(alerts_at(S - pd.Timedelta("1h")), gaps=[gap])
    assert ev.cov_pre[0] < 0.5
    assert ev.outcome[0] == "pre_onset"
    assert ev.L_onset_h[0] == pytest.approx(1)


def test_13_long_pre_alert_flagged():
    a = pd.Series(False, index=IDX)
    a.loc[S - pd.Timedelta("30h"):S + pd.Timedelta("1h")] = True
    ev, s = run(a)
    assert ev.L_onset_h[0] == pytest.approx(6)
    assert ev.long_pre_alert[0]
    assert s["n_fa"] == 0
