"""Evaluate selective decisions on labelled feature tables. Only return aggregates."""

import argparse
import inspect
import json
import warnings
from pathlib import Path

import numpy as np
from sklearn.linear_model import LogisticRegression
from sklearn.model_selection import GroupKFold
from sklearn.preprocessing import StandardScaler

SEED = 20261219
FIELDS = {
    "voice": "pitch pitch_span pitch_shift loudness_span loudness_shift voiced_fraction leading_unvoiced breaks_per_sec longest_break break_fraction voicing_shift",
    "language": "rate adjacent_repeat filler hedge repair",
    "face": "brow_span brow_speed brow_shift brow_speech_motion browAsym_span mouth_span mouth_speed mouth_shift mouth_speech_motion smile_span smile_shift lipAsym_span",
    "eyes": "blink_rate blink_duration eye_span eyeAsym_span",
    "head": "yaw_span yaw_speed yaw_shift nod_span nod_speed nod_shift nod_speech_motion roll_span roll_speed",
    "posture": "lean_span lean_speed shoulderRoll_span shoulderRoll_speed headHeight_span",
    "size": "log_duration log_words",
}
SPEECH = (("voice",), ("language",))
FULL = SPEECH + (("face", "eyes"), ("head", "posture"))
SIZE = (("size",),)
RULES = {"forced": None, "agreement": 0.5, "agree80": 0.8, "agree90": 0.9}


def controlled(rows, visual):
    index = {(r["group"], r["item"], r["y"]): r for r in rows}
    if len(index) != len(rows):
        raise ValueError("Duplicated participant, item and condition")
    targets, refs, matched = [], {}, []
    for g in sorted({r["group"] for r in rows}):
        for item in range(1, 5):
            pair = [index[g, item, y] for y in (0, 1)]
            if visual and any("face" not in r["x"] or r["q"]["face"] < 8 for r in pair):
                continue
            if item == 1:
                refs[g] = pair
            elif g in refs:
                d = [r["q"]["duration"] for r in pair]
                if min(d) <= 0 or not np.isfinite(d).all():
                    raise ValueError("Invalid clip duration")
                matched.extend([max(d) <= 1.2 * min(d)] * 2)
                targets.extend(pair)
    return targets, refs, np.array(matched, dtype=bool)


def greek(rows):
    first = {}
    for r in rows:
        g = r["group"]
        first[g] = min(first.get(g, r["round"]), r["round"])
    refs = {
        g: [r for r in rows if r["group"] == g and r["round"] == n]
        for g, n in first.items()
    }
    if any(len(rs) != 3 or sum(r["y"] for r in rs) != 1 for rs in refs.values()):
        raise ValueError("Invalid first round")
    kept = [r for r in rows if r["originally_eligible"]]
    return kept, [r for r in kept if r["round"] > first[r["group"]]], refs


def matrix(rows, blocks, refs=None, known=True):
    def vector(r):
        return [r["x"][b][key] for b in blocks for key in FIELDS[b].split()]

    x = np.array([vector(r) for r in rows], dtype=float)
    if refs is None:
        return x
    center = {}
    ids = {id(r) for r in rows}
    for g in {r["group"] for r in rows}:
        if any(r["group"] != g or id(r) in ids for r in refs[g]):
            raise ValueError("Reference overlap or group mismatch")
        baseline = [vector(r) for r in refs[g] if not known or r["y"] == 0]
        if not baseline:
            raise ValueError("No eligible reference")
        with warnings.catch_warnings():
            warnings.filterwarnings("ignore", "Mean of empty slice")
            center[g] = np.nanmean(np.array(baseline, dtype=float), axis=0)
    return x - np.stack([center[r["group"]] for r in rows])


def folds(groups, k):
    splitter = GroupKFold(n_splits=k, shuffle=True, random_state=SEED)
    for tr, te in splitter.split(groups, groups=groups):
        if set(groups[tr]).intersection(groups[te]):
            raise RuntimeError("Group leakage")
        yield tr, te


def logistic(alpha, balanced=False):
    penalty = (
        {"alpha": alpha}
        if "alpha" in inspect.signature(LogisticRegression).parameters
        else {"C": 1 / alpha}
    )
    return LogisticRegression(
        **penalty,
        solver="lbfgs",
        max_iter=2000,
        tol=1e-9,
        class_weight="balanced" if balanced else None,
    )


def base_score(x, y, test):
    if set(y) != {0, 1}:
        raise ValueError("Each training split must include both labels")
    keep = np.isfinite(x).any(axis=0)
    if not keep.any():
        return np.zeros(len(test))
    train = np.where(np.isfinite(x[:, keep]), x[:, keep], np.nan)
    median = np.nanmedian(train, axis=0)
    train = np.where(np.isfinite(train), train, median)
    query = np.where(np.isfinite(test[:, keep]), test[:, keep], median)
    scaling = StandardScaler().fit(train)
    model = logistic(10.0, True).fit(scaling.transform(train), y)
    return model.decision_function(scaling.transform(query))


def stack(xs, y, groups, query):
    inner = np.full((len(y), len(xs)), np.nan)
    for tr, val in folds(groups, 4):
        for i, x in enumerate(xs):
            inner[val, i] = base_score(x[tr], y[tr], x[val])
    combiner = logistic(1.0).fit(inner, y)
    votes = np.column_stack(
        [base_score(x, y, t) for x, t in zip(xs, query, strict=True)]
    )
    return combiner.predict_proba(votes)[:, 1], votes


def held_out(xs, y, groups):
    p = np.full(len(y), np.nan)
    votes = np.full((len(y), len(xs)), np.nan)
    for tr, te in folds(groups, 5):
        p[te], votes[te] = stack(
            [x[tr] for x in xs], y[tr], groups[tr], [x[te] for x in xs]
        )
    return p, votes


def decide(p, votes, threshold):
    if (
        not np.isfinite(p).all()
        or not np.isfinite(votes).all()
        or ((p < 0) | (p > 1)).any()
    ):
        raise ValueError("Invalid predictions")
    if threshold is None:
        return (p >= 0.5).astype(int)
    yes = (votes > 0).all(axis=1) & (p > 0.5) & (p >= threshold)
    no = (votes < 0).all(axis=1) & (p < 0.5) & (p <= round(1 - threshold, 8))
    return np.select([yes, no], [1, 0], default=-1)


def ratio(a, b):
    return round(int(a) / int(b), 6) if b else None


def interval(correct, total):
    if (total > 0).sum() < 10 or correct.sum() in (0, total.sum()):
        return None
    n = len(total)
    draws = np.random.default_rng(SEED).integers(n, size=(5000, n))
    a, b = correct[draws].sum(1), total[draws].sum(1)
    return np.quantile(a[b > 0] / b[b > 0], [0.025, 0.975]).round(6).tolist()


def describe(y, g, p, votes):
    if not len(y) or not set(y) <= {0, 1}:
        raise ValueError("Expected nonempty binary labels")
    names, idx = np.unique(g, return_inverse=True)

    def counts(take):
        return np.bincount(idx[take], minlength=len(names))

    out = {
        "n": len(y),
        "groups": len(names),
        "actual_false": int(y.sum()),
        "brier": round(float(np.mean((p - y) ** 2)), 6),
    }
    for name, threshold in RULES.items():
        pred = decide(p, votes, threshold)
        called = pred >= 0
        right = counts(pred == y)
        total = counts(called)
        row = {
            "calls": int(total.sum()),
            "abstain": int((~called).sum()),
            "coverage": ratio(total.sum(), len(y)),
            "hits": int(right.sum()),
            "accuracy": ratio(right.sum(), total.sum()),
            "interval": interval(right, total),
            "false_alarms": int(((y == 0) & (pred == 1)).sum()),
            "false_alarm_rate": ratio(((y == 0) & (pred == 1)).sum(), (y == 0).sum()),
        }
        for i, label in enumerate(("true", "false")):
            all_i, ok_i = counts(pred == i), counts((pred == i) & (y == i))
            row[label] = {
                "calls": int(all_i.sum()),
                "hits": int(ok_i.sum()),
                "groups": int((all_i > 0).sum()),
                "precision": ratio(ok_i.sum(), all_i.sum()),
                "interval": interval(ok_i, all_i),
            }
        out[name] = row
    return out


def labels(rows):
    return np.array([r["y"] for r in rows]), np.array([r["group"] for r in rows])


def experiment(source, refs, channels, transfer=None, external_refs=None, matched=None):
    y, g = labels(source)
    result = {"all": {}}
    if matched is not None and matched.any():
        result["matched"] = {}
    if transfer is not None:
        result["transfer"] = {}
    models = (
        ["personal", "unlabelled", "absolute", "size"] if refs else ["absolute", "size"]
    )
    for model in models:

        def design(rows, enrollment, model=model):
            base = enrollment if model in ("personal", "unlabelled") else None
            return [
                matrix(rows, ch, base, model == "personal")
                for ch in (SIZE if model == "size" else channels)
            ]

        xs = design(source, refs)
        p, votes = held_out(xs, y, g)
        result["all"][model] = describe(y, g, p, votes)
        if "matched" in result:
            result["matched"][model] = describe(
                y[matched], g[matched], p[matched], votes[matched]
            )
        if transfer is not None:
            # Corpus-local group IDs may coincide. No target labels enter stack().
            query = design(transfer, external_refs)
            ext = stack(xs, y, g, query)
            result["transfer"][model] = describe(*labels(transfer), *ext)
    return result


def benchmark(folder):
    def read(name):
        return json.loads((folder / (name + ".json")).read_text())

    ctl = read("ctl")
    eligible, later, first = greek(read("gr"))
    mich = [r for r in read("mich") if r["originally_eligible"]]
    out = {}
    for key, channels in (("controlled", FULL), ("speech", SPEECH)):
        rows, refs, matched = controlled(ctl, channels == FULL)
        out[key] = experiment(rows, refs, channels, later, first, matched)
    out["trials"] = experiment(mich, None, FULL, eligible)
    return out


def demo():
    rng = np.random.default_rng(SEED)
    rows = []
    for g in range(16):
        for item in range(1, 5):
            for y in (0, 1):
                x = {
                    b: {k: float(rng.normal()) for k in fields.split()}
                    for b, fields in FIELDS.items()
                }
                rows.append(
                    {
                        "group": g,
                        "item": item,
                        "y": y,
                        "q": {"face": 60, "duration": 5},
                        "x": x,
                    }
                )
    answers, refs, matched = controlled(rows, True)
    return {"synthetic_only": experiment(answers, refs, FULL, matched=matched)}


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    choice = parser.add_mutually_exclusive_group(required=True)
    choice.add_argument(
        "--data", type=Path, help="Private directory with ctl, gr and mich JSON tables"
    )
    choice.add_argument(
        "--demo", action="store_true", help="Run a synthetic smoke test"
    )
    args = parser.parse_args()
    result = demo() if args.demo else benchmark(args.data)
    print(json.dumps(result, indent=2, allow_nan=False))
