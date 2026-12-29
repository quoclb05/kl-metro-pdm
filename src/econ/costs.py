"""Cost of each incident outcome and net benefit vs the LPS status quo (G1 2.5; G3 2.4; G4 3.6).

Acute phase of incident i lasts D_i = e - s hours (compressor at full duty).
Missed: corrective repair, wear over D_i, escalation with probability q_esc.
Detected at L = L_func hours before e: the train is withdrawn T after the alert
(T = T_act, policy a; T = T_eod, policy b), so the exposure is x = clip(D - L + T, 0, D)
and the escalation probability scales with x / D.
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


def detected(p, d, lead, policy="a"):
    t = p["T_act"] if policy == "a" else p["T_eod"]
    x = np.clip(d - lead + t, 0.0, d)
    return ctp(p, policy) + p["C_wear"] * x + p["q_esc"] * (x / d) * escalation(p)


def incident(p, d, lead, policy="a"):
    """Cost of one incident; lead = L_func in hours, NaN if missed."""
    return miss(p, d) if np.isnan(lead) else detected(p, d, lead, policy)


def saving(p, durations, lead_base, lead_det, policy="a"):
    """Sum over incidents of (cost with LPS only - cost with LPS and the detector)."""
    lead = np.fmax(lead_base, lead_det)
    return sum(incident(p, d, lb, policy) - incident(p, d, ld, policy)
               for d, lb, ld in zip(durations, lead_base, lead))


def net_benefit(p, durations, lead_base, lead_det, n_fa, policy="a"):
    """Eq. 3' (G4 3.6): incident savings minus the cost of the detector's own false alarms."""
    return saving(p, durations, lead_base, lead_det, policy) - n_fa * cfa(p, policy)
