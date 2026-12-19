"""Cross-check V4 with a separate optimizer and nearest-center calculations."""

import json
import sys
from collections import defaultdict
from itertools import product
from pathlib import Path

import numpy as np
from scipy.optimize import minimize
from scipy.special import expit
from sklearn.model_selection import GroupKFold

import evaluate as v
import within as w


def raw(rows, channels):
    return np.array(
        [
            [r["x"][b][f] for ch in channels for b in ch for f in v.FIELDS[b].split()]
            for r in rows
        ],
        float,
    )


def center(x):
    count = np.isfinite(x).sum(0)
    return np.nansum(x, axis=0) / np.where(count, count, np.nan)


def relative(rows, refs, channels):
    ref = {g: center(raw(group, channels)) for g, group in refs.items()}
    return np.nan_to_num(
        raw(rows, channels) - np.vstack([ref[r["group"]] for r in rows])
    )


def direct(train, ref, target, context, channels, model):
    # Use one signed observation per matched pair, not a mirrored design.
    if model == "length":
        channels = v.SIZE
    train_x = relative(train, ref, channels)
    idx = {(r["group"], r["item"], r["y"]): i for i, r in enumerate(train)}
    delta = np.array(
        [train_x[i] - train_x[idx[g, it, 0]] for (g, it, y), i in idx.items() if y]
    )
    rms = np.linalg.norm(delta, axis=0) / np.sqrt(len(delta))
    rms[rms <= 1e-10] = np.inf
    z = delta / rms
    lengths = [sum(len(v.FIELDS[b].split()) for b in ch) for ch in channels]
    if model == "personal_direction":
        # Compare the two distances instead of projecting onto a direction.
        values = {}
        for g, group in context.items():
            values[g] = [
                center(raw([r for r in group if r["y"] == k], channels)) for k in (0, 1)
            ]
        t, f = (np.stack([values[r["group"]][k] for r in target]) for k in (0, 1))
        x = raw(target, channels)
        evidence = np.nan_to_num((((x - t) / rms) ** 2 - ((x - f) / rms) ** 2) / 2)
        op = np.mean
    else:

        def objective(beta):
            s = z @ beta
            return np.logaddexp(0, -s).sum() + 5 * (
                beta @ beta
            ), 10 * beta - z.T @ expit(-s)

        fit = minimize(
            objective,
            np.zeros(z.shape[1]),
            jac=True,
            method="L-BFGS-B",
            options={"ftol": 1e-15, "gtol": 1e-10, "maxiter": 1000},
        )
        if np.linalg.norm(fit.jac, np.inf) > 1e-4:
            raise ValueError("Optimizer did not converge")
        evidence = relative(target, context, channels) / rms * fit.x
        op = np.sum
    votes = np.stack(
        [
            op(block, axis=1)
            for block in np.split(evidence, np.cumsum(lengths)[:-1], axis=1)
        ],
        axis=1,
    )
    return op(votes, axis=1), votes


def count(rows, scores, votes, games, expected):
    y, g = v.labels(rows)
    labels = (scores > 1e-10).astype(int)
    for rule in ("forced", "agreement"):
        calls = labels.copy()
        if rule == "agreement":
            for i, x in enumerate(votes):
                if not (
                    (min(x) > 1e-10 and scores[i] > 1e-10)
                    or (max(x) < -1e-10 and scores[i] < -1e-10)
                ):
                    calls[i] = -1
        stats = expected[rule]
        assert sum(calls >= 0) == stats["calls"]
        assert sum(calls == y) == stats["hits"]
        assert sum((y == 0) & (calls == 1)) == stats["false_alarms"]
        for n, name in enumerate(("true", "false")):
            assert sum(calls == n) == stats[name]["calls"]
            assert sum((calls == n) & (y == n)) == stats[name]["hits"]
            assert len(set(g[calls == n])) == stats[name]["groups"]
    grouped = defaultdict(list)
    blocks = defaultdict(list)
    for i, r in enumerate(rows):
        grouped[g[i] if games else (g[i], r["item"])].append(i)
        if games:
            blocks[g[i], r["round"]].append(i)
    comparisons = defaultdict(list)
    for inds in grouped.values():
        for i, j in product(inds, repeat=2):
            if y[i] == 1 and y[j] == 0:
                d = scores[i] - scores[j]
                comparisons[g[i]].append(0.5 if abs(d) <= 1e-10 else int(d > 0))
    rank = expected["ranking"]
    points = [x for a in comparisons.values() for x in a]
    assert sum(points) == rank["credit"] and len(points) == rank["pairs"]
    assert points.count(0.5) == rank["ties"]
    assert len(comparisons) == rank["comparable_speakers"]
    assert (
        round(float(np.mean([np.mean(x) for x in comparisons.values()])), 6)
        == rank["speaker_mean"]
    )
    assert (
        sum(len(set(labels[g == a])) == 1 for a in comparisons)
        == rank["constant_decisions"]
    )
    if games:
        winners = []
        for inds in blocks.values():
            if len(inds) != 3:
                continue
            best = max(scores[i] for i in inds)
            winners.append(np.mean([y[i] for i in inds if best - scores[i] <= 1e-10]))
        assert (
            len(winners) == rank["complete_rounds"]
            and round(sum(winners), 6) == rank["top_credit"]
        )


def verify(ctl, previous, later, report):
    for visual, k, channels in [
        (True, "controlled", v.FULL),
        (False, "speech", v.SPEECH),
    ]:
        rows, ref, matched = v.controlled(ctl, visual)
        _, g = v.labels(rows)
        for model in w.MODELS[1:]:
            values = np.zeros(len(rows))
            votes = np.zeros((len(rows), 1 if model == "length" else len(channels)))
            for tr, te in GroupKFold(5, shuffle=True, random_state=v.SEED).split(
                g, groups=g
            ):
                assert set(g[tr]).isdisjoint(g[te])
                values[te], votes[te] = direct(
                    [rows[i] for i in tr],
                    ref,
                    [rows[i] for i in te],
                    ref,
                    channels,
                    model,
                )
            count(rows, values, votes, False, report[k + "_all"]["models"][model])
            count(
                [r for r, m in zip(rows, matched, strict=True) if m],
                values[matched],
                votes[matched],
                False,
                report[k + "_matched"]["models"][model],
            )
        print("Checked", k, "across five held-out group folds")
    rows, ref, _ = v.controlled(ctl, True)
    for key, table in [
        ("earlier", previous),
        ("later", [r for r in later if r["format"] == "pair"]),
        ("expanded", later),
    ]:
        codes = {r["group"] for r in table}
        start = {k: min(r["round"] for r in table if r["group"] == k) for k in codes}
        first = {
            k: [r for r in table if r["group"] == k and r["round"] == start[k]]
            for k in codes
        }
        assert all(len(a) == 3 for a in first.values())
        for suffix in ("", "_all"):
            test = [
                r
                for r in table
                if r["round"] > start[r["group"]]
                and (suffix or r["originally_eligible"])
            ]
            for model in w.MODELS[1:]:
                p, z = direct(rows, ref, test, first, v.FULL, model)
                count(test, p, z, True, report[key + suffix]["models"][model])
        print("Checked", key, "with and without tracking filter")


if __name__ == "__main__":
    if not __debug__:
        raise RuntimeError("Run with assertions enabled")
    path = Path(sys.argv[1])
    verify(
        *(
            json.loads(f.read_text())
            for f in (
                path / "ctl.json",
                path / "gr.json",
                Path(sys.argv[2]),
                w.HERE / "within_results.json",
            )
        )
    )
