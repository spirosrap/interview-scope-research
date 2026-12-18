"""Check main results with sklearn pipelines, independent split loops and direct counting."""

import json
import sys
from pathlib import Path

import numpy as np
from sklearn.impute import SimpleImputer
from sklearn.model_selection import GroupKFold, cross_val_predict
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler

from evaluate import FULL, SEED, SPEECH, labels, logistic, matrix


def split(g, k):
    folds = list(
        GroupKFold(n_splits=k, shuffle=True, random_state=SEED).split(g, groups=g)
    )
    assert all(set(g[a]).isdisjoint(g[b]) for a, b in folds)
    assert sorted(np.concatenate([b for a, b in folds])) == list(range(len(g)))
    return folds


def predict(train, test, channels, ref=None, other=None):
    y, g = labels(train)
    inner, raw = [], []
    for ch in channels:
        x = matrix(train, ch, ref)
        z = matrix(test, ch, other)
        model = make_pipeline(
            SimpleImputer(strategy="median", keep_empty_features=True),
            StandardScaler(),
            logistic(10, True),
        )
        inner.append(
            cross_val_predict(model, x, y, cv=split(g, 4), method="decision_function")
        )
        raw.append(model.fit(x, y).decision_function(z))
    p = (
        logistic(1)
        .fit(np.column_stack(inner), y)
        .predict_proba(np.column_stack(raw))[:, 1]
    )
    return list(zip(p, np.column_stack(raw), strict=True))


def verify(rows, output, result):
    assert len(rows) == len(output) == result["n"]
    assert (
        abs(
            sum((r["y"] - p) ** 2 for r, (p, _) in zip(rows, output)) / len(rows)
            - result["brier"]
        )
        <= 0.00000051
    )
    for rule, margin in (
        ("forced", None),
        ("agreement", 0),
        ("agree80", 0.3),
        ("agree90", 0.4),
    ):
        called = [[], []]
        for r, (p, scores) in zip(rows, output):
            if margin is None or (
                abs(p - 0.5) >= margin and all((p - 0.5) * s > 0 for s in scores)
            ):
                called[int(p >= 0.5)].append(r)
        assert sum(map(len, called)) == result[rule]["calls"]
        assert sum(r["y"] == 0 for r in called[1]) == result[rule]["false_alarms"]
        for k, name in enumerate(("true", "false")):
            a = result[rule][name]
            assert len(called[k]) == a["calls"]
            assert len({r["group"] for r in called[k]}) == a["groups"]
            assert sum(r["y"] == k for r in called[k]) == a["hits"]


def check(folder, d):
    def load(key):
        return json.loads((folder / (key + ".json")).read_text())

    gr = load("gr")
    first = {
        g: min(r["round"] for r in gr if r["group"] == g)
        for g in {r["group"] for r in gr}
    }
    context = {
        g: [r for r in gr if r["group"] == g and r["round"] == n and not r["y"]]
        for g, n in first.items()
    }
    eligible = [r for r in gr if r["originally_eligible"]]
    later = [r for r in eligible if r["round"] != first[r["group"]]]
    assert (len(eligible), len(later)) == (34, 24)
    for key, channels in (("controlled", FULL), ("speech", SPEECH), ("trials", FULL)):
        ref = None
        variant = "absolute"
        if key == "trials":
            rows = [r for r in load("mich") if r["originally_eligible"]]
        else:
            variant = "personal"
            pairs = {}
            for r in load("ctl"):
                if key == "speech" or r["q"].get("face", 0) >= 8:
                    pairs.setdefault((r["group"], r["item"]), []).append(r)
            ref = {
                g: [r for r in pair if not r["y"]]
                for (g, i), pair in pairs.items()
                if i == 1 and len(pair) == 2
            }
            rows = [
                r
                for (g, i), pair in pairs.items()
                if i != 1 and len(pair) == 2 and g in ref
                for r in pair
            ]
        outputs = [None] * len(rows)
        for a, b in split(labels(rows)[1], 5):
            pred = predict(
                [rows[i] for i in a], [rows[i] for i in b], channels, ref, ref
            )
            for i, entry in zip(b, pred, strict=True):
                outputs[i] = entry
        verify(rows, outputs, d[key]["all"][variant])
        if ref:
            subset = [
                (r, o)
                for r, o in zip(rows, outputs)
                if max(q["q"]["duration"] for q in pairs[r["group"], r["item"]])
                <= 1.2 * min(q["q"]["duration"] for q in pairs[r["group"], r["item"]])
            ]
            verify(*zip(*subset), d[key]["matched"][variant])
        target = later if ref else eligible
        verify(
            target,
            predict(rows, target, channels, ref, context if ref else None),
            d[key]["transfer"][variant],
        )
        print(
            f"Verified {key} on {len(rows)} source and {len(target)} transfer answers"
        )


if __name__ == "__main__":
    if not __debug__:
        raise RuntimeError("Verification requires assertions")
    check(Path(sys.argv[1]), json.loads(Path("results.json").read_text()))
