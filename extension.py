"""Score additional controlled speakers from two private summary tables."""

import argparse
import json
from pathlib import Path

import numpy as np

import evaluate as v
import verify_within as check
import within as w

VISUAL = {"face", "eyes", "head", "posture"}
DRAWS = 20000


def key(r):
    return r["group"], r["item"], r["y"]


def merge(original, extra):
    """Only add visual data. Never change an earlier speaker, answer or feature."""
    old = {key(r): r for r in original}
    w.require(len(old) == len(original), "Duplicate original recording")
    new = {}
    overlap = 0
    for r in extra:
        k = key(r)
        w.require(k in old and k not in new, "Unknown or repeated recording")
        prev = old[k]
        q = r["q"]
        w.require(
            set(r["x"]) == VISUAL
            and set(q) == {"duration", "face", "pose", "samples", "pose_samples"}
            and q["duration"] == prev["q"]["duration"]
            and 0 <= q["face"] <= q["samples"]
            and 0 <= q["pose"] <= q["pose_samples"],
            "Incompatible measurement or audio",
        )
        merged = {**prev, "q": {**prev["q"], **q}, "x": {**prev["x"], **r["x"]}}
        if "face" in prev["x"]:
            w.require(merged == prev, "Visual overlap differs")
            overlap += 1
        new[k] = merged
    return [new.get(key(r), r) for r in original], overlap


def split(original, extra):
    train, refs, _ = v.controlled(original, True)
    combined, overlap = merge(original, extra)
    prior = {r["group"] for r in original if "face" in r["x"]}
    remaining = [r for r in combined if r["group"] not in refs]
    test, context, matched = v.controlled(remaining, True)
    w.require(
        set(refs).isdisjoint(context)
        and all(r["group"] in context and r["item"] > 1 for r in test)
        and all(r["item"] == 1 for pair in context.values() for r in pair),
        "Test, training or reference overlap",
    )
    primary = np.array([r["group"] not in prior for r in test], bool)
    masks = {
        "primary": primary,
        "primary_matched": primary & matched,
        "expanded": np.ones(len(test), bool),
        "expanded_matched": matched,
    }
    counts = {
        "original_visual": sum("face" in r["x"] for r in original),
        "additional_window_records": len(extra),
        "overlap": overlap,
        "added_visual": len(extra) - overlap,
        "old_speakers_with_visual": len(prior),
        "training_speakers": len(refs),
        "training_answers": len(train),
        "nontraining_speakers_with_visual": len(
            {r["group"] for r in remaining if "face" in r["x"]}
        ),
        "nontraining_speakers_with_reference": len(context),
    }
    return train, refs, test, context, masks, counts


def intervals(rows, paired, length):
    """Resample the same speakers for all measures and both models."""
    y, groups = v.labels(rows)
    false, true = w.pair_indices(rows)
    pred = (paired > w.EPS).astype(int)

    def credit(x):
        diff = x[false] - x[true]
        return np.where(np.abs(diff) <= w.EPS, 0.5, diff > w.EPS)

    ranks, control = credit(paired), credit(length)
    totals = []
    for group in np.unique(groups):
        ans, pairs = groups == group, groups[false] == group
        correct = ans & (pred == y)
        totals.append(
            [
                ans.sum(),
                correct.sum(),
                ranks[pairs].sum(),
                control[pairs].sum(),
                (ans & ((length > w.EPS) == y)).sum(),
                (ans & (pred == 0)).sum(),
                (correct & (pred == 0)).sum(),
            ]
        )
    draws = np.random.default_rng(20261219).integers(
        len(totals), size=(DRAWS, len(totals))
    )
    all_counts = np.asarray(totals)
    # First row gives the observed point estimate, followed by bootstrap samples.
    n, hits, wins, base_wins, base_hits, t, t_hits = np.vstack(
        (all_counts.sum(0), all_counts[draws].sum(1))
    ).T
    with np.errstate(invalid="ignore"):
        stats = {
            "ranking": wins * 2 / n,
            "accuracy": hits / n,
            "precision_true": t_hits / t,
            "precision_false": (hits - t_hits) / (n - t),
            "ranking_minus_length": (wins - base_wins) * 2 / n,
            "accuracy_minus_length": (hits - base_hits) / n,
        }
    result = {}
    for name, a in stats.items():
        boot = a[1:][np.isfinite(a[1:])]
        result[name] = {
            "estimate": round(float(a[0]), 6) if np.isfinite(a[0]) else None,
            "interval": np.percentile(boot, [2.5, 97.5]).round(6).tolist()
            if len(boot)
            else None,
            "undefined_draws": DRAWS - len(boot),
        }
    return result


def run(original, extra):
    w.require(__debug__, "Enable assertion checks for the independent verifier")
    train, refs, test, context, masks, audit = split(original, extra)
    w.require(
        len(original) == 1568
        and len(train) == 92
        and len(refs) == 16
        and audit["original_visual"] == 145,
        "Expected original V4 controlled cohort",
    )
    w.require(masks["primary"].any(), "No new visual speakers")
    # Keep condition labels out of the scoring interface for all target answers.
    blind = [{k: r[k] for k in ("group", "x")} for r in test]
    predictions = w.score(train, refs, blind, context, v.FULL)
    direct = {
        model: check.direct(train, refs, blind, context, v.FULL, model)
        for model in ("paired", "personal_direction", "length")
    }
    result = {"audit": audit, "bootstrap_draws": DRAWS}
    for name, mask in masks.items():
        if not mask.any():
            result[name] = None
            continue
        rows = [r for r, use in zip(test, mask, strict=True) if use]
        report = w.summary(test, predictions, mask, False)
        for model, (s, votes) in direct.items():
            check.count(rows, s[mask], votes[mask], False, report["models"][model])
        ci = intervals(
            rows, predictions["paired"][0][mask], predictions["length"][0][mask]
        )
        primary = report["models"]["paired"]
        for k, expected in [
            ("ranking", primary["ranking"]["accuracy"]),
            ("accuracy", primary["forced"]["accuracy"]),
            ("precision_true", primary["forced"]["true"]["precision"]),
            ("precision_false", primary["forced"]["false"]["precision"]),
        ]:
            w.require(ci[k]["estimate"] == expected, "Bootstrap point estimate differs")
        result[name] = {**report, "paired_intervals": ci}
    return result


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("original", type=Path)
    parser.add_argument("additional", type=Path)
    args = parser.parse_args()
    print(
        json.dumps(
            run(
                json.loads(args.original.read_text()),
                json.loads(args.additional.read_text()),
            ),
            indent=2,
            allow_nan=False,
        )
    )
