"""Create the aggregate report from results.json without access to private inputs."""

import argparse
import json
from pathlib import Path

SOURCES = {
    "controlled": "Controlled · four channels",
    "speech": "Controlled · voice and language",
    "trials": "Courtroom · four channels",
}
SCOPES = {
    "all": "Grouped test",
    "matched": "Similar duration",
    "transfer": "Greek transfer",
}
TITLES = {
    "personal": "Designated reference",
    "unlabelled": "Unlabelled reference",
    "absolute": "No reference",
    "size": "Duration and words",
}
RULES = {
    "agree90": "Agreement at 90%",
    "agree80": "Agreement at 80%",
    "agreement": "Agreement",
    "forced": "Forced",
}


def fraction(r):
    return f"{r['hits']}/{r['calls']}" if r["calls"] else "—"


def report(data):
    lines = [
        "# V3 · Complete results",
        "",
        "Counts in the last three columns give correct calls over calls issued. **—** means zero calls and undefined precision. Coverage includes both labels. The Brier score measures the mean squared error of all estimated probabilities, including abstentions. Lower is better. Always estimating 0.5 gives 0.250.",
        "",
        "The first row in each section is the primary test. Each table also includes weaker rules and comparison models. The size control uses a single base model. Greek transfer reuses the same target clips across different source models. Do not add the rows together.",
        "",
        "[New Greek test](GREEK_TEST.md) · [Overview](README.md) · [Plan](PLAN.md) · [Counts, group support and intervals](results.json)",
    ]
    for src, heading in SOURCES.items():
        for section, models in data[src].items():
            r = next(iter(models.values()))
            lines += [
                "",
                f"## {heading} · {SCOPES[section]}",
                "",
                f"{r['n']} answers from {r['groups']} groups. {r['actual_false']} answers carry the false label.",
                "",
                "| Model | Brier | Rule | Coverage | Abstain | Correct | True calls | False calls |",
                "| --- | ---: | --- | ---: | ---: | ---: | ---: | ---: |",
            ]
            for model, stats in models.items():
                for key, name in RULES.items():
                    q = stats[key]
                    lines.append(
                        f"| {TITLES[model]} | {stats['brier']:.3f} | {name} | {q['coverage']:.1%} | {q['abstain']} | {fraction(q)} | {fraction(q['true'])} | {fraction(q['false'])} |"
                    )
    return "\n".join(lines) + "\n"


def html(data):
    new = json.loads(Path("replication.json").read_text())
    samples = {
        "new_games": new["paired_games"]["eligible"],
        "new_all": new["paired_games"]["all_later"],
        "new_complete": new["paired_games"]["complete_rounds"],
        "expanded": new["all_formats"]["eligible"],
        "earlier": data["controlled"]["transfer"]["unlabelled"],
    }
    study = json.loads(Path("within_results.json").read_text())
    within = {}
    for k in (
        "later",
        "earlier",
        "later_all",
        "earlier_all",
        "expanded",
        "expanded_all",
        "controlled_all",
        "controlled_matched",
        "speech_all",
        "speech_matched",
    ):
        r = study[k]
        counts = {key: r[key] for key in ("n", "groups", "actual_false")}
        within[k] = {
            name: counts | r["models"][name]
            for name in ("paired", "personal_direction", "v3", "length")
        }
    data = {
        "within": within,
        "replication": {k: {"unlabelled": v} for k, v in samples.items() if v},
        **data,
    }

    payload = json.dumps(data, allow_nan=False, separators=(",", ":")).replace(
        "<", "\\u003c"
    )
    return Path("report.html.in").read_text().replace("__RESULTS__", payload)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--html", action="store_true")
    args = parser.parse_args()
    results = json.loads(Path("results.json").read_text())
    print(html(results) if args.html else report(results), end="")
