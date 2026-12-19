"""Independent four-channel V6 calculation using scikit-learn and SLSQP."""

import warnings

import numpy as np
from scipy.optimize import minimize
from scipy.special import expit
from sklearn.kernel_ridge import KernelRidge
from sklearn.model_selection import GroupKFold
from sklearn.preprocessing import RobustScaler

import evaluate as v


def independent(train, base, test, context):
    """Cross-check the full model on a small training sample and held-out answers."""

    def inputs(rows, refs, ch):
        def raw(r):
            return np.array(
                [r["x"][b][f] for b in ch for f in v.FIELDS[b].split()], dtype=float
            )

        values = []
        for r in rows:
            x = raw(r)
            with warnings.catch_warnings():
                warnings.filterwarnings("ignore", "Mean of empty slice")
                diff = x - np.nanmean([raw(a) for a in refs[r["group"]]], axis=0)
            values.append(np.r_[x, diff] if ch == ("size",) else diff)
        return np.array(values)

    y, g = v.labels(train)
    columns = v.FULL + v.SIZE
    xs = [inputs(train, base, ch) for ch in columns]
    query = [inputs(test, context, ch) for ch in columns]

    def compute(tr, targets):
        predictions = []
        for x, q in zip(xs, targets, strict=True):
            keep = [
                j
                for j, col in enumerate(x[tr].T)
                if len(np.unique(col[np.isfinite(col)])) > 1
            ]
            if not keep:
                predictions.extend([np.zeros(len(q)), np.zeros(len(q))])
                continue
            samples = x[tr][:, keep]
            scale = RobustScaler().fit(samples)
            flat = (
                np.diff(np.nanquantile(samples, [0.25, 0.75], axis=0), axis=0)[0] == 0
            )
            scale.scale_[flat] = 1.349 * np.nanstd(samples, axis=0)[flat]

            def robust(a, scaler=scale):
                return np.nan_to_num(np.clip(scaler.transform(a) * 1.349, -3, 3))

            z, t = robust(samples), robust(q[:, keep])
            squared = ((z[None, :, :] - z[:, None, :]) ** 2).sum(axis=2)
            gamma = 1 / np.median(squared[squared > 0])
            for model in [
                KernelRidge(alpha=10 * z.shape[1], kernel="linear"),
                KernelRidge(alpha=10, kernel="rbf", gamma=gamma),
            ]:
                predictions.append(model.fit(z, 2 * y[tr] - 1).predict(t))
        return np.array(predictions).T

    oof = np.empty((len(y), 10))
    splitter = GroupKFold(n_splits=5, shuffle=True, random_state=v.SEED)
    for tr, te in splitter.split(y, groups=g):
        if not set(g[tr]).isdisjoint(g[te]):
            raise AssertionError("Overlapping folds")
        oof[te] = compute(tr, [x[te] for x in xs])
    test_margins = compute(np.arange(len(y)), query)

    def transform(x):
        return np.clip(
            (x - oof.mean(axis=0)) / np.maximum(0.05, oof.std(axis=0)), -3, 3
        )

    z = transform(oof)

    def objective(b):
        return np.logaddexp(0, (1 - 2 * y) * (b[0] + z @ b[1:])).sum() + 5 * np.sum(
            b[1:] ** 2
        )

    result = minimize(
        objective,
        np.zeros(11),
        method="SLSQP",
        bounds=[(None, None)] + [(0, None)] * 10,
        options={"ftol": 1e-12},
    )
    if not result.success:
        raise AssertionError(result.message)
    return expit(result.x[0] + transform(test_margins) @ result.x[1:])
