"""V5. Compare speaker enrollment methods with group-separated probability fitting."""

import argparse
import json
from pathlib import Path

import numpy as np
from scipy.optimize import minimize
from scipy.special import expit
from sklearn.preprocessing import StandardScaler

import evaluate as v
import extension
import verify_within as verify
import within as w
from within import require

PREDICTORS = {
    "unlabelled": (0,),
    "personalized": (0, 1),
    "direction_only": (1,),
    "truth_only": (2,),
    "length": (3,),
}


def subset(rows, refs, ix):
    chosen = [rows[i] for i in ix]
    return chosen, {r["group"]: refs[r["group"]] for r in chosen}


def reserve(rows, refs, depth):
    """Use complete earlier item pairs as references and remove them from testing."""
    require(depth in (1, 2, 3), "Invalid reference depth")
    pool = {g: list(pair) for g, pair in refs.items()}
    for r in rows:
        require(r["item"] > 1 and r["group"] in pool, "Unexpected study answer")
        if r["item"] <= depth:
            pool[r["group"]].append(r)
    complete = {}
    for g, rr in pool.items():
        keys = {(r["item"], r["y"]) for r in rr}
        require(
            len(keys) == len(rr) and all(r["group"] == g for r in rr),
            "Repeated or misassigned reference",
        )
        if keys == {(j, k) for j in range(1, depth + 1) for k in (0, 1)}:
            complete[g] = rr
    usable = [r for r in rows if r["group"] in complete and r["item"] > depth]
    return usable, {r["group"]: complete[r["group"]] for r in usable}


def margins(train, base, test, context, channels, games=False, audit=False):
    """No scored label or item identifier is passed to a model."""
    if not games:
        require(set(base).isdisjoint(context), "Training and testing share a person")
    field = "round" if games else "item"
    for r in test:
        g = r["group"]
        require(
            all(ref["group"] == g and ref[field] < r[field] for ref in context[g]),
            "Reference leakage",
        )
    query = [{"group": r["group"], "x": r["x"]} for r in test]
    trusted = {g: [r for r in rr if r["y"] == 0] for g, rr in context.items()}
    require(all(trusted.values()), "No truth reference")
    pairs = w.pair_indices(train)

    def design(rows, refs, blocks):
        return np.column_stack([w.enrollment(rows, refs, ch) for ch in blocks])

    scale, coef = w.fit_paired(design(train, base, channels), pairs)
    _, size = w.fit_paired(design(train, base, v.SIZE), pairs)
    widths = [sum(len(v.FIELDS[b].split()) for b in ch) for ch in channels]
    personal = [
        w.personal_contributions(query, context, ch, weights)
        for ch, weights in zip(
            channels, np.split(scale, np.cumsum(widths)[:-1]), strict=True
        )
    ]
    values = np.column_stack(
        [
            design(query, context, channels) @ coef,
            np.mean(personal, axis=0),
            design(query, trusted, channels) @ coef,
            design(query, context, v.SIZE) @ size,
        ]
    )
    require(np.isfinite(values).all(), "Invalid margin")
    if audit:
        for i, model in enumerate(["paired", "personal_direction", "paired", "length"]):
            independent, _ = verify.direct(
                train, base, query, trusted if i == 2 else context, channels, model
            )
            np.testing.assert_allclose(values[:, i], independent, atol=2e-6, rtol=2e-5)
    return values


def reference_fit(x, y, z):
    """Recompute ridge logistic calibration using an explicit likelihood."""
    mean = x.mean(0)
    sd = x.std(0)
    sd[sd < 1e-14] = 1
    train = np.column_stack([np.ones(len(x)), (x - mean) / sd])

    def loss(beta):
        a = train @ beta
        penalty = 10 * beta.copy()
        penalty[0] = 0
        return np.sum(np.logaddexp(0, a) - a * y) + beta @ penalty / 2, train.T @ (
            expit(a) - y
        ) + penalty

    sol = minimize(
        loss, np.zeros(train.shape[1]), jac=True, method="BFGS", options={"gtol": 1e-8}
    )
    require(np.max(np.abs(sol.jac)) < 1e-4, "Reference optimizer failed")
    return expit(sol.x[0] + ((z - mean) / sd) @ sol.x[1:])


def fit_maps(rows, base, channels, depth):
    """Fit probability maps using margins from people outside each inner fit."""
    xs, ys = [], []
    used = set()
    for tr, te in v.folds(v.labels(rows)[1], 5):
        train, ref = subset(rows, base, tr)
        held, ctx = reserve(*subset(rows, base, te), depth)
        require(used.isdisjoint(ctx) and set(ref).isdisjoint(ctx), "Speaker leakage")
        used.update(ctx)
        xs.append(margins(train, ref, held, ctx, channels))
        ys.extend(r["y"] for r in held)
    expected, people = reserve(rows, base, depth)
    require(
        used == set(people) and len(ys) == len(expected), "Missing calibration answers"
    )
    x = np.arcsinh(np.vstack(xs))
    y = np.array(ys)
    require(y.sum() * 2 == len(y), "Missing training pairs")
    maps = {}
    for name, cols in PREDICTORS.items():
        scale = StandardScaler().fit(x[:, cols])
        model = v.logistic(10.0).fit(scale.transform(x[:, cols]), y)
        maps[name] = scale, model

    def apply(raw, *, warmup_only=False):
        z = np.arcsinh(raw)
        results = {}
        for name, cols in PREDICTORS.items():
            if warmup_only and name != "truth_only":
                continue
            scale, model = maps[name]
            features = z.reshape(-1, 1) if warmup_only else z[:, cols]
            p = model.predict_proba(scale.transform(features))[:, 1]
            independent = reference_fit(x[:, cols], y, features)
            np.testing.assert_allclose(p, independent, atol=2e-6, rtol=1e-5)
            results[name] = p
        return results

    return apply


def three_warmups(train, base, warmups, answers):
    """Score an external cohort using exactly three designated truthful prompts.

    Inputs are private features only, with group and prompt keys. The caller
    separates studies and verifies the reference assignments independently.
    No labels for the remaining answers are needed for this computation.
    """
    require(bool(answers) and bool(warmups), "Missing interview data")
    context = {}
    keys = set()
    for collection, is_ref in ((warmups, True), (answers, False)):
        for row in collection:
            require(set(row) == {"group", "prompt", "x"}, "Expected blinded input")
            g, j = row["group"], row["prompt"]
            require(
                (g, j) not in keys
                and isinstance(j, int)
                and j >= 1
                and (j <= 3) == is_ref,
                "Duplicated or misplaced prompt",
            )
            keys.add((g, j))
            if is_ref:
                context.setdefault(g, []).append(row)
    require(
        set(context) == {r["group"] for r in answers}
        and all(len(rr) == 3 for rr in context.values()),
        "Incomplete warm-ups",
    )
    apply = fit_maps(train, base, v.FULL, 3)
    raw, _ = verify.direct(train, base, answers, context, v.FULL, "paired")
    return apply(raw, warmup_only=True)["truth_only"]


def compare(y, g, a, b):
    changes = (a - y) ** 2 - (b - y) ** 2
    ids, number = np.unique(g, return_inverse=True)
    # Resample all observations from a speaker together and keep the two fits paired.
    ix = np.random.default_rng(20261219).integers(len(ids), size=(20000, len(ids)))
    draw = np.bincount(number, weights=changes)[ix].sum(1) / np.bincount(number)[
        ix
    ].sum(1)
    return {
        "difference": round(float(changes.mean()), 6),
        "speaker_interval": np.percentile(draw, [2.5, 97.5]).round(6).tolist(),
    }


def outcomes(rows, predictions, games=False, mask=None):
    if mask is None:
        mask = np.ones(len(rows), bool)
    selected = [r for r, keep in zip(rows, mask, strict=True) if keep]
    y, g = v.labels(selected)
    require(len(y) > 0, "Empty test")
    probs = {name: values[mask] for name, values in predictions.items()}
    probs["constant"] = np.full(len(y), 1 / 3 if games else 0.5)
    report = {
        "answers": len(y),
        "speakers": len(set(g)),
        "false_answers": int(y.sum()),
        "always_true_hits": int((y == 0).sum()),
        "models": {},
    }
    for name, p in probs.items():
        require(len(p) == len(y) and ((p >= 0) & (p <= 1)).all(), "Invalid probability")
        calls = (p > 0.5).astype(int)
        strict = np.where((p >= 0.90) | (p <= 0.10), calls, -1)
        bins = np.minimum(4, (p * 5).astype(int))
        report["models"][name] = {
            "brier": round(float(((p - y) ** 2).mean()), 6),
            "ranking": w.ranking(selected, p, calls, games),
            "forced": w.decision_counts(y, g, calls),
            "at_90": w.decision_counts(y, g, strict),
            "fifths": [
                {
                    "answers": int((bins == j).sum()),
                    "mean_score": round(float(p[bins == j].mean()), 6),
                    "observed": round(float(y[bins == j].mean()), 6),
                }
                if (bins == j).any()
                else None
                for j in range(5)
            ],
        }
    report["personalized_minus"] = {
        n: compare(y, g, probs["personalized"], probs[n])
        for n in ("unlabelled", "constant", "length")
    }
    return report


def speech(rows):
    answers, base, _ = v.controlled(rows, False)
    predictions = {n: np.full(len(answers), np.nan) for n in PREDICTORS}
    for tr, te in v.folds(v.labels(answers)[1], 5):
        train, refs = subset(answers, base, tr)
        test, ctx = subset(answers, base, te)
        apply = fit_maps(train, refs, v.SPEECH, 1)
        out = apply(margins(train, refs, test, ctx, v.SPEECH, audit=True))
        for n, p in out.items():
            require(np.isnan(predictions[n][te]).all(), "Duplicate predictions")
            predictions[n][te] = p
    return outcomes(answers, predictions)


def run(old, additional, greek):
    train, refs, test, context, masks, _ = extension.split(old, additional)
    primary = {r["group"] for r, m in zip(test, masks["primary"], strict=True) if m}
    require(
        (len(train), len(refs), len(primary), len(context)) == (92, 16, 10, 15),
        "Unexpected source cohorts",
    )
    result = {}
    item4 = None
    for k in (1, 2, 3):
        apply = fit_maps(train, refs, v.FULL, k)
        trials, ctx = reserve(test, context, k)
        out = apply(margins(train, refs, trials, ctx, v.FULL, audit=True))
        final = np.array([r["item"] == 4 and r["group"] in primary for r in trials])
        keys = [extension.key(r) for r, m in zip(trials, final, strict=True) if m]
        if k == 1:
            item4 = keys
            require(trials == test and len(keys) == 20, "Different depth-one test")
            for name in ["primary", "expanded", "primary_matched"]:
                result[name] = outcomes(trials, out, mask=masks[name])
            games, first, tracked = w.greek_targets(greek)
            paired = np.array([r["format"] == "pair" for r in games])
            ix = np.flatnonzero(paired)
            games, first = subset(games, first, ix)
            require(
                len(games) == 30 and tracked[ix].sum() == 16, "Unexpected Greek sample"
            )
            transfer = apply(
                margins(train, refs, games, first, v.FULL, games=True, audit=True)
            )
            result["greek"] = outcomes(games, transfer, True, tracked[ix])
            result["greek_all"] = outcomes(games, transfer, True)
        require(keys == item4, "Different targets across enrollment depths")
        result["item4_depth_" + str(k)] = outcomes(trials, out, mask=final)
    result["speech"] = speech(old)
    return result


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    for arg in ["original", "additional", "greek"]:
        parser.add_argument(arg, type=Path)
    data = run(*(json.loads(p.read_text()) for p in vars(parser.parse_args()).values()))
    print(json.dumps(data, indent=2, allow_nan=False))
