"""Online learning with label delay counted from the target time."""
import numpy as np
from river import stream


def release_step(target_t, decision_t, delay):
    """Step at which each label becomes usable: first decision time >= target time + delay."""
    return np.searchsorted(np.asarray(decision_t, dtype="datetime64[ns]"),
                           np.asarray(target_t + delay, dtype="datetime64[ns]"), side="left")


def prequential_delayed(sc, m, X, y, release):
    """Predict each step, then learn only the labels whose release step has come."""
    pred, xs, k = [], [], 0
    for j, (x, _) in enumerate(stream.iter_array(X, y)):
        while k < j and release[k] <= j:
            m.learn_one(xs[k], int(y[k]))
            xs[k] = None
            k += 1
        x_s = sc.transform_one(x)
        p = m.predict_one(x_s)
        pred.append(p if p is not None else 0)
        sc.learn_one(x)
        xs.append(x_s)
    return np.array(pred)
