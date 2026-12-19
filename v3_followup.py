"""Unchanged V3 on additional held-out speakers. See V3_FOLLOWUP_PLAN.md."""

import argparse
import json
from pathlib import Path

import numpy as np
from scipy.special import expit
from sklearn.preprocessing import StandardScaler

import compare_v6
import evaluate as v
import replication
import transfer
from within import require


def fit(train, context):
    """Numeric form of the original unlabelled stack, with no training rows retained."""
    xs = replication.design(train, context)
    y, g = v.labels(train)
    inner = np.empty((len(y), len(xs)))
    params = {}
    for i, x in enumerate(xs):
        for a, b in v.folds(g, 4):
            inner[b, i] = v.base_score(x[a], y[a], x[b])
        keep = np.isfinite(x).any(axis=0)
        require(keep.any(), "Missing training channel")
        z = np.where(np.isfinite(x[:, keep]), x[:, keep], np.nan)
        median = np.nanmedian(z, axis=0)
        z = np.where(np.isfinite(z), z, median)
        scale = StandardScaler().fit(z)
        model = v.logistic(10.0, True).fit(scale.transform(z), y)
        params[f"cols{i}"] = np.flatnonzero(keep)
        params[f"median{i}"] = median
        params[f"center{i}"] = scale.mean_
        params[f"scale{i}"] = scale.scale_
        params[f"linear{i}"] = np.r_[model.intercept_, model.coef_[0]]
    combiner = v.logistic(1.0).fit(inner, y)
    params["stack"] = np.r_[combiner.intercept_, combiner.coef_[0]]
    return params


def predict(params, rows, refs):
    """The scoring path sees only group membership and input measurements."""
    votes = []
    for i, x in enumerate(replication.design(rows, refs)):
        z = x[:, params[f"cols{i}"]]
        z = np.where(np.isfinite(z), z, params[f"median{i}"])
        z = (z - params[f"center{i}"]) / params[f"scale{i}"]
        b = params[f"linear{i}"]
        votes.append(z @ b[1:] + b[0])
    votes = np.column_stack(votes)
    b = params["stack"]
    return expit(votes @ b[1:] + b[0]), votes


def selective(p, votes):
    require(votes.shape == (len(p), 4), "Four votes required")
    return np.select(
        [
            (p >= 0.60) & ((votes > 0).sum(1) >= 3),
            (p <= 0.40) & ((votes < 0).sum(1) >= 3),
        ],
        [1, 0],
        default=-1,
    )


def summarize(rows, p, votes):
    if len({r["group"] for r in rows}) < 2:
        return None
    y, g = v.labels(rows)
    out = v.describe(y, g, p, votes)
    out["always_true_hits"] = int((y == 0).sum())
    _, ix = np.unique(g, return_inverse=True)

    def counts(mask):
        return np.bincount(ix[mask], minlength=int(ix.max()) + 1)

    for rule in list(v.RULES) + ["three_at_60"]:
        d = (
            selective(p, votes)
            if rule == "three_at_60"
            else v.decide(p, votes, v.RULES[rule])
        )
        calls = int((d >= 0).sum())
        hits = int((d == y).sum())
        if rule == "three_at_60":
            out[rule] = {
                "calls": calls,
                "abstain": len(y) - calls,
                "hits": hits,
                "accuracy": v.ratio(hits, calls),
                "coverage": v.ratio(calls, len(y)),
                "false_alarms": int(((d == 1) & (y == 0)).sum()),
                "interval": v.interval(counts(d == y), counts(d >= 0)),
            }
            for code, label in enumerate(("true", "false")):
                n = int((d == code).sum())
                ok = int(((d == code) & (d == y)).sum())
                out[rule][label] = {"calls": n, "hits": ok, "precision": v.ratio(ok, n)}
        out[rule]["misses"] = int(((d == 0) & (y == 1)).sum())
        require(
            hits + out[rule]["false_alarms"] + out[rule]["misses"] == calls,
            "Bad counts",
        )
    return out


def run(root):
    def read(name):
        return json.loads((root / (name + ".json")).read_text())

    raw = read("v2/bench/ctl")
    train, base, _ = v.controlled(raw, True)
    require((len(train), len(base)) == (92, 16), "Changed training cohort")
    params = fit(train, base)
    xs = replication.design(train, base)
    y, g = v.labels(train)

    def check(rows, refs):
        def blind(r):
            return {"x": r["x"], "group": r["group"]}

        clean = [blind(r) for r in rows]
        context = {k: [blind(r) for r in rr] for k, rr in refs.items()}
        out = predict(params, clean, context)
        original = v.stack(xs, y, g, replication.design(clean, context))
        for a, b in zip(out, original, strict=True):
            np.testing.assert_allclose(a, b, atol=1e-10, rtol=0)
        return out

    _, earlier, first = v.greek(read("v2/bench/gr"))
    old = summarize(earlier, *check(earlier, first))
    require((old["forced"]["hits"], old["n"]) == (19, 24), "Greek original changed")
    ctx, later, eligible, _ = replication.partition(read("newgr/new"), set(first))
    primary = [
        r
        for r, take in zip(later, eligible, strict=True)
        if take and r["format"] == "pair"
    ]
    new = summarize(primary, *check(primary, ctx))
    require((new["forced"]["hits"], new["n"]) == (9, 16), "Greek replication changed")
    controlled, refs, _, _ = compare_v6.new_cohort(
        raw, read("controlled-extra/additional"), read("v6/additional")
    )
    require(set(base).isdisjoint(refs), "Reused training participant")
    results = {"controlled": summarize(controlled, *check(controlled, refs))}
    seen = set(first) | set(ctx)
    for name in ("independent/en", "independent/fr", "v7/en", "v7/pt"):
        people = transfer.players(read(name))
        require(seen.isdisjoint(people), "Repeated game player")
        seen.update(people)
        refs = {k: rounds[0] for k, rounds in people.items() if len(rounds) > 1}
        rows = [r for rounds in people.values() for trio in rounds[1:4] for r in trio]
        require(
            all(max(a["reveal"] for a in refs[r["group"]]) < r["start"] for r in rows),
            "Overlapping context",
        )
        p, votes = check(rows, refs)
        keep = np.array([r["originally_eligible"] for r in rows], dtype=bool)
        tracked = [r for r, take in zip(rows, keep, strict=True) if take]
        results[name] = {
            "all": summarize(rows, p, votes),
            "tracked": summarize(tracked, p[keep], votes[keep]),
        }
    return results


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("tables", type=Path)
    print(json.dumps(run(parser.parse_args().tables), allow_nan=False, indent=2))
