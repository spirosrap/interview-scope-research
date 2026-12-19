"""Retrospective V3 training expansion. See V3_REFIT_PLAN.md."""

import argparse
import json
from pathlib import Path

import numpy as np

import compare_v6
import evaluate as v
import extension
import replication
import transfer
import v3_followup as model
from within import require

EXPECTED = {
    "controlled": (54, 120),
    "greek": (9, 16),
    "independent/en": (10, 19),
    "independent/fr": (6, 12),
    "v7/en": (38, 74),
    "v7/pt": (19, 38),
}


def blind(row):
    return {"x": row["x"], "group": row["group"]}


def compare(y, groups, old, new):
    require(
        len(y) > 0
        and set(y) == {0, 1}
        and y.shape == groups.shape == old.shape == new.shape,
        "Invalid paired inputs",
    )
    names, ix = np.unique(groups, return_inverse=True)
    require(len(names) > 1, "Expected multiple speakers")
    draws = np.random.default_rng(v.SEED).integers(
        len(names), size=(compare_v6.DRAWS, len(names))
    )
    sizes = np.bincount(ix)[draws].sum(axis=1)

    def interval(values):
        sums = np.bincount(ix, weights=values)
        samples = sums[draws].sum(axis=1) / sizes
        return {
            "difference": round(float(values.mean()), 6),
            "interval": np.quantile(samples, [0.025, 0.975]).round(6).tolist(),
        }

    def describe(p):
        pred = v.decide(p, np.empty((len(y), 0)), None)
        hits = (pred == y).astype(int)
        loss = (p - y) ** 2
        return (
            {
                "hits": int(hits.sum()),
                "accuracy": v.ratio(hits.sum(), len(y)),
                "false_alarms": int(((pred == 1) & (y == 0)).sum()),
                "misses": int(((pred == 0) & (y == 1)).sum()),
                "brier": round(float(loss.mean()), 6),
            },
            hits,
            loss,
        )

    original, ha, la = describe(old)
    refit, hb, lb = describe(new)
    return {
        "n": len(y),
        "groups": len(names),
        "always_true_hits": int((y == 0).sum()),
        "coverage": 1.0,
        "abstentions": 0,
        "original": original,
        "refit": refit,
        "accuracy_change": interval(hb - ha),
        "brier_change": interval(lb - la),
    }


def passes(results):
    require(set(results) == set(EXPECTED), "Incomplete comparison")
    for name, r in results.items():
        if name in ("controlled", "greek"):
            if (
                r["refit"]["hits"] <= max(r["original"]["hits"], r["always_true_hits"])
                or r["brier_change"]["difference"] >= 0
            ):
                return False
        elif 20 * (r["original"]["hits"] - r["refit"]["hits"]) > r["n"]:
            return False
    return True


def run(root):
    def read(name):
        return json.loads((root / (name + ".json")).read_text())

    raw, extra = read("v2/bench/ctl"), read("controlled-extra/additional")
    combined, _ = extension.merge(raw, extra)
    a, base, _ = v.controlled(raw, True)
    b, expanded, _ = v.controlled(combined, True)
    require(
        (len(a), len(base)) == (92, 16) and set(base) < set(expanded),
        "Invalid training expansion",
    )
    weights = [model.fit(a, base), model.fit(b, expanded)]
    results = {}

    def score(name, rows, refs):
        require(
            set(expanded).isdisjoint(refs) and all(r["group"] in refs for r in rows),
            "Training leak or missing reference",
        )
        clean = list(map(blind, rows))
        context = {g: list(map(blind, rr)) for g, rr in refs.items()}
        scores = [model.predict(w, clean, context)[0] for w in weights]
        result = compare(*v.labels(rows), *scores)
        require(
            (result["original"]["hits"], len(rows)) == EXPECTED[name],
            "Baseline changed: " + name,
        )
        results[name] = result

    held, refs, _, _ = compare_v6.new_cohort(raw, extra, read("v6/additional"))
    score("controlled", held, refs)
    _, _, first = v.greek(read("v2/bench/gr"))
    context, later, eligible, _ = replication.partition(read("newgr/new"), set(first))
    score(
        "greek",
        [
            r
            for r, take in zip(later, eligible, strict=True)
            if take and r["format"] == "pair"
        ],
        context,
    )
    seen = set(first) | set(context)
    for name in ("independent/en", "independent/fr", "v7/en", "v7/pt"):
        people = transfer.players(read(name))
        require(seen.isdisjoint(people), "Repeated player")
        seen.update(people)
        refs = {g: rounds[0] for g, rounds in people.items() if len(rounds) > 1}
        rows = [
            r
            for rounds in people.values()
            for trio in rounds[1:4]
            for r in trio
            if r["originally_eligible"]
        ]
        require(
            all(max(a["reveal"] for a in refs[r["group"]]) < r["start"] for r in rows),
            "Overlapping reference",
        )
        score(name, rows, refs)
    return {
        "training": {
            "original": {"groups": len(base), "n": len(a)},
            "refit": {"groups": len(expanded), "n": len(b)},
        },
        "evaluation": results,
        "eligible_for_further_validation": passes(results),
    }


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("root", type=Path)
    print(json.dumps(run(parser.parse_args().root), indent=2, allow_nan=False))
