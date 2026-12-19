"""Evaluate V5, V6 and V7 on privately keyed game rounds. Aggregates only."""

import argparse
import json
from pathlib import Path

import numpy as np
from scipy.special import logit

import compare_v6
import evaluate as v
import transfer
import v7
import verify_v6
from within import require


def split(people, mode):
    if mode == "single":
        return transfer.split(people, mode)
    require(mode in ("cards", "later"), "Unknown game")
    rows, refs = [], {}
    for g, games in people.items():
        if mode == "cards":
            require(
                len(games) == 4 and all(len(r) == 1 for r in games),
                "Invalid card sequence",
            )
            base = [game[0] for game in games[:2]]
            targets = [game[0] for game in games[2:]]
            require(
                all(sorted(r["y"] for r in pair) == [0, 1] for pair in [base, targets]),
                "Incomplete pair",
            )
        else:
            require(len(games) <= 4, "Too many rounds")
            base = games[0]
            targets = [r for game in games[1:] for r in game]
        if targets:
            require(
                max(a["reveal"] for a in base) < min(a["start"] for a in targets),
                "Unresolved enrollment",
            )
            refs[g] = base
            rows.extend(targets)
    return rows, refs


def metrics(u, y):
    p = v7.choice(u)
    top = u == u.max(axis=1, keepdims=True)
    credit = (top * y).sum(1) / top.sum(1)
    # Compare the false item with each true item in this round only.
    delta = u[y == 1, None] - u[y == 0].reshape(len(y), -1)
    wins = (delta > 0) + 0.5 * (delta == 0)
    loss = np.square(p - y).mean(1)
    confident = p.max(1) >= 0.9
    return credit, wins, loss, confident


def rnd(a):
    return round(float(a), 6)


def summary(rounds, scores):
    if len({rr[0]["group"] for rr in rounds}) < 2:
        return None
    n = len(rounds)
    size = len(rounds[0])
    y = np.array([[r["y"] for r in rr] for rr in rounds])
    require(
        size in (2, 3) and np.isin(y, [0, 1]).all() and (y.sum(1) == 1).all(),
        "Invalid answer key",
    )
    require(
        all(
            len({r["group"] for r in rr}) == len({r["production"] for r in rr}) == 1
            for rr in rounds
        ),
        "Mixed group",
    )
    groups, idx = np.unique([rr[0]["group"] for rr in rounds], return_inverse=True)
    video = np.array([rr[0]["production"] for rr in rounds])
    m = len(groups)
    count = np.bincount(idx)
    draws = np.random.default_rng(v.SEED).integers(m, size=(20000, m))

    def mean(x):
        return rnd(np.mean(np.bincount(idx, weights=x) / count))

    def compare(d):
        out = {"difference": rnd(d.mean()), "interval": None, "omit_video_range": None}
        if m > 2:
            values = np.bincount(idx, weights=d)[draws].sum(1) / count[draws].sum(1)
            out["interval"] = [rnd(x) for x in np.quantile(values, [0.025, 0.975])]
            if all(len(set(idx[video != a])) >= 2 for a in set(video)):
                leave = [d[video != a].mean() for a in set(video)]
                out["omit_video_range"] = [rnd(min(leave)), rnd(max(leave))]
        return out

    lengths = np.array([[r["q"]["duration"] for r in rr] for rr in rounds])
    long, pair, _, _ = metrics(lengths, y)
    out = {
        "players": m,
        "videos": len(set(video)),
        "rounds": n,
        "choices": size,
        "comparisons": n * (size - 1),
        "random_accuracy": rnd(1 / size),
        "position_hits": y.sum(0).tolist(),
        "longest_hits": rnd(long.sum()),
        "longest_pair_hits": rnd(pair.sum()),
        "models": {},
        "v7_minus": {},
    }
    results = {}
    for key, u in scores.items():
        require(u.shape == y.shape, "Wrong number of predictions")
        credit, wins, loss, conf = metrics(u, y)
        results[key] = (credit, wins.mean(1), loss)

        def errors(take, credit=credit):
            wrong = int(take.sum()) - credit[take].sum()
            return {
                "rounds_called": int(take.sum()),
                "rounds_abstained": n - int(take.sum()),
                "coverage": rnd(take.mean()),
                "false_picks_correct": rnd(credit[take].sum()),
                "false_alarms": rnd(wrong),
                "missed_false": rnd(wrong),
                "true_kept": rnd((size - 1) * int(take.sum()) - wrong),
            }

        out["models"][key] = {
            "accuracy": rnd(credit.mean()),
            "player_mean": mean(credit),
            "pair_hits": rnd(wins.sum()),
            "pair_accuracy": rnd(wins.mean()),
            "share_mse": rnd(loss.mean()),
            "forced": errors(np.ones(n, bool)),
            "at_90": errors(conf),
        }
    for key in ("v5", "v5_truth", "v6", "v6_size", "v7_size", "v7_no_size"):
        if key in results:
            out["v7_minus"][key] = {
                name: compare(a - b)
                for name, a, b in zip(
                    ["accuracy", "pair_accuracy", "share_mse"],
                    results["v7"],
                    results[key],
                    strict=True,
                )
            }
    return out


def score(train, base, ch):
    personal = compare_v6.fit(train, base, ch)
    single = transfer.one_reference(train, base, ch)
    ranker = v7.Formula(train, base, ch)

    def predict(rows, refs, mode):
        require(set(base).isdisjoint(refs), "Shared speaker")
        require(
            not {id(r) for r in rows}.intersection(
                id(a) for rr in refs.values() for a in rr
            ),
            "Reused answer",
        )
        blind = [{k: r[k] for k in ("group", "round", "x")} for r in rows]
        old = (
            single(blind, refs)
            if mode == "single"
            else personal(blind, refs, external=True)
        )
        if ch == v.FULL:
            np.testing.assert_allclose(
                old["v6"],
                verify_v6.independent(train, base, blind, refs),
                atol=1e-6,
                rtol=0,
            )
        scores = {
            key: logit(p)
            for key, p in old.items()
            if key in ("v5", "v5_truth", "v6", "v6_size")
        }
        return {**scores, **ranker.predict(blind, refs)}

    return predict


def run(original, sources):
    fits = {}
    for key, ch in [("all", v.FULL), ("speech", v.SPEECH)]:
        train, base, _ = v.controlled(original, key == "all")
        require(
            (len(train), len(base)) == ((92, 16) if key == "all" else (1176, 196)),
            "Training cohort changed",
        )
        fits[key] = score(train, base, ch)
    seen, videos = set(), set()
    results = {}
    for lang, records in sources.items():
        people = transfer.players(records, cards=lang == "cards")
        ids = {r["production"] for r in records}
        require(
            seen.isdisjoint(people) and videos.isdisjoint(ids),
            "Repeated player or video",
        )
        seen.update(people)
        videos.update(ids)
        report = {"players": len(people), "videos": len(ids), "clips": len(records)}
        for mode in ("cards",) if lang == "cards" else ("later", "single"):
            rows, refs = split(people, mode)
            if len(refs) < 2:
                report[mode] = None
                continue
            size = 3 if mode == "later" else 2
            rounds = [rows[i : i + size] for i in range(0, len(rows), size)]
            if mode == "later":
                require(
                    all(len({r["round"] for r in rr}) == 1 for rr in rounds),
                    "Broken round",
                )
            views = {}
            for key, predict in fits.items():
                scores = {
                    k: p.reshape(-1, size) for k, p in predict(rows, refs, mode).items()
                }
                views[key] = summary(rounds, scores)
                if key == "all":
                    tracked = np.array(
                        [all(r["originally_eligible"] for r in rr) for rr in rounds]
                    )
                    views["tracked"] = summary(
                        [rr for rr, keep in zip(rounds, tracked, strict=True) if keep],
                        {k: a[tracked] for k, a in scores.items()},
                    )
            report[mode] = views
        results[lang] = report
    return results


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("training", type=Path)
    parser.add_argument("tables", type=Path)
    args = parser.parse_args()
    sources = {
        k: json.loads((args.tables / (k + ".json")).read_text())
        for k in ("en", "pt", "el", "cards", "fr")
    }
    print(
        json.dumps(
            run(json.loads(args.training.read_text()), sources),
            indent=2,
            allow_nan=False,
        )
    )
