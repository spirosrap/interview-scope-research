"""Check two blinded review sheets and a private pilot archive. Print aggregate counts only."""

import argparse
import csv
import json
import re
from collections import Counter
from pathlib import Path
from zipfile import ZipFile


def require(ok, message):
    if not ok:
        raise ValueError(message)


def valid_id(value):
    return isinstance(value, str) and re.fullmatch("[0-9a-f]{20}", value) is not None


def check_design(key):
    require(
        key["version"] == 1
        and key["lang"] in ("el", "en")
        and valid_id(key["session"]),
        "Invalid session",
    )
    rows = key["rows"]
    require(
        len(rows) == 20 and len({r["clip"] for r in rows}) == 20,
        "Expected 20 unique clips",
    )
    for i, r in enumerate(rows):
        require(
            valid_id(r["clip"])
            and type(r["other"]) is bool
            and type(r["seen"]) is int
            and r["seen"] in (1, 2)
            and type(r["block"]) is int
            and r["block"] == i // 4,
            "Invalid trial",
        )
    for b in range(5):
        expected = Counter((k % 2 + 1, b > 0 and k > 1) for k in range(4))
        actual = Counter((r["seen"], r["other"]) for r in rows if r["block"] == b)
        require(expected == actual, "Unbalanced block")


def sheet(file):
    rows = csv.DictReader(file)
    require(
        rows.fieldnames == ["clip", "reported"], "Expected clip and reported columns"
    )
    result = {}
    for row in rows:
        code = row["clip"]
        answer = (row["reported"] or "").strip().upper()
        require(
            valid_id(code) and code not in result and None not in row,
            "Duplicate or malformed clip",
        )
        require(answer in {"", "1", "2", "X"}, "Answer must be 1, 2, X or blank")
        result[code] = answer
    return result


def assess(key, a, b):
    check_design(key)
    codes = {r["clip"] for r in key["rows"]}
    require(
        set(a) <= codes and set(b) <= codes,
        "A sheet contains clips outside this session",
    )
    excluded = set()
    mismatches = unusable = missed = 0
    for r in key["rows"]:
        k = r["clip"]
        want = str(3 - r["seen"] if r["other"] else r["seen"])
        if a.get(k) not in ("1", "2") or b.get(k) not in ("1", "2"):
            unusable += 1
        elif a[k] != b[k]:
            mismatches += 1
        elif a[k] != want:
            missed += 1
        else:
            continue
        excluded.add(r["block"])
    keep = (
        [r for r in key["rows"] if r["block"] not in excluded]
        if 0 not in excluded
        else []
    )
    if len(keep) <= 4:
        keep = []
    counts = {
        "unusable_or_missing": unusable,
        "disagreement": mismatches,
        "instruction_miss": missed,
        "reference_failed": 0 in excluded,
        "retained_references": 4 if keep else 0,
        "retained_test": sum(r["block"] > 0 for r in keep),
        "excluded_total": 20 - len(keep),
    }
    return counts, keep


def review(archive, first, second):
    require(
        not first.samefile(second),
        "Two separate independent review sheets are required",
    )
    with ZipFile(archive) as z:
        names = z.namelist()
        require(
            len(names) == len(set(names)) == 22
            and {"key.json", "review.csv"} <= set(names),
            "Unexpected archive layout",
        )
        require(z.getinfo("key.json").file_size < 20000, "Invalid key length")
        key = json.loads(z.read("key.json"))
        check_design(key)
        for r in key["rows"]:
            found = [
                name
                for name in names
                if name in (r["clip"] + ".webm", r["clip"] + ".mp4")
            ]
            require(
                len(found) == 1 and 0 < z.getinfo(found[0]).file_size < 100_000_000,
                "Missing or invalid media",
            )
        require(
            z.getinfo("review.csv").file_size < 20000 and z.testzip() is None,
            "Invalid archive",
        )
    with (
        first.open(encoding="utf-8-sig", newline="") as a,
        second.open(encoding="utf-8-sig", newline="") as b,
    ):
        counts, keep = assess(key, sheet(a), sheet(b))
    return counts, keep, key


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ("archive", "first", "second"):
        parser.add_argument(name, type=Path)
    parser.add_argument(
        "--manifest",
        type=Path,
        help="Write an optional private alignment file outside the repository",
    )
    args = parser.parse_args()
    counts, keep, key = review(args.archive, args.first, args.second)
    print(json.dumps(counts, indent=2))
    if args.manifest:
        dest = args.manifest.resolve()
        require(
            Path(__file__).resolve().parent not in dest.parents,
            "Choose a private location outside this repository",
        )
        require(keep, "No eligible test blocks")
        rows = [
            {
                "clip": r["clip"],
                "reference": r["block"] == 0,
                "block": r["block"],
                "y": int(r["other"]),
            }
            for r in keep
        ]
        with dest.open("x", encoding="utf-8") as out:
            dest.chmod(0o600)
            json.dump(
                {"group": key["session"], "language": key["lang"], "rows": rows},
                out,
                indent=2,
            )


if __name__ == "__main__":
    main()
