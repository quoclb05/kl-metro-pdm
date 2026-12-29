"""Cost of each incident outcome and net benefit vs the LPS status quo (G1 2.5; G3 2.4; G4 3.6).

Acute phase of incident i lasts D_i = e - s hours (compressor at full duty).
Missed: corrective repair, wear over D_i, escalation with probability q_esc.
Detected at L = L_func hours before e: the train is withdrawn T after the alert
(policy a: T = T_act; policy b: time from the alert to the end of service), so the exposure is
x = clip(D - L + T, 0, D) and the escalation probability scales with x / D.
LPS stays in service with or without the new detector: its false alarms cancel out, and the earlier
of the two alerts counts for each incident.
"""
import numpy as np


def cf(p):
    """In-service failure (eq. 1')."""
    pax = p["w_s"] * p["N_on"] * p["D_str"] + p["N_blk"] * p["D_blk"] + p["w_w"] * p["K"] * p["N_trip"] * p["h"]
    return p["VTTS"] * pax + p["C_op"]


def cancel_cost(p, policy):
    """Passenger cost of a planned withdrawal (zero under policy b)."""
    return p["VTTS"] * p["w_w"] * p["K_PM"] * p["N_trip"] * p["h"] if policy == "a" else 0.0


def ctp(p, policy="a"):
    """True alert (eq. 2')."""
    return p["C_PM"] + cancel_cost(p, policy)


def cfa(p, policy="a"):
    """False alarm."""
    return p["C_insp"] + cancel_cost(p, policy)


def escalation(p):
    return cf(p) + p["C_comp"]


def miss(p, d):
    return p["C_corr"] + p["C_wear"] * d + p["q_esc"] * escalation(p)


def hours_to_close(t, start, end):
    """Hours from alert time t to the end of service; 0 if the train is not in service (end < start, past midnight)."""
    h = t.dt.hour + t.dt.minute / 60
    return ((end - h) % 24).where(~h.between(end, start, inclusive="left"), 0.0)


def detected(p, d, lead, t_eod, policy="a"):
    t = p["T_act"] if policy == "a" else t_eod
    x = np.clip(d - lead + t, 0.0, d)
    return ctp(p, policy) + p["C_wear"] * x + p["q_esc"] * (x / d) * escalation(p)


def incident(p, d, alert, policy="a"):
    """Cost of one incident; alert = (L_func, hours to end of service), L_func = NaN if missed."""
    return miss(p, d) if np.isnan(alert[0]) else detected(p, d, *alert, policy)


def first_alert(base, det):
    return base if np.isnan(det[0]) or base[0] >= det[0] else det


def saving(p, durations, base, det, policy="a"):
    """Sum over incidents of (cost with LPS only - cost with LPS and the detector)."""
    return sum(incident(p, d, b, policy) - incident(p, d, first_alert(b, a), policy)
               for d, b, a in zip(durations, base, det))


def net_benefit(p, durations, base, det, n_fa, policy="a"):
    """Eq. 3' (G4 3.6): incident savings minus the cost of the detector's own false alarms."""
    return saving(p, durations, base, det, policy) - n_fa * cfa(p, policy)
