"""External transfer of frozen V5 mappings to the Box of Lies dialogue study."""

import argparse
import itertools
import json
from collections import defaultdict
from pathlib import Path

import numpy as np

import calibrate as c
import evaluate as v
from within import require


def eligible(q, visual, verify):
    tracked = q["visible"] >= 3 and q["face"] >= 8 and q["pose"] >= 3
    return (not visual or tracked) and (not verify or q["matched"])


def enrollment(source, visual, verify):
    """A guest contributes targets only after one eligible example of each class."""
    guests = defaultdict(list)
    for r in source:
        require(r["y"] in (0, 1) and 0 <= r["start"] < r["end"], "Invalid interval")
        guests[r["group"]].append(r)
    audit = {
        "candidate_guests": len(guests),
        "intervals": len(source),
        "eligible_intervals": 0,
        "without_both_references": 0,
        "no_later_target": 0,
        "discarded_before_cutoff": 0,
        "reserved": 0,
    }
    refs, targets, later = {}, [], []
    for g, utterances in guests.items():
        utterances.sort(key=lambda r: (r["part"], r["start"]))
        for a, b in itertools.pairwise(utterances):
            require(
                a["turn"] <= b["turn"]
                and (a["part"] != b["part"] or a["end"] <= b["start"]),
                "Overlapping or out-of-order utterances",
            )
        first = {}
        remaining = []
        for j, r in enumerate(utterances, 1):
            if not eligible(r["q"], visual, verify):
                continue
            audit["eligible_intervals"] += 1
            # Ordering is per utterance. One comparison pool per guest for w.ranking.
            tagged = {**r, "round": j, "item": 1}
            if len(first) < 2:
                first.setdefault(r["y"], tagged)
                audit["discarded_before_cutoff"] += 1
            else:
                remaining.append(tagged)
        if not remaining:
            audit[
                "without_both_references" if len(first) < 2 else "no_later_target"
            ] += 1
            continue
        refs[g] = list(first.values())
        edge = max(r["turn"] for r in refs[g])
        audit["reserved"] += 2
        audit["discarded_before_cutoff"] -= 2
        targets.extend(remaining)
        later.extend([r["turn"] > edge for r in remaining])
    require(
        audit["eligible_intervals"]
        == audit["reserved"] + audit["discarded_before_cutoff"] + len(targets),
        "Invalid sample accounting",
    )
    return targets, refs, np.array(later, bool), audit


def evaluate(rows, probs, mask):
    chosen = [r for r, ok in zip(rows, mask, strict=True) if ok]
    if len({r["group"] for r in chosen}) < 2:
        return None
    # The game has no fixed ratio per turn. Use 0.5, never an empirical test prior.
    report = c.outcomes(rows, probs, games=False, mask=mask)
    # A score bin with a single answer would reveal that answer's score.
    for metrics in report["models"].values():
        del metrics["fifths"]
    report["always_false_hits"] = report["false_answers"]
    for key, values in probs.items():
        y = np.array([int(r["y"]) for r in chosen])
        p = values[mask]
        stats = report["models"][key]
        require(
            round(float((p - y) @ (p - y) / len(y)), 6) == stats["brier"],
            "Loss check failed",
        )
        for rule, selected in [
            ("forced", np.ones(len(y), bool)),
            ("at_90", (p <= 0.1) | (p >= 0.90)),
        ]:
            calls = (p > 0.5).astype(int)
            s = stats[rule]
            require(
                s["calls"] == int(selected.sum())
                and s["hits"] == int((selected & (calls == y)).sum()),
                "Decision check failed",
            )
            require(
                s["false_alarms"] == int((selected & (calls == 1) & (y == 0)).sum()),
                "Error check failed",
            )
    return report


def run(study, dialogue):
    result = {}
    for visual, channels, model in [
        (True, v.FULL, "four_channel"),
        (False, v.SPEECH, "speech"),
    ]:
        tr, base, _ = v.controlled(study, visual)
        require(
            (len(tr), len(base)) == ((92, 16) if visual else (1176, 196)),
            "V5 training set changed",
        )
        apply = c.fit_maps(tr, base, channels, 1)
        for verified in (True, False):
            rows, ctx, later, audit = enrollment(dialogue, visual, verified)
            entry = {"selection": audit, "all_later": None, "later_turns": None}
            if len(ctx) >= 2:
                raw = c.margins(tr, base, rows, ctx, channels, games=True, audit=True)
                prob = apply(raw)
                entry["all_later"] = evaluate(rows, prob, np.ones(len(rows), bool))
                entry["later_turns"] = evaluate(rows, prob, later)
            result[model + ("" if verified else "_no_word_check")] = entry
    return result


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("controlled", type=Path)
    parser.add_argument("dialogue", type=Path)
    args = parser.parse_args()
    result = run(
        json.loads(args.controlled.read_text()), json.loads(args.dialogue.read_text())
    )
    print(json.dumps(result, indent=2, allow_nan=False))
