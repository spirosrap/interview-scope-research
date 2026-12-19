"""Audit the Michigan release against a private extraction. No media or text output."""

import argparse
import collections
import hashlib
import json
import re
from pathlib import Path
from xml.etree import ElementTree as ET
from zipfile import ZipFile

from within import require

DIGEST = "50072c27a02cdaa962f254edd4bcbbe20318eb59b15010b67d8a028ecbef0bfe"


def annotations(raw):
    root = ET.fromstring(raw)
    clock = {
        e.attrib["TIME_SLOT_ID"]: int(e.attrib.get("TIME_VALUE", -1))
        for e in root.iter("TIME_SLOT")
    }
    tiers = {
        t.attrib["TIER_ID"]: [
            (
                clock[e.attrib["TIME_SLOT_REF1"]],
                clock[e.attrib["TIME_SLOT_REF2"]],
                e.findtext("ANNOTATION_VALUE"),
            )
            for e in t.iter("ALIGNABLE_ANNOTATION")
        ]
        for t in root.iter("TIER")
    }
    for left, right, role in tiers["Describer_Object"]:
        if role != "Guest":
            continue
        result = []
        for start, end, words in tiers["Guest_verbal"]:
            duration = end - start

            def overlap(a, b, start=start, end=end):
                return max(0, min(end, b) - max(start, a))

            if not words or duration < 1000 or 5 * overlap(left, right) < 4 * duration:
                continue
            if (
                4 * sum(overlap(a, b) for a, b, s in tiers["Host_verbal"] if s)
                > duration
            ):
                continue
            coverage = collections.Counter()
            for a, b, label in tiers["Veracity_description"]:
                coverage[label] += overlap(a, b)
            best = [k for k, v in coverage.items() if 5 * v >= 4 * duration]
            if best:
                require(
                    len(best) == 1 and best[0] in ("truthful", "lie"),
                    "Ambiguous condition",
                )
                result.append((start, end, int(best[0] == "lie")))
        yield sorted(result)


def expected(archive):
    require(
        hashlib.sha256(archive.read_bytes()).hexdigest() == DIGEST,
        "Unexpected source archive",
    )
    guests = collections.defaultdict(list)
    with ZipFile(archive) as z:
        manifest = z.read("multimodalDialog/README_data_sharing.txt").decode(
            "utf-8", "replace"
        )
        titles = [
            s.split("|")[2].strip()
            for s in manifest.splitlines()
            if re.match(r"\| \d+\.", s)
        ]
        parts = sorted(
            [s for s in z.namelist() if s.endswith(".eaf")],
            key=lambda s: int(Path(s).name.split(".")[0]),
        )
        require(len(parts) == len(titles) == 25, "Missing source metadata")
        for i, (title, path) in enumerate(zip(titles, parts, strict=True), 1):
            speaker = re.sub(r"[- ]*Part \d+$", "", title)
            for intervals in annotations(z.read(path)):
                guests[speaker].append((i, intervals))
    rows = {}
    for person, turns in enumerate(guests.values()):
        flat = [(i, n, a, b, y) for n, (i, rr) in enumerate(turns, 1) for a, b, y in rr]
        if {z[-1] for z in flat[:-1]} != {0, 1}:
            continue
        for i, n, a, b, y in flat:
            require((i, a, b) not in rows, "Duplicate annotation")
            rows[i, a, b] = person, n, y
    return rows


def audit(archive, features):
    source = expected(archive)
    people, reverse = {}, {}
    count = len(source)
    for r in features:
        key = (r["part"], round(r["start"] * 1000), round(r["end"] * 1000))
        require(key in source, "Repeated or unknown window")
        person, turn, label = source.pop(key)
        group = r["group"]
        require(
            people.setdefault(person, group) == group
            and reverse.setdefault(group, person) == person,
            "Guest grouping changed",
        )
        require((turn, label) == (r["turn"], r["y"]), "Condition or round differs")
        require(
            abs(r["q"]["duration"] - (key[2] - key[1]) / 1000) < 0.1,
            "Media length mismatch",
        )
    require(not source, "Incomplete extraction")
    return {
        "intervals": count,
        "guests": len(people),
        "sources": len({r["part"] for r in features}),
    }


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("archive", type=Path)
    parser.add_argument("features", type=Path)
    a = parser.parse_args()
    print(json.dumps(audit(a.archive, json.loads(a.features.read_text()))))
