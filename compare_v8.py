"""Development selection and a separate external speech test. Publish aggregates only."""

import argparse
import json
from pathlib import Path

import numpy as np
from scipy.special import log_softmax

import compare_v7 as previous
import evaluate as v
import transfer
import v8
from within import require


def historical(root):
    """Namespace the earlier private keys before any production folds."""
    tables = [
        "v2/bench/gr",
        "newgr/new",
        "independent/en",
        "independent/fr",
        "v7/en",
        "v7/pt",
    ]
    games = []
    for i, name in enumerate(tables):
        rows = json.loads((root / (name + ".json")).read_text())
        for r in rows:
            group = r["group"]
            if i in (0, 1):
                if i == 1:
                    if r["format"] != "pair":
                        continue
                    group -= 100
                if group not in (1, 2, 3, 4):
                    continue
                video = (group - 1) // 2
            else:
                video = r["production"]
            games.append(
                {**r, "production": f"prior-{i}-{video}", "group": f"prior-{i}-{group}"}
            )
    return games


def allocate(records, external):
    if external:
        people = transfer.players(records)
        rows, refs = previous.split(people, "later")
        require(len(people) == len(refs) and len(refs) >= 2, "Incomplete test")
        return rows, refs
    by = {}
    for r in records:
        by.setdefault(r["group"], {}).setdefault(r["round"], []).append(r)
    rows, refs = [], {}
    for g, parts in by.items():
        if len(parts) < 2:
            continue
        ordered = [parts[n] for n in sorted(parts)[:4]]
        require(
            all(sorted(r["y"] for r in trio) == [0, 0, 1] for trio in ordered),
            "Bad trio",
        )
        require(
            len({r["production"] for rr in ordered for r in rr}) == 1, "Repeated player"
        )
        refs[g] = ordered[0]
        rows.extend(r for rr in ordered[1:] for r in rr)
    return rows, refs


def features(rows, refs, baseline):
    blind = [{k: r[k] for k in ("group", "round", "x")} for r in rows]
    speech = baseline(blind, refs, "later")
    x = v8.design(blind, refs, speech["v5"])
    return x, {
        k: u.reshape(-1, 3)
        for k, u in speech.items()
        if k in ("v5", "v6", "v7", "v7_size")
    }


def measure(u, y):
    credit, wins, err, conf = previous.metrics(u, y)
    logloss = -(log_softmax(u, axis=1) * y).sum(1)
    return credit, wins.mean(1), err, conf, logloss


def summary(rows, scores):
    rounds = [rows[i : i + 3] for i in range(0, len(rows), 3)]
    require(all(len({r["round"] for r in rr}) == 1 for rr in rounds), "Mixed rounds")
    require(
        all(np.asarray(s).shape == (len(rounds), 3) for s in scores.values()),
        "Mismatched scores",
    )
    y = np.array([r["y"] for r in rows]).reshape(-1, 3)
    # Reuse the V7 paired bootstrap unchanged with the new candidate in the
    # focal slot. Keep every actual version under its original key in the report.
    alias = {k: scores[k] for k in ("v5", "v6", "v7_size")}
    raw = previous.summary(rounds, {**alias, "v7": scores["v8"]})
    require(raw is not None, "Too few speakers")
    raw["models"]["v8"] = raw["models"].pop("v7")
    diff = raw.pop("v7_minus")
    for k in ("v7", "prior"):
        pair = previous.summary(rounds, {"v7": scores["v8"], "v5": scores[k]})
        raw["models"][k] = pair["models"]["v5"]
        diff[k] = pair["v7_minus"]["v5"]
    raw["v8_minus"] = diff
    for k, u in scores.items():
        raw["models"][k]["log_loss"] = previous.rnd(measure(u, y)[4].mean())
    return raw


def baseline(root):
    raw = json.loads((root / "v2/bench/ctl.json").read_text())
    train, refs, _ = v.controlled(raw, False)
    require((len(train), len(refs)) == (1176, 196), "Unexpected speech cohort")
    return previous.score(train, refs, v.SPEECH)


def develop(root, predict):
    rows, refs = allocate(historical(root), False)
    x, old = features(rows, refs, predict)
    y = np.array([r["y"] for r in rows]).reshape(-1, 3)
    production = np.array([r["production"] for r in rows[::3]])
    require(len(y) == 106, "Unexpected development sample")
    nested, config, losses, beta = v8.develop(x, y, production)
    data = {
        "rounds": len(y),
        "players": len(refs),
        "productions": len(set(production)),
        "selected_index": v8.GRID.index(config),
        "candidate_losses": [previous.rnd(s) for s in losses],
        "nested": {},
    }
    for name, u in {**old, "v8": nested}.items():
        hit, pairs, err, _, loss = measure(u, y)
        data["nested"][name] = {
            "hits": previous.rnd(hit.sum()),
            "pair_hits": previous.rnd(pairs.sum() * 2),
            "share_mse": previous.rnd(err.mean()),
            "production_log_loss": previous.rnd(
                np.mean([loss[t].mean() for _, t in v8.folds(production)])
            ),
        }
    return (
        data,
        beta,
        v8.fit(x, y, production, ("prior", 0)),
        set(refs),
        set(production),
    )


def run(root, target=None):
    predict = baseline(root)
    dev, beta, prior, people, videos = develop(root, predict)
    out = {"development": dev}
    if target is None:
        return out
    require(v8.GRID[dev["selected_index"]] == FROZEN, "Development selection changed")
    for lang in ("en", "pt"):
        records = json.loads((target / (lang + ".json")).read_text())
        rows, refs = allocate(records, True)
        ids = {r["production"] for r in records}
        require(
            people.isdisjoint(refs) and videos.isdisjoint(ids),
            "Player or source overlap",
        )
        people.update(refs)
        videos.update(ids)
        x, old = features(rows, refs, predict)
        out[lang] = summary(rows, {**old, "v8": x @ beta, "prior": x @ prior})
        out[lang]["clips"] = len(records)
    return out


FROZEN = ("joint", 400)

if __name__ == "__main__":
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("history", type=Path)
    ap.add_argument("target", type=Path, nargs="?")
    args = ap.parse_args()
    print(json.dumps(run(args.history, args.target), indent=2, allow_nan=False))
