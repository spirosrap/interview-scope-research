"""Check two releases of the Indonesian study. Print only aggregate counts."""

import csv
import json
import sys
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


def read(path):
    with Path(path).open(encoding="utf-8-sig", newline="") as f:
        return list(csv.DictReader(f))


if __name__ == "__main__":
    print(
        json.dumps(
            compare(
                read(sys.argv[1]),
                read(sys.argv[2]),
                json.loads(Path(sys.argv[3]).read_text()),
            )
        )
    )
