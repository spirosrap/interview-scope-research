"""Compare actual app abstentions and a separate forced-choice Astra game on fixed Greek rounds.

Input is a private, de-identified round table. Only aggregate results go to stdout.
See ASTRA_GREEK_PLAN.md for the split and the rules fixed before API calls.
"""

import argparse
import itertools
import json
import math
from pathlib import Path
from statistics import mean


def check(condition, message):
    if not condition:
        raise ValueError(message)


def fraction(n, d):
    return round(n / d, 6) if d else None


def align(marks, aligned):
    """Only accept one unambiguous numeric estimate per statement."""
    check(
        len(marks) == 4
        and marks[0] == 0
        and all(a < b for a, b in itertools.pairwise(marks)),
        "Invalid intervals",
    )
    choices = [[] for _ in range(3)]
    for x in aligned:
        n = x["lyingConfidence"]
        if n is None:
            continue
        check(type(n) is int and 0 <= n <= 100, "Invalid confidence")
        start, end = x["start"], x["end"]
        check(0 <= start < end and math.isfinite(end), "Invalid caption interval")
        for k, (a, b) in enumerate(itertools.pairwise(marks)):
            if min(b, end) - max(a, start) > (end - start) * 0.5:
                choices[k].append(n)
    return [c[0] if len(c) == 1 and c[0] != 50 else None for c in choices]


def validate(r):
    check(r["truth"] in (1, 2, 3), "Expected one game answer")
    check(
        len(r["eligible"]) == 3 and all(type(e) is bool for e in r["eligible"]),
        "Invalid filter",
    )
    check(
        len(r["v3"]) == 3 and all(math.isfinite(p) and 0 <= p <= 1 for p in r["v3"]),
        "Invalid V3",
    )
    check(
        len(r["app"]) == 3
        and all(
            v is None or type(v) is int and 0 <= v <= 100 and v != 50 for v in r["app"]
        ),
        "Invalid app estimate",
    )
    g = r["game"]
    if g is not None:
        ws = [g["first"], g["second"], g["third"]]
        check(
            g["position"] in (1, 2, 3)
            and all(type(p) is int and 0 <= p <= 100 for p in ws)
            and sum(ws) == 100
            and ws[g["position"] - 1] == max(ws),
            "Invalid game prediction",
        )


def counts(pairs):
    decisions = [(y, p) for y, p in pairs if p is not None]
    tp = sum(y and p for y, p in decisions)
    tn = sum(not y and not p for y, p in decisions)
    fp = sum(not y and p for y, p in decisions)
    fn = sum(y and not p for y, p in decisions)
    return {
        "calls": len(decisions),
        "abstentions": len(pairs) - len(decisions),
        "coverage": fraction(len(decisions), len(pairs)),
        "correct": tp + tn,
        "accuracy": fraction(tp + tn, len(decisions)),
        "correct_false": tp,
        "correct_true": tn,
        "false_alarms": fp,
        "misses": fn,
    }


def summary(rows, eligible):
    observations = []
    for r in rows:
        validate(r)
        for i, (keep, v, app) in enumerate(
            zip(r["eligible"], r["v3"], r["app"], strict=True), 1
        ):
            if eligible and not keep:
                continue
            observations.append(
                (
                    i == r["truth"],
                    v >= 0.5,
                    None if app is None else app > 50,
                    None if r["game"] is None else r["game"]["position"] == i,
                    r["group"],
                )
            )
    out = {
        "n": len(observations),
        "always_true_hits": sum(not r[0] for r in observations),
    }
    out["always_first_second_third_hits"] = [
        sum(
            (r["truth"] == j) == (j == k)
            for r in rows
            for j in (1, 2, 3)
            if not eligible or r["eligible"][j - 1]
        )
        for k in (1, 2, 3)
    ]
    for k, name in enumerate(["v3", "app", "forced_game"], 1):
        out[name] = counts([(r[0], r[k]) for r in observations])
        if k == 1:
            continue
        pairs = [r for r in observations if r[k] is not None]
        diff = [(r[0] == r[k]) - (r[0] == r[1]) for r in pairs]
        groups = {r[-1] for r in pairs}
        deletion = (
            [
                mean(d for r, d in zip(pairs, diff, strict=True) if r[-1] != g)
                for g in groups
            ]
            if len(groups) > 1
            else []
        )
        out[name]["paired"] = {
            "v3_correct": sum(r[0] == r[1] for r in pairs),
            "improved": diff.count(1),
            "regressed": diff.count(-1),
            "accuracy_difference": fraction(sum(diff), len(pairs)),
            "leave_one_player_out_range": [
                round(min(deletion), 6),
                round(max(deletion), 6),
            ]
            if deletion
            else None,
        }
    return out


def rounds(rows):
    valid = [r for r in rows if r["game"] is not None]
    # The V3 round pick is a ranking diagnostic. Ordinary V3 labels items individually.
    check(all(r["v3"].count(max(r["v3"])) == 1 for r in valid), "Ambiguous V3 rank")
    apps = [r["game"]["position"] == r["truth"] for r in valid]
    scores = [r["v3"].index(max(r["v3"])) + 1 == r["truth"] for r in valid]
    weights = [max(r["game"][k] for k in ("first", "second", "third")) for r in valid]
    return {
        "n": len(rows),
        "players": len({r["group"] for r in rows}),
        "completed_game_calls": len(valid),
        "forced_hits": sum(apps),
        "forced_choice_counts": [
            sum(r["game"]["position"] == k for r in valid) for k in (1, 2, 3)
        ],
        "winning_weight_range": [min(weights), max(weights)] if weights else None,
        "v3_highest_hits": sum(scores),
        "always_first_second_third_hits": [
            sum(r["truth"] == k for r in valid) for k in (1, 2, 3)
        ],
        "uniform_expected_hits": round(len(valid) / 3, 4),
        "mean_winning_weight": fraction(sum(weights), 100 * len(weights)),
        "forced_only_correct": sum(
            a and not b for a, b in zip(apps, scores, strict=True)
        ),
        "v3_only_correct": sum(b and not a for a, b in zip(apps, scores, strict=True)),
    }


def report(data):
    check(len(data) == 21 and len({r["group"] for r in data}) == 8, "Unexpected cohort")
    out = {}
    for name, n, hit, total in [("later", 10, 9, 16), ("earlier", 11, 19, 24)]:
        rows = [r for r in data if r["sample"] == name]
        eligible = summary(rows, True)
        check(
            (
                len(rows),
                len({r["group"] for r in rows}),
                eligible["v3"]["correct"],
                eligible["n"],
            )
            == (n, 4, hit, total),
            "V3 split or input changed",
        )
        out[name] = {
            "eligible": eligible,
            "all": summary(rows, False),
            "rounds": rounds(rows),
        }
        if name == "later":
            subset = [r for r in rows if not r["ambiguous"]]
            check(len(subset) == n - 1, "Incorrect sensitivity sample")
            out["later_without_flagged_round"] = {
                "eligible": summary(subset, True),
                "all": summary(subset, False),
                "rounds": rounds(subset),
            }
    return out


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("table", type=Path)
    print(
        json.dumps(
            report(json.loads(parser.parse_args().table.read_text())),
            indent=2,
            allow_nan=False,
        )
    )
