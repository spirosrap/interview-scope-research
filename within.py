"""Compare matched-difference models on group-held-out controlled and Greek answers."""

import argparse
import json
import warnings
from collections import defaultdict
from pathlib import Path

import numpy as np

import evaluate as v

EPS = 1e-10
MODELS = ("v3", "paired", "personal_direction", "length")
HERE = Path(__file__).resolve().parent


def require(ok, message):
    if not ok:
        raise ValueError(message)


def enrollment(rows, refs, blocks):
    # Centering precedes zero imputation, so an unavailable measurement casts no vote.
    return np.nan_to_num(v.matrix(rows, blocks, refs, known=False), nan=0.0)


def pair_indices(rows):
    pairs = defaultdict(dict)
    for i, r in enumerate(rows):
        k = (r["group"], r["item"])
        require(r["y"] in (0, 1) and r["y"] not in pairs[k], "Invalid pair")
        pairs[k][r["y"]] = i
    require(
        pairs and all(len(d) == 2 for d in pairs.values()), "Incomplete training pair"
    )
    return np.array([(d[1], d[0]) for d in pairs.values()]).T


def fit_paired(x, pairs):
    # A single unit of weight per item. Mirroring allows an explicit binary fit.
    diff = x[pairs[0]] - x[pairs[1]]
    rms = np.sqrt(np.mean(diff**2, axis=0))
    scale = np.divide(1.0, rms, out=np.zeros_like(rms), where=rms > EPS)
    signed = np.vstack((diff, -diff)) * scale
    y = np.repeat([1, 0], len(diff))
    fit = v.logistic(10.0).set_params(fit_intercept=False)
    fit.fit(signed, y, sample_weight=np.full(len(y), 0.5))
    return scale, fit.coef_[0] * scale


def personal_contributions(rows, refs, blocks, scale):
    # A distinct, privileged branch. Only reference answers have visible labels.
    require(
        not {id(r) for r in rows}.intersection(
            id(a) for vals in refs.values() for a in vals
        ),
        "Enrollment includes scored rows",
    )
    centers = {}
    for g in {r["group"] for r in rows}:
        group = refs[g]
        require(
            all(a["group"] == g for a in group) and {a["y"] for a in group} == {0, 1},
            "Both reference conditions must belong to the target player",
        )
        with warnings.catch_warnings():
            warnings.filterwarnings("ignore", "Mean of empty slice")
            centers[g] = tuple(
                np.nanmean(v.matrix([a for a in group if a["y"] == k], blocks), axis=0)
                for k in (0, 1)
            )
    lo, hi = (np.stack([centers[r["group"]][k] for r in rows]) for k in (0, 1))
    x = v.matrix(rows, blocks)
    values = (x - (hi + lo) / 2) * (hi - lo) * scale**2
    return np.where(np.isfinite(values), values, 0).mean(axis=1)


def score(train, train_ref, target, target_ref, channels):
    """The caller supplies either disjoint folds or a distinct transfer corpus."""
    y, g = v.labels(train)
    sources = [v.matrix(train, ch, train_ref, False) for ch in channels]
    queries = [v.matrix(target, ch, target_ref, False) for ch in channels]
    p, votes = v.stack(sources, y, g, queries)
    results = {"v3": (p - 0.5, votes)}
    pairs = pair_indices(train)
    scale, beta = fit_paired(np.nan_to_num(np.column_stack(sources)), pairs)
    shared, personal = [], []
    j = 0
    for ch, q in zip(channels, queries, strict=True):
        index = slice(j, j + q.shape[1])
        shared.append(np.nan_to_num(q) @ beta[index])
        personal.append(personal_contributions(target, target_ref, ch, scale[index]))
        j += q.shape[1]
    shared = np.column_stack(shared)
    personal = np.column_stack(personal)
    results["paired"] = (shared.sum(axis=1), shared)
    results["personal_direction"] = (personal.mean(axis=1), personal)
    _, coef = fit_paired(enrollment(train, train_ref, ("size",)), pairs)
    size = enrollment(target, target_ref, ("size",)) @ coef
    results["length"] = (size, size[:, None])
    return results


def held_out(rows, refs, channels):
    _, groups = v.labels(rows)
    out = {}
    for tr, te in v.folds(groups, 5):

        def subset(ix):
            return [rows[i] for i in ix], {k: refs[k] for k in set(groups[ix])}

        a, base = subset(tr)
        b, context = subset(te)
        require(set(base).isdisjoint(context), "Speaker overlap")
        for name, (s, z) in score(a, base, b, context, channels).items():
            if name not in out:
                out[name] = (
                    np.full(len(rows), np.nan),
                    np.full((len(rows), z.shape[1]), np.nan),
                )
            out[name][0][te] = s
            out[name][1][te] = z
    return out


def decisions(scores, votes, prior=False):
    if prior:
        return tuple(v.decide(scores + 0.5, votes, t) for t in (None, 0.5))
    forced = (scores > EPS).astype(int)
    agreed = np.select(
        [
            (votes > EPS).all(1) & (scores > EPS),
            (votes < -EPS).all(1) & (scores < -EPS),
        ],
        [1, 0],
        -1,
    )
    return forced, agreed


def decision_counts(y, g, pred):
    called = pred >= 0
    correct = y == pred
    total = int(called.sum())
    hits = int(correct.sum())
    out = {
        "calls": total,
        "hits": hits,
        "abstain": len(y) - total,
        "coverage": v.ratio(total, len(y)),
        "accuracy": v.ratio(hits, total),
        "false_alarms": int(((y == 0) & (pred == 1)).sum()),
    }
    for k, label in enumerate(("true", "false")):
        selected = pred == k
        calls = int(selected.sum())
        hits = int((selected & correct).sum())
        out[label] = {
            "calls": calls,
            "hits": hits,
            "groups": len(np.unique(g[selected])),
            "precision": v.ratio(hits, calls),
            "recall": v.ratio(hits, (y == k).sum()),
        }
    return out


def ranking(rows, scores, pred, games):
    y, g = v.labels(rows)
    diffs = defaultdict(list)
    rounds = defaultdict(list)
    for i, r in enumerate(rows):
        rounds[r["group"], r["round"] if games else r["item"]].append(i)
    for i in np.flatnonzero(y == 1):
        ix = [
            j
            for j in np.flatnonzero((g == g[i]) & (y == 0))
            if games or rows[i]["item"] == rows[j]["item"]
        ]
        if ix:
            diffs[g[i]].extend(scores[i] - scores[ix])
    total = sum(map(len, diffs.values()))
    wins = sum(int((np.array(d) > EPS).sum()) for d in diffs.values())
    ties = sum(int((np.abs(d) <= EPS).sum()) for d in diffs.values())
    points = wins + ties / 2

    def credits(d):
        return sum(1 if x > EPS else 0 if x < -EPS else 0.5 for x in d)

    leave = [
        (points - credits(d)) / (total - len(d))
        for d in diffs.values()
        if len(d) < total
    ]
    out = {
        "pairs": total,
        "wins": wins,
        "ties": ties,
        "credit": points,
        "accuracy": round(points / total, 6) if total else None,
        "comparable_speakers": len(diffs),
        "constant_decisions": sum(len(set(pred[g == k])) == 1 for k in diffs),
        "speaker_mean": round(
            float(np.mean([credits(d) / len(d) for d in diffs.values()])), 6
        )
        if diffs
        else None,
        "omit_one_range": [round(min(leave), 6), round(max(leave), 6)]
        if leave
        else None,
    }
    if games:
        credit = []
        for ix in rounds.values():
            if len(ix) == 3:
                require(y[ix].sum() == 1, "Invalid game")
                top = np.abs(scores[ix] - scores[ix].max()) <= EPS
                credit.append(float(y[ix][top].mean()))
        out.update(complete_rounds=len(credit), top_credit=round(sum(credit), 6))
    return out


def summary(rows, out, mask, games, benchmark=None):
    subset = [r for r, ok in zip(rows, mask, strict=True) if ok]
    y, g = v.labels(subset)
    require(len(y) > 0, "Empty analysis set")
    result = {
        "n": len(y),
        "groups": len(set(g)),
        "actual_false": int(y.sum()),
        "always_true_hits": int((y == 0).sum()),
        "models": {},
    }
    for name, (value, channels) in out.items():
        scores, votes = value[mask], channels[mask]
        require(
            np.isfinite(scores).all() and np.isfinite(votes).all(), "Incomplete scoring"
        )
        if name == "v3" and benchmark is not None:
            original = v.describe(y, g, scores + 0.5, votes)
            require(
                all(benchmark[k] == val for k, val in original.items()),
                "V3 result differs",
            )
        forced, agreed = decisions(scores, votes, name == "v3")
        result["models"][name] = {
            "ranking": ranking(subset, scores, forced, games),
            "forced": decision_counts(y, g, forced),
            "agreement": decision_counts(y, g, agreed),
        }
    return result


def greek_targets(rows):
    _, _, refs = v.greek(rows)
    edge = {k: a[0]["round"] for k, a in refs.items()}
    answers = [r for r in rows if r["round"] > edge[r["group"]]]
    keys = defaultdict(list)
    for r in answers:
        keys[r["group"], r["round"]].append(r["y"])
    require(all(sorted(a) == [0, 0, 1] for a in keys.values()), "Invalid later rounds")
    kept = np.array([r["originally_eligible"] for r in answers], bool)
    return answers, refs, kept


def run(ctl, earlier, later):
    original = json.loads((HERE / "results.json").read_text())
    repeat = json.loads((HERE / "replication.json").read_text())
    result = {}
    for visual, key, channels in [
        (True, "controlled", v.FULL),
        (False, "speech", v.SPEECH),
    ]:
        rows, refs, matched = v.controlled(ctl, visual)
        pred = held_out(rows, refs, channels)
        for part, mask in [("all", np.ones(len(rows), bool)), ("matched", matched)]:
            result[key + "_" + part] = summary(
                rows, pred, mask, False, original[key][part]["unlabelled"]
            )
    source, base, _ = v.controlled(ctl, True)
    for key, table in [("earlier", earlier), ("later", later)]:
        rows, refs, eligible = greek_targets(table)
        pred = score(source, base, rows, refs, v.FULL)
        if key == "earlier":
            result[key] = summary(
                rows,
                pred,
                eligible,
                True,
                original["controlled"]["transfer"]["unlabelled"],
            )
            result[key + "_all"] = summary(rows, pred, np.ones(len(rows), bool), True)
        else:
            pair = np.array([r["format"] == "pair" for r in rows])
            for prefix, mask, bench in [
                ("later", pair, "paired_games"),
                ("expanded", np.ones(len(rows), bool), "all_formats"),
            ]:
                result[prefix] = summary(
                    rows, pred, mask & eligible, True, repeat[bench]["eligible"]
                )
                result[prefix + "_all"] = summary(
                    rows, pred, mask, True, repeat[bench]["all_later"]
                )
    return result


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "original", type=Path, help="Directory with original private feature tables"
    )
    parser.add_argument("later", type=Path, help="Later private Greek table")
    args = parser.parse_args()
    data = run(
        *(
            json.loads(p.read_text())
            for p in (args.original / "ctl.json", args.original / "gr.json", args.later)
        )
    )
    print(json.dumps(data, indent=2, allow_nan=False))
