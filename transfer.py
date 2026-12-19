"""Frozen V5/V6 comparison on additional game players. Output aggregate results only."""

import argparse
import json
from collections import defaultdict
from pathlib import Path

import numpy as np

import calibrate as c
import compare_v6 as paired
import evaluate as v
import v6
import verify_v6
import verify_within
import within as w
from within import require


def players(rows, cards=False):
    """The private table contains resolved rounds, including references, in video order."""
    people = {}
    previous = {}
    for r in rows:
        g, video = r["group"], r["production"]
        require(
            r["y"] in (0, 1) and isinstance(r["originally_eligible"], bool),
            "Invalid label or tracking flag",
        )
        require(
            previous.get(video, 0) <= r["start"] < r["end"] < r["reveal"],
            "Overlapping clip or reveal",
        )
        previous[video] = r["end"]
        people.setdefault(g, defaultdict(list))[r["round"]].append(r)
    for rounds in people.values():
        require(list(rounds) == sorted(rounds), "Invalid round order")
        require(
            len({r["production"] for part in rounds.values() for r in part}) == 1,
            "Repeated player across productions",
        )
        for part in rounds.values():
            require(len({r["reveal"] for r in part}) == 1, "Inconsistent reveal")
            require(
                len(part) == 1 if cards else sorted(r["y"] for r in part) == [0, 0, 1],
                "Incomplete round",
            )
    return {g: list(rounds.values()) for g, rounds in people.items()}


def split(people, mode):
    """Do any key-dependent allocation here, before the predictors see the data."""
    rng = np.random.default_rng(v.SEED)
    rows, ctx = [], {}
    for g, rounds in people.items():
        first = rounds[0]
        if mode == "later":
            base = first
            targets = [r for part in rounds[1:3] for r in part]
        elif mode == "single":
            truths = [r for r in first if r["y"] == 0]
            require(len(truths) == 2, "Expected two designated truths")
            base = [truths[int(rng.integers(2))]]
            targets = [r for r in first if r is not base[0]]
        elif mode == "picture":
            require(
                len(first) == 1 and first[0]["y"] == 0, "Expected true opening story"
            )
            base = first
            targets = rounds[1] if len(rounds) > 1 else []
        elif mode in ("cards_later", "cards_random"):
            deck = [part[0] for part in rounds]
            by_label = [[r for r in deck if r["y"] == k] for k in (0, 1)]
            if not all(by_label):
                continue
            base = [
                part[0] if mode == "cards_later" else part[int(rng.integers(len(part)))]
                for part in by_label
            ]
            targets = [r for r in deck if all(r is not b for b in base)]
            if mode == "cards_later":
                targets = [
                    r for r in targets if r["round"] > max(b["round"] for b in base)
                ]
        else:
            raise ValueError("Unknown split")
        if targets:
            ctx[g] = base
            rows.extend(targets)
    require(
        all(
            r["group"] in ctx
            and all(r is not b and b["group"] == r["group"] for b in ctx[r["group"]])
            for r in rows
        ),
        "Reference overlap",
    )
    if mode in ("later", "cards_later", "picture"):
        require(
            all(max(b["reveal"] for b in ctx[r["group"]]) < r["start"] for r in rows),
            "Reference not yet resolved",
        )
    return rows, ctx


def one_reference(train, base, channels):
    """Use the published V5 depth-one truth and length maps. No personal direction."""
    apply = c.fit_maps(train, base, channels, 1)
    formula = v6.Formula(train, base, channels)
    pairs = w.pair_indices(train)

    def design(rows, refs, ch):
        return np.column_stack([w.enrollment(rows, refs, b) for b in ch])

    coefs = [
        w.fit_paired(design(train, base, ch), pairs)[1] for ch in (channels, v.SIZE)
    ]

    def predict(rows, ctx):
        require(
            all(len(rr) == 1 and rr[0]["y"] == 0 for rr in ctx.values()),
            "Expected a known true reference",
        )
        query = [{"group": r["group"], "x": r["x"]} for r in rows]
        margins = []
        for ch, name, beta in zip(
            (channels, v.SIZE), ("paired", "length"), coefs, strict=True
        ):
            margin = design(query, ctx, ch) @ beta
            check, _ = verify_within.direct(train, base, query, ctx, channels, name)
            np.testing.assert_allclose(margin, check, atol=2e-6, rtol=2e-5)
            margins.append(margin)
        # Only columns 2 and 3 enter these two fixed single-column maps.
        raw = np.zeros((len(rows), 4))
        raw[:, 2:] = np.column_stack(margins)
        old = apply(raw)
        return {
            "v5_truth": old["truth_only"],
            "v5_size": old["length"],
            **formula.predict(query, ctx),
        }

    return predict


def summary(rows, scores, mask):
    chosen = [r for r, take in zip(rows, mask, strict=True) if take]
    if len({r["group"] for r in chosen}) < 2:
        return None
    out = paired.report(rows, scores, mask, greek=True)
    # With just two players the interval endpoints could expose their individual losses.
    if out["speakers"] == 2:
        for effect in out["v6_minus"].values():
            effect["brier"]["interval"] = None
    y, g = v.labels(chosen)
    videos = np.array([r["production"] for r in chosen])
    out["productions"] = len(set(videos))
    hits = {k: ((p[mask] > 0.5) == y).astype(int) for k, p in scores.items()}
    for k, h in hits.items():
        out["models"][k]["player_mean"] = round(
            float(np.mean([h[g == s].mean() for s in np.unique(g)])), 6
        )
    v5 = "v5" if "v5" in scores else "v5_truth"
    delta = hits["v6"] - hits[v5]
    omissions = [
        float(delta[videos != k].mean())
        for k in set(videos)
        if len(set(g[videos != k])) >= 2
    ]
    out["omit_video_accuracy_difference_range"] = (
        np.round([min(omissions), max(omissions)], 6).tolist()
        if len(omissions) == len(set(videos))
        else None
    )
    return out


def run(original, sources):
    fits = {}
    for mode, ch in (("full", v.FULL), ("speech", v.SPEECH)):
        train, base, _ = v.controlled(original, mode == "full")
        expected = (92, 16) if mode == "full" else (1176, 196)
        require((len(train), len(base)) == expected, "Training cohort changed")
        fits[mode] = (
            train,
            base,
            paired.fit(train, base, ch),
            one_reference(train, base, ch),
        )
    out = {}
    seen = set()
    for lang, source in sources.items():
        people = players(source, cards=lang == "el")
        require(seen.isdisjoint(people), "Duplicate player across languages")
        seen.update(people)
        studies = (
            ("cards_later", "cards_random", "picture")
            if lang == "el"
            else ("later", "single")
        )
        result = {
            "players": len(people),
            "clips": len(source),
            "videos": len({r["production"] for r in source}),
        }
        for name in studies:
            rows, ctx = split(people, name)
            if len(ctx) < 2:
                result[name] = None
                continue
            stats = {}
            for m, (train, base, personal, single) in fits.items():
                if name in ("picture", "single"):
                    scores = single(rows, ctx)
                elif name == "cards_random":
                    # The retrospective split designates its two references as the
                    # enrollment phase, independent of the actual recording order.
                    enroll = {
                        g: [{**b, "round": 0} for b in refs] for g, refs in ctx.items()
                    }
                    scores = personal(
                        [{**r, "round": 1} for r in rows], enroll, external=True
                    )
                else:
                    scores = personal(rows, ctx, external=True)
                if m == "full":
                    np.testing.assert_allclose(
                        scores["v6"],
                        verify_v6.independent(train, base, rows, ctx),
                        atol=1e-6,
                        rtol=0,
                    )
                    stats["tracked"] = summary(
                        rows, scores, np.array([r["originally_eligible"] for r in rows])
                    )
                stats[m] = summary(rows, scores, np.ones(len(rows), bool))
            result[name] = stats
        out[lang] = result
    return out


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    for arg in ("original", "el", "en", "fr"):
        parser.add_argument(arg, type=Path)
    inputs = {
        k: json.loads(p.read_text()) for k, p in vars(parser.parse_args()).items()
    }
    original = inputs.pop("original")
    print(json.dumps(run(original, inputs), indent=2, allow_nan=False))
