"""Speech ranking on complete game rounds. See V8_PLAN.md."""

import numpy as np
from scipy.optimize import minimize
from scipy.special import log_softmax

import evaluate as v
from within import require

GRID = [(kind, reg) for reg in (400, 100, 25) for kind in ("joint", "relative")]


def midrank(x):
    """Signed midranks in each trio, zero for missing or constant measurements."""
    a = np.asarray(x, float)
    require(a.ndim == 3 and a.shape[1] == 3, "Expected trios")
    gap = a[:, :, None, :] - a[:, None, :, :]
    denom = np.maximum(np.isfinite(a).sum(axis=1, keepdims=True) - 1, 1)
    return ((gap > 0).sum(2) - (gap < 0).sum(2)) / denom


def speech(rows):
    return np.column_stack(
        [v.matrix(rows, ("voice",)), v.matrix(rows, ("language",))[:, 0]]
    )


def design(rows, refs, prior):
    """Target labels, names, order and source metadata are not feature inputs."""
    require(len(rows) > 0 and len(rows) % 3 == 0, "Incomplete trio")
    require(
        not {id(r) for r in rows}.intersection(
            id(r) for rr in refs.values() for r in rr
        ),
        "Repeated reference",
    )
    enrollment = []
    for i in range(0, len(rows), 3):
        trio = rows[i : i + 3]
        g = trio[0]["group"]
        rr = refs[g]
        require(
            len({r["round"] for r in trio}) == 1
            and all(r["group"] == g for r in trio + rr),
            "Mixed group",
        )
        require(
            len({id(r) for r in trio + rr}) == 6
            and sorted(r["y"] for r in rr) == [0, 0, 1]
            and max(r["round"] for r in rr) < trio[0]["round"],
            "Invalid enrollment",
        )
        enrollment.extend(sorted(rr, key=lambda a: a["y"]))
    anchor = speech(enrollment).reshape(-1, 3, 12)
    a = speech(rows).reshape(-1, 3, 12)
    dist = np.abs(a[:, :, None, :] - anchor[:, None, :, :])
    contrast = dist[:, :, :2].mean(2) - dist[:, :, 2]
    median = np.median(anchor, axis=1, keepdims=True)
    unusual = np.abs(a[:, :, None, :] - a[:, None, :, :]).sum(2) / 2
    z = np.asarray(prior, float).reshape(-1, 3, 1)
    require(np.isfinite(z).all() and z.size == len(rows), "Invalid prior")
    x = np.concatenate(
        [
            z.clip(-3, 3),
            midrank(a),
            midrank(np.abs(a - median)),
            midrank(contrast),
            midrank(unusual),
        ],
        axis=2,
    )
    return x - x.mean(axis=1, keepdims=True)


def fit(x, y, groups, config):
    """Whole-trio likelihood with equal weight per production and ridge shrinkage."""
    kind, reg = config
    require(config in GRID or config == ("prior", 0), "Unknown V8 model")
    require(
        x.shape == (len(groups), 3, 49) and np.isfinite(x).all(), "Invalid features"
    )
    require(
        y.shape == x.shape[:2] and np.isin(y, [0, 1]).all() and (y.sum(1) == 1).all(),
        "Invalid training labels",
    )
    _, idx, counts = np.unique(groups, return_inverse=True, return_counts=True)
    weight = len(groups) / len(counts) / counts[idx]
    cols = {"joint": slice(None), "prior": slice(0, 1), "relative": slice(1, None)}[
        kind
    ]
    a = x[:, :, cols]
    scale = np.sqrt(np.r_[2.0, np.full(48, reg)][cols])
    a = a / scale
    alpha = np.ones_like(scale)
    bounds = [(None, None)] * len(alpha)
    if kind != "relative":
        bounds[0] = (0.0, None)

    def loss(b):
        lp = log_softmax(a @ b, axis=1)
        gradient = np.einsum("ntf,nt,n->f", a, np.exp(lp) - y, weight) + alpha * b
        return -weight @ ((lp * y).sum(axis=1)) + 0.5 * (alpha * b) @ b, gradient

    opt = minimize(
        loss,
        np.zeros(len(alpha)),
        method="L-BFGS-B",
        jac=True,
        bounds=bounds,
        options={"gtol": 1e-8, "ftol": 1e-15, "maxiter": 1000, "maxls": 80},
    )
    projected = opt.jac.copy()
    if kind != "relative" and opt.x[0] == 0:
        projected[0] = min(projected[0], 0)
    if not opt.success or np.max(np.abs(projected)) > 1e-4:
        raise RuntimeError((opt.message, np.max(np.abs(projected))))
    beta = np.zeros(49)
    beta[cols] = opt.x / scale
    return beta


def folds(groups):
    for group in np.unique(groups):
        yield groups != group, groups == group


def select(x, y, groups):
    """Production-averaged loss on out-of-production choices."""
    require(len(np.unique(groups)) >= 2, "Need two productions")
    losses = []
    for config in GRID:
        per_video = []
        for train, hold in folds(groups):
            beta = fit(x[train], y[train], groups[train], config)
            lp = log_softmax(x[hold] @ beta, axis=1)
            per_video.append(-np.sum(lp * y[hold]) / hold.sum())
        losses.append(float(np.mean(per_video)))
    return GRID[int(np.argmin(losses))], losses


def develop(x, y, groups):
    """Return nested predictions and the separately chosen final fit."""
    require(len(np.unique(groups)) >= 3, "Need three productions")
    out = np.full(y.shape, np.nan)
    for train, hold in folds(groups):
        config, _ = select(x[train], y[train], groups[train])
        out[hold] = x[hold] @ fit(x[train], y[train], groups[train], config)
    require(np.isfinite(out).all(), "Missing fold")
    config, losses = select(x, y, groups)
    return out, config, losses, fit(x, y, groups, config)
