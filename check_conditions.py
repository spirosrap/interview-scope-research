"""Check two releases of the Indonesian study. Print only aggregate counts."""

import argparse
import csv
import json
import math
from pathlib import Path

from within import require


def compare(original, revised, table):
    lookup = {r["filename"]: r for r in revised}
    require(
        len(original) == len(lookup) == len(revised) == len(table)
        and len({r["filename"] for r in original}) == len(original),
        "Duplicate or missing source rows",
    )
    people, reverse, seen = {}, {}, set()
    for a, summary in zip(original, table, strict=True):
        name = a["filename"]
        require(name in lookup, "Unmatched recording")
        b = lookup[name]
        condition, stem = Path(name).stem.split("_", 1)
        person, item = stem.rsplit("_", 1)
        speaker = b["participant_id"]
        require(
            condition in ("TRUTH", "LIE") and person and speaker,
            "Missing speaker or unknown condition",
        )
        require(
            people.setdefault(person, speaker) == speaker
            and reverse.setdefault(speaker, person) == person,
            "Speaker grouping changed",
        )
        require(
            item == b["question_number"]
            and 1 <= int(item) <= 4
            and summary["item"] == int(item),
            "Item mismatch",
        )
        require(
            str(int(condition == "LIE"))
            == a["label"]
            == b["label"]
            == str(summary["y"]),
            "Condition mismatch",
        )
        key = speaker, item, a["label"]
        require(key not in seen, "Repeated speaker, item and condition")
        seen.add(key)
    require(len(seen) == len(people) * 8, "Missing pair")
    # The original extractor numbered speakers by first occurrence.
    index = {name: i for i, name in enumerate(people, 1)}
    for a, summary in zip(original, table, strict=True):
        person = Path(a["filename"]).stem.split("_", 1)[1].rsplit("_", 1)[0]
        require(summary["group"] == index[person], "Feature table grouping mismatch")
    return {"recordings": len(seen), "speakers": len(people)}


def duration_check(original, table, audio):
    """Compare published durations against the WAV-based summary table."""
    durations = {r["filename"]: float(r["audio_duration"]) for r in audio}
    require(
        len(audio) == len(durations) == len(original)
        and set(durations) == {r["filename"] for r in original},
        "Audio keys differ",
    )
    diffs = []
    for row, summary in zip(original, table, strict=True):
        a, b = durations[row["filename"]], summary["q"]["duration"]
        require(
            math.isfinite(a) and math.isfinite(b) and min(a, b) > 0, "Invalid duration"
        )
        diffs.append(abs(a - b))
    return {
        "over_150ms": sum(d > 0.15 for d in diffs),
        "max_seconds": round(max(diffs), 6),
    }


def read(path):
    with Path(path).open(encoding="utf-8-sig", newline="") as f:
        return list(csv.DictReader(f))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("original", type=Path)
    parser.add_argument("revised", type=Path)
    parser.add_argument("table", type=Path)
    parser.add_argument("--audio", type=Path, nargs=2, metavar=("ORIGINAL", "REVISED"))
    args = parser.parse_args()
    old = read(args.original)
    table = json.loads(args.table.read_text())
    report = compare(old, read(args.revised), table)
    if args.audio:
        for label, path in zip(
            ["original_audio", "revised_audio"], args.audio, strict=True
        ):
            report[label] = duration_check(old, table, read(path))
    print(json.dumps(report, allow_nan=False))
