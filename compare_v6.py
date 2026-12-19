"""Reproduce the paired V5 vs V6 benchmarks. Only aggregate outputs leave this script."""

import argparse
import json
from pathlib import Path

import numpy as np
from sklearn.metrics import brier_score_loss, confusion_matrix

import calibrate as c
import dialogue
import evaluate as v
import extension
import v6
import verify_v6
import within as w
from within import require

HERE = Path(__file__).resolve().parent
DRAWS = 20_000


def fit(train, refs, channels):
    """Fit once per training set. Apply without adapting to target outcomes."""
    apply = c.fit_maps(train, refs, channels, 1)
    formula = v6.Formula(train, refs, channels)

    def predict(rows, ctx, external=False):
        old = apply(
            c.margins(train, refs, rows, ctx, channels, games=external, audit=True)
        )
        return {
            "v5": old["personalized"],
            "v5_size": old["length"],
            **formula.predict(rows, ctx),
        }

    return predict


def durations(rows, refs):
    """Descriptive timing check only. No timing counts are passed to either fit."""
    pairs = {}
    for r in rows + [a for pair in refs.values() for a in pair]:
        pair = pairs.setdefault((r["item"], r["group"]), {})
        require(r["y"] not in pair, "Duplicate condition")
        pair[r["y"]] = r["q"]["duration"]
    counts = {}
    for (item, _), pair in pairs.items():
        require(set(pair) == {0, 1}, "Missing comparison")
        stats = counts.setdefault(
            f"item_{item}",
            {"pairs": 0, "false_longer": 0, "false_shorter": 0, "similar": 0},
        )
        stats["pairs"] += 1
        stats["false_longer"] += int(pair[1] > pair[0])
        stats["false_shorter"] += int(pair[1] < pair[0])
        stats["similar"] += int(max(pair.values()) <= 1.2 * min(pair.values()))
    return dict(sorted(counts.items()))


def new_cohort(original, previous, additional):
    combined, _ = extension.merge(original, additional)
    seen = {r["group"] for r in original + previous if "face" in r["x"]}
    unseen = [r for r in combined if r["group"] not in seen]
    rows, refs, matched = v.controlled(unseen, True)
    require(
        set(refs).isdisjoint(seen)
        and all(r["group"] in refs and r["item"] > 1 for r in rows)
        and all(r["item"] == 1 for pair in refs.values() for r in pair),
        "Visual test overlap",
    )
    audit = {
        "previously_measured_speakers": len(seen),
        "aligned_recordings": len(additional),
        "unseen_recordings": sum("face" in r["x"] for r in unseen),
        "unseen_speakers": len({r["group"] for r in unseen if "face" in r["x"]}),
        "reference_pairs": len(refs),
    }
    return rows, refs, matched, audit


def paired(y, g, scores):
    """Paired accuracy and Brier differences, resampling people with replacement."""
    groups, ix = np.unique(g, return_inverse=True)
    sizes = np.bincount(ix)
    draws = np.random.default_rng(v.SEED).integers(
        len(groups), size=(DRAWS, len(groups))
    )
    total = sizes[draws].sum(axis=1)

    def interval(delta):
        sums = np.bincount(ix, weights=delta)
        samples = sums[draws].sum(axis=1) / total
        return {
            "difference": round(float(delta.mean()), 6),
            "interval": np.quantile(samples, [0.025, 0.975]).round(6).tolist(),
        }

    v6_hit = ((scores["v6"] > 0.5) == y).astype(int)
    v6_loss = (scores["v6"] - y) ** 2
    out = {}
    for name, p in scores.items():
        if name == "v6":
            continue
        change = v6_hit - ((p > 0.5) == y)
        out[name] = {
            "corrected": int((change == 1).sum()),
            "regressed": int((change == -1).sum()),
            "accuracy": interval(change),
            "brier": interval(v6_loss - (p - y) ** 2),
        }
    return out


def counts(y, g, pred):
    stats = w.decision_counts(y, g, pred)
    matrix = confusion_matrix(y, pred, labels=[0, 1, -1])
    tn, fp, fn, tp = matrix[:2, :2].ravel()
    require(
        stats["abstain"] == matrix[:, 2].sum()
        and stats["calls"] == tn + fp + fn + tp
        and stats["hits"] == tn + tp
        and stats["true"]["hits"] == tn
        and stats["false_alarms"] == fp
        and stats["false"]["hits"] == tp
        and stats["true"]["calls"] == tn + fn,
        "Decision mismatch",
    )
    return {**stats, "missed_false": int(fn)}


def report(rows, scores, mask=None, *, greek=False):
    if mask is None:
        mask = np.ones(len(rows), bool)
    selected = [r for r, included in zip(rows, mask, strict=True) if included]
    y, g = v.labels(selected)
    require(len(set(g)) >= 2, "Too few speakers for aggregate comparison")
    selected_scores = {name: p[mask] for name, p in scores.items()}
    models = {}
    for name, p in selected_scores.items():
        require(p.shape == y.shape and ((p >= 0) & (p <= 1)).all(), "Invalid score")
        forced = (p > 0.5).astype(int)
        selective = np.where((p <= 0.1) | (p >= 0.9), forced, -1)
        brier = float(((y - p) ** 2).mean())
        np.testing.assert_allclose(
            brier, brier_score_loss(y, p, pos_label=1), atol=1e-12
        )
        models[name] = {
            "brier": round(brier, 6),
            "forced": counts(y, g, forced),
            "at_90": counts(y, g, selective),
            "ranking": w.ranking(selected, p, forced, greek),
        }
    return {
        "speakers": len(set(g)),
        "answers": len(y),
        "always_true_hits": int((y == 0).sum()),
        "always_false_hits": int((y == 1).sum()),
        "models": models,
        "v6_minus": paired(y, g, selected_scores),
    }


def reproduce(result):
    """Fail if the V5 comparisons differ from the original published benchmarks."""
    study = json.loads((HERE / "calibration_results.json").read_text())
    games = json.loads((HERE / "dialogue_results.json").read_text())
    expected = {
        k: study[k]
        for k in (
            "primary",
            "expanded",
            "primary_matched",
            "greek",
            "greek_all",
            "speech",
        )
    }
    expected.update(
        {f"dialogue_{k}": games[k]["all_later"] for k in ("four_channel", "speech")}
    )
    for key, old in expected.items():
        current = result[key]
        for field in ("answers", "speakers", "always_true_hits"):
            require(old[field] == current[field], f"Different sample in {key}")
        for name, prior in [("v5", "personalized"), ("v5_size", "length")]:
            stats = current["models"][name]
            for metric, value in old["models"][prior].items():
                if metric == "fifths":
                    continue
                actual = stats[metric]
                if metric in ("forced", "at_90"):
                    actual = {k: n for k, n in actual.items() if k != "missed_false"}
                require(actual == value, f"V5 mismatch in {key} {name} {metric}")


def cross_validate(rows, refs):
    out = {k: np.full(len(rows), np.nan) for k in ("v5", "v5_size", *v6.MODELS)}
    for train, test in v.folds(v.labels(rows)[1], 5):
        predict = fit(*c.subset(rows, refs, train), v.SPEECH)
        for k, p in predict(*c.subset(rows, refs, test)).items():
            require(np.isnan(out[k][test]).all(), "Repeated test predictions")
            out[k][test] = p
    return out


def run(original, previous, additional, greek, english):
    train, base, prior, ctx, masks, _ = extension.split(original, previous)
    require((len(train), len(base)) == (92, 16), "Training cohort changed")
    predict = fit(train, base, v.FULL)
    rows, refs, matched, audit = new_cohort(original, previous, additional)
    scores = predict(rows, refs)
    np.testing.assert_allclose(
        scores["v6"], verify_v6.independent(train, base, rows, refs), atol=1e-6, rtol=0
    )
    audit["training_duration"] = durations(train, base)
    audit["new_duration"] = durations(rows, refs)
    result = {
        "selection": audit,
        "new": report(rows, scores),
        "new_matched": report(rows, scores, matched),
    }
    for item in (2, 3, 4):
        mask = np.array([r["item"] == item for r in rows])
        result[f"new_item_{item}"] = report(rows, scores, mask)
    result.update(reuse(original, greek, english, predict, prior, ctx, masks))
    return result


def reuse(original, greek, english, predict, prior, ctx, masks):
    """Checks on recordings already studied during formula development."""
    result = {}
    old_scores = predict(prior, ctx)
    for name, mask in masks.items():
        result[name] = report(prior, old_scores, mask)

    games, first, tracked = w.greek_targets(greek)
    ix = np.flatnonzero([r["format"] == "pair" for r in games])
    games, first = c.subset(games, first, ix)
    transfer = predict(games, first, external=True)
    result["greek"] = report(games, transfer, tracked[ix], greek=True)
    result["greek_all"] = report(games, transfer, greek=True)

    speech, context, matched = v.controlled(original, False)
    require((len(speech), len(context)) == (1176, 196), "Speech cohort changed")
    speech_scores = cross_validate(speech, context)
    result["speech"] = report(speech, speech_scores)
    result["speech_matched"] = report(speech, speech_scores, matched)
    for mode, model in [
        ("four_channel", predict),
        ("speech", fit(speech, context, v.SPEECH)),
    ]:
        answers, enrollment, _, _ = dialogue.enrollment(
            english, visual=mode == "four_channel", verify=True
        )
        result[f"dialogue_{mode}"] = report(
            answers, model(answers, enrollment, external=True)
        )
    reproduce(result)
    return result


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    for arg in ("original", "previous", "additional", "greek", "english"):
        parser.add_argument(arg, type=Path)
    result = run(
        *(json.loads(p.read_text()) for p in vars(parser.parse_args()).values())
    )
    print(json.dumps(result, indent=2, allow_nan=False))
