"""V7 conditional ranking for matched game statements. See V7_PLAN.md."""

import warnings

import numpy as np
from scipy.optimize import minimize
from scipy.special import expit, softmax

import evaluate as v
import v6
import within as w
from within import require


def choice(utilities):
    """One designated false answer per row. No absolute classification."""
    u = np.asarray(utilities, dtype=float)
    require(
        u.ndim == 2 and u.shape[1] in (2, 3) and np.isfinite(u).all(), "Invalid choices"
    )
    return softmax(u, axis=1)


def direction(rows, refs, family, block):
    """Compare the target with the reference contrast on training scales."""
    if not len(block.cols):
        return np.zeros(len(rows))

    def scaled(rows):
        return v.matrix(rows, family)[:, block.cols] / block.scale

    centers, contrasts = {}, {}
    for g in {r["group"] for r in rows}:
        rr = refs[g]
        require(all(r["group"] == g and r["y"] in (0, 1) for r in rr), "Bad enrollment")
        a = scaled(rr)
        y = np.array([r["y"] for r in rr])
        with warnings.catch_warnings():
            warnings.filterwarnings("ignore", "Mean of empty slice")
            centers[g] = np.nanmean(a, axis=0)
            contrasts[g] = (
                np.nanmean(a[y == 1], axis=0) - np.nanmean(a[y == 0], axis=0)
                if len(set(y)) == 2
                else np.zeros(a.shape[1])
            )

    def clean(x):
        return np.where(np.isfinite(x), np.clip(x, -3, 3), 0.0)

    a = clean(scaled(rows) - np.stack([centers[r["group"]] for r in rows]))
    b = clean(np.stack([contrasts[r["group"]] for r in rows]))
    norm = np.linalg.norm(a, axis=1) * np.linalg.norm(b, axis=1)
    return np.divide((a * b).sum(axis=1), norm, out=np.zeros(len(a)), where=norm > 0)


class Rank:
    """Penalized conditional likelihood, one observation per matched item."""

    def __init__(self, margins, pairs):
        self.mean = margins.mean(axis=0)
        self.scale = np.maximum(0.05, margins.std(axis=0))
        z = self.transform(margins)
        diff = z[pairs[0]] - z[pairs[1]]

        def loss(weights):
            a = diff @ weights
            return (
                np.logaddexp(0, -a).sum() + 5 * weights @ weights,
                10 * weights - diff.T @ expit(-a),
            )

        n = diff.shape[1]
        opt = minimize(
            loss,
            np.zeros(n),
            jac=True,
            method="L-BFGS-B",
            bounds=[(0, None)] * n,
            options={"ftol": 1e-14, "gtol": 1e-9, "maxiter": 1000},
        )
        if not opt.success or np.max(np.abs(np.minimum(opt.x, opt.jac))) > 1e-5:
            raise RuntimeError("Ranker did not converge")
        self.weights = opt.x

    def transform(self, x):
        return np.clip((x - self.mean) / self.scale, -3, 3)

    def predict(self, x):
        return self.transform(x) @ self.weights


MODELS = {"v7": slice(None), "v7_no_size": slice(None, -2), "v7_size": slice(-2, None)}


def margins(rows, refs, channels, blocks):
    x = v6.design(rows, refs, channels)
    out = []
    for family, block, a in zip(channels, blocks[:-1], x[:-1], strict=True):
        out.extend((block.predict(a), direction(rows, refs, family, block)))
    out.append(blocks[-1].predict(x[-1]))
    return np.column_stack(out)


class Formula:
    def __init__(self, rows, refs, channels=v.FULL):
        self.channels = channels
        y, g = v.labels(rows)
        self.training = set(g)
        pairs = w.pair_indices(rows)
        xs = v6.design(rows, refs, channels)

        def fit(ix):
            return [v6.Block(x[ix], 2.0 * y[ix] - 1) for x in xs]

        held = np.full((len(y), 3 * len(channels) + 2), np.nan)
        for tr, te in v.folds(g, 5):
            require(np.isnan(held[te]).all(), "Repeated training fold")
            held[te] = margins([rows[i] for i in te], refs, channels, fit(tr))
        require(np.isfinite(held).all(), "Missing training predictions")
        self.ranks = {k: Rank(held[:, c], pairs) for k, c in MODELS.items()}
        self.blocks = fit(slice(None))

    def predict(self, rows, refs):
        require(
            self.training.isdisjoint(r["group"] for r in rows), "Training player reused"
        )
        m = margins(rows, refs, self.channels, self.blocks)
        return {k: self.ranks[k].predict(m[:, c]) for k, c in MODELS.items()}
