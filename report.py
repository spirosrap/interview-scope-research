"""Create the aggregate report from results.json without access to private inputs."""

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
        "[Overview](README.md) · [Plan](PLAN.md) · [Counts, group support and intervals](results.json)",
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


if __name__ == "__main__":
    print(report(json.loads(Path("results.json").read_text())), end="")
