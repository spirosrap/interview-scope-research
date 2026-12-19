"""V6 study-condition model. See V6_PLAN.md for the frozen specification."""

import numpy as np
from scipy.linalg import solve
from scipy.optimize import minimize
from scipy.spatial.distance import cdist
from scipy.special import expit

import evaluate as v


def design(rows, refs, channels):
    """Use group keys for reference lookup only. Discard both answer keys."""
    ids = {id(r) for r in rows}
    if any(id(r) in ids for pair in refs.values() for r in pair):
        raise ValueError("Answer reused as a reference")

    def blind(r):
        return {"group": r["group"], "x": r["x"]}

    answers = [blind(r) for r in rows]
    context = {g: [blind(r) for r in pair] for g, pair in refs.items()}

    def centered(ch):
        return v.matrix(answers, ch, context, known=False)

    size = v.SIZE[0]
    return [centered(ch) for ch in channels] + [
        np.column_stack((v.matrix(answers, size), centered(size)))
    ]


class Block:
    """Robust scaling and two kernel ridge functions for one signal family."""

    def __init__(self, x, signs):
        finite = np.isfinite(x)
        low = np.where(finite, x, np.inf).min(axis=0)
        high = np.where(finite, x, -np.inf).max(axis=0)
        self.cols = np.flatnonzero(high > low)
        if not len(self.cols):
            return
        valid = np.where(finite[:, self.cols], x[:, self.cols], np.nan)
        q1, self.center, q3 = np.nanpercentile(valid, [25, 50, 75], axis=0)
        spread = (q3 - q1) / 1.349
        self.scale = np.where(spread > 0, spread, np.nanstd(valid, axis=0))
        self.train = self.transform(x)
        d2 = cdist(self.train, self.train, "sqeuclidean")
        self.width = np.median(d2[d2 > 0])
        self.alpha = []
        for k in self.kernels(self.train):
            k.flat[:: len(k) + 1] += 10
            self.alpha.append(solve(k, signs, assume_a="pos"))

    def transform(self, x):
        z = (x[:, self.cols] - self.center) / self.scale
        return np.where(np.isfinite(z), np.clip(z, -3, 3), 0.0)

    def kernels(self, z):
        yield z @ self.train.T / len(self.cols)
        yield np.exp(-cdist(z, self.train, "sqeuclidean") / self.width)

    def predict(self, x):
        if not len(self.cols):
            return np.zeros((len(x), 2))
        return np.column_stack(
            [
                k @ a
                for k, a in zip(
                    self.kernels(self.transform(x)), self.alpha, strict=True
                )
            ]
        )


class Combiner:
    def __init__(self, margins, y):
        self.mean = margins.mean(axis=0)
        self.scale = np.maximum(0.05, margins.std(axis=0))
        z = self.transform(margins)

        def loss(b):
            eta = b[0] + z @ b[1:]
            error = expit(eta) - y
            value = np.sum(np.logaddexp(0, eta) - y * eta) + 5 * (b[1:] @ b[1:])
            grad = np.r_[error.sum(), z.T @ error + 10 * b[1:]]
            return value, grad

        n = z.shape[1]
        fit = minimize(
            loss,
            np.zeros(n + 1),
            method="L-BFGS-B",
            jac=True,
            bounds=[(None, None)] + [(0, None)] * n,
            options={"ftol": 1e-14, "gtol": 1e-9, "maxiter": 1000},
        )
        if not fit.success:
            raise RuntimeError(fit.message)
        self.intercept, self.weights = fit.x[0], fit.x[1:]

    def transform(self, margins):
        return np.clip((margins - self.mean) / self.scale, -3, 3)

    def predict(self, margins):
        return expit(self.intercept + self.transform(margins) @ self.weights)


# The two length kernels occupy the final pair of columns in both input modes.
MODELS = {"v6": slice(None), "v6_no_size": slice(None, -2), "v6_size": slice(-2, None)}


class Formula:
    """Fit using cross-speaker predictions, then refit base models on all training rows."""

    def __init__(self, rows, refs, channels=v.FULL):
        self.channels = channels
        y, groups = v.labels(rows)
        if set(np.unique(y)) != {0, 1}:
            raise ValueError("Require both study conditions")
        xs = design(rows, refs, channels)
        oof = np.full((len(y), 2 * len(xs)), np.nan)
        signs = 2.0 * y - 1
        for tr, te in v.folds(groups, 5):
            if np.isfinite(oof[te]).any():
                raise RuntimeError("Duplicate held-out rows")
            oof[te] = np.column_stack(
                [Block(x[tr], signs[tr]).predict(x[te]) for x in xs]
            )
        if not np.isfinite(oof).all():
            raise RuntimeError("Missing held-out margins")
        self.combiners = {
            name: Combiner(oof[:, cols], y) for name, cols in MODELS.items()
        }
        self.blocks = [Block(x, signs) for x in xs]

    def predict(self, rows, refs):
        xs = design(rows, refs, self.channels)
        margins = np.column_stack(
            [model.predict(x) for model, x in zip(self.blocks, xs, strict=True)]
        )
        return {
            name: self.combiners[name].predict(margins[:, cols])
            for name, cols in MODELS.items()
        }
