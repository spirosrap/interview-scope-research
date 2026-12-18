"""Reproduce the selected Greek result, then score new, private game tables once."""

import argparse
import json
from collections import defaultdict
from pathlib import Path

import numpy as np

import evaluate as v
from verify import verify


def check(ok, message):
    if not ok:
        raise ValueError(message)


def partition(rows, old_groups):
    """Return each player's first usable round, later rows and complete-round mask."""
    rounds = defaultdict(list)
    for r in rows:
        check(r["group"] not in old_groups, "Reused participant code")
        check(type(r["originally_eligible"]) is bool, "Invalid eligibility")
        rounds[r["group"], r["round"]].append(r["y"])
    check(
        all(sorted(a) == [0, 0, 1] for a in rounds.values()),
        "Each round requires three designated outcomes",
    )
    _, _, refs = v.greek(rows)
    first = {g: group[0]["round"] for g, group in refs.items()}
    later = [r for r in rows if r["round"] > first[r["group"]]]
    check(
        {r["group"] for r in later} == set(refs),
        "Each player needs a separate later round",
    )
    eligible = np.array([r["originally_eligible"] for r in later], dtype=bool)
    incomplete = {
        (r["group"], r["round"]) for r in later if not r["originally_eligible"]
    }
    complete = np.array([(r["group"], r["round"]) not in incomplete for r in later])
    return refs, later, eligible, complete


def design(rows, refs):
    return [v.matrix(rows, ch, refs, known=False) for ch in v.FULL]


def within_speaker(y, g, p):
    """Exploratory diagnostic. Repeated pair comparisons are dependent."""
    mixed = constant = ties = ordered = pairs = 0
    for group in np.unique(g):
        mask = g == group
        positive = p[mask & (y == 1)]
        negative = p[mask & (y == 0)]
        if not len(positive) or not len(negative):
            continue
        mixed += 1
        constant += int(len(np.unique(p[mask] >= 0.5)) == 1)
        diffs = positive[:, None] - negative[None, :]
        ordered += int((diffs > 0).sum())
        ties += int((diffs == 0).sum())
        pairs += diffs.size
    return {
        "both_classes": mixed,
        "constant_decision": constant,
        "pairs": pairs,
        "false_ranked_higher": ordered,
        "ties": ties,
    }


def extra(y, g, p):
    decisions = p >= 0.5
    hits = y == decisions
    balanced = (
        float(np.mean([hits[y == k].mean() for k in (0, 1)]))
        if len(np.unique(y)) == 2
        else None
    )
    return {
        "always_true_hits": int((y == 0).sum()),
        "always_true_accuracy": v.ratio((y == 0).sum(), len(y)),
        "balanced_accuracy": round(balanced, 6) if balanced is not None else None,
        "equal_speaker_accuracy": round(
            float(np.mean([hits[g == k].mean() for k in np.unique(g)])), 6
        ),
    }


def summarize(rows, outputs, choose):
    subset = [r for r, take in zip(rows, choose, strict=True) if take]
    if not subset:
        return None
    y, g = v.labels(subset)
    p, votes = (x[choose] for x in outputs)
    return v.describe(y, g, p, votes) | extra(y, g, p)


def run(training, previous, fresh, original):
    source, source_refs, _ = v.controlled(training, True)
    xs = design(source, source_refs)
    y, g = v.labels(source)

    def score(target, context):
        return v.stack(xs, y, g, design(target, context))

    _, old_rows, old_refs = v.greek(previous)
    scores = score(old_rows, old_refs)
    old = v.describe(*v.labels(old_rows), *scores)
    check(
        old == original and old["n"] == 24 and old["forced"]["hits"] == 19,
        "Published reference did not reproduce. No new evaluation performed.",
    )
    context, targets, eligible, complete = partition(fresh, set(old_refs))
    check({r["format"] for r in fresh} <= {"pair", "other"}, "Unknown format")
    check(
        all(
            len({r["format"] for r in fresh if r["group"] == code}) == 1
            for code in context
        ),
        "Inconsistent participant format",
    )
    outputs = score(targets, context)
    report = {}
    for key, mask in (
        ("paired_games", np.array([r["format"] == "pair" for r in targets])),
        ("all_formats", np.ones(len(targets), dtype=bool)),
    ):
        report[key] = {
            "reference_statements": 3
            * len({r["group"] for r, k in zip(targets, mask, strict=True) if k}),
            "later_candidates": int(mask.sum()),
            "tracking_excluded": int((mask & ~eligible).sum()),
            "eligible": summarize(targets, outputs, mask & eligible),
            "all_later": summarize(targets, outputs, mask),
            "complete_rounds": summarize(targets, outputs, mask & complete),
        }
    primary = eligible & np.array([r["format"] == "pair" for r in targets])
    y_test, g_test = v.labels(targets)
    long_form = np.array([r["format"] == "pair" for r in targets])
    durations = np.array([r["q"]["duration"] for r in targets])

    def median(mask):
        return round(float(np.median(durations[mask])), 2) if mask.any() else None

    report["diagnostics"] = {
        "old_within_speaker": within_speaker(*v.labels(old_rows), scores[0]),
        "new_within_speaker": within_speaker(
            y_test[primary], g_test[primary], outputs[0][primary]
        ),
        "median_seconds_retained": median(primary),
        "median_seconds_excluded": median(long_form & ~eligible),
    }
    return report


def cross_check(training, fresh, report):
    """Rebuild features and stacked fit using a separate sklearn pipeline."""
    from sklearn.impute import SimpleImputer
    from sklearn.model_selection import cross_val_predict
    from sklearn.pipeline import make_pipeline
    from sklearn.preprocessing import StandardScaler

    from verify import split

    source, source_refs, _ = v.controlled(training, True)
    y, g = v.labels(source)
    refs, targets, eligible, complete = partition(fresh, set())

    def features(rows, ref, ch):
        def raw(r):
            return np.array(
                [r["x"][group][key] for group in ch for key in v.FIELDS[group].split()],
                float,
            )

        data = []
        for r in rows:
            reference = np.stack([raw(q) for q in ref[r["group"]]])
            count = np.isfinite(reference).sum(axis=0)
            center = np.nansum(reference, axis=0) / np.where(count, count, np.nan)
            data.append(raw(r) - center)
        return np.stack(data)

    validation, query = [], []
    for ch in v.FULL:
        x = features(source, source_refs, ch)
        z = features(targets, refs, ch)
        pipe = make_pipeline(
            SimpleImputer(strategy="median", keep_empty_features=True),
            StandardScaler(),
            v.logistic(10, True),
        )
        validation.append(
            cross_val_predict(pipe, x, y, cv=split(g, 4), method="decision_function")
        )
        query.append(pipe.fit(x, y).decision_function(z))
    votes = np.column_stack(query)
    p = v.logistic(1).fit(np.column_stack(validation), y).predict_proba(votes)[:, 1]
    for key in ["paired_games", "all_formats"]:
        for name, mask in (
            ("eligible", eligible),
            ("all_later", np.ones(len(targets), bool)),
            ("complete_rounds", complete),
        ):
            take = [
                i
                for i, r in enumerate(targets)
                if mask[i] and (key == "all_formats" or r["format"] == "pair")
            ]
            if take:
                verify(
                    [targets[i] for i in take],
                    [(p[i], votes[i]) for i in take],
                    report[key][name],
                )


if __name__ == "__main__":
    if not __debug__:
        raise RuntimeError("Verification requires assertions")
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "original", type=Path, help="Private directory holding ctl.json and gr.json"
    )
    parser.add_argument(
        "new", type=Path, help="New private table with format and fresh group codes"
    )
    args = parser.parse_args()
    ctl = json.loads((args.original / "ctl.json").read_text())
    gr = json.loads((args.original / "gr.json").read_text())
    new = json.loads(args.new.read_text())
    expected = json.loads(Path("results.json").read_text())["controlled"]["transfer"][
        "unlabelled"
    ]
    result = run(ctl, gr, new, expected)
    cross_check(ctl, new, result)
    print(json.dumps(result, indent=2, allow_nan=False))
