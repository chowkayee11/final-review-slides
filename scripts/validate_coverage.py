#!/usr/bin/env python3
"""Validate a final-review-slides page/slide coverage ledger in CSV format."""

from __future__ import annotations

import argparse
import csv
import json
from collections import Counter
from pathlib import Path


REQUIRED = {
    "source_id",
    "lecture_id",
    "page_or_slide",
    "topic",
    "concept_id",
    "importance",
    "disposition",
    "summary_location",
    "explanation_depth",
    "visual_check",
    "citation",
    "notes",
}
DISPOSITIONS = {"covered", "duplicate", "administrative", "blank", "uncertain"}
REASON_REQUIRED = {"duplicate", "administrative", "blank"}


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("ledger", type=Path)
    parser.add_argument("--manifest", required=True, type=Path)
    args = parser.parse_args()
    try:
        sources = json.loads(args.manifest.read_text(encoding="utf-8-sig"))["sources"]
        if not isinstance(sources, dict) or not sources:
            raise ValueError("empty inventory")
        expected = set()
        visual = set()
        for sid, info in sources.items():
            n = info["pages"]
            if not sid.strip() or type(n) is not int or n < 1:
                raise ValueError(f"invalid source {sid}")
            expected.update((sid, str(i)) for i in range(1, n+1))
            required = info["visual_required"]
            if not isinstance(required, list) or any(type(i) is not int or not 1 <= i <= n for i in required):
                raise ValueError(f"invalid visual pages for {sid}")
            visual.update((sid, str(i)) for i in required)
    except (ValueError, TypeError, KeyError, OSError) as exc:
        print("FAIL manifest:", exc)
        return 2

    with args.ledger.open(encoding="utf-8-sig", newline="") as handle:
        reader = csv.DictReader(handle)
        fields = set(reader.fieldnames or [])
        missing = sorted(REQUIRED - fields)
        if missing:
            print("FAIL missing columns: " + ", ".join(missing))
            return 2
        rows = list(reader)

    errors: list[str] = []
    seen: set[tuple[str, str]] = set()
    counts: Counter[str] = Counter()

    duplicates = {}
    covered = set()
    for line, row in enumerate(rows, start=2):
        if None in row or None in row.values():
            errors.append(f"line {line}: malformed CSV")
            continue
        source = row["source_id"].strip()
        page = row["page_or_slide"].strip()
        disposition = row["disposition"].strip().lower()
        key = (source, page)
        if not source or not page:
            errors.append(f"line {line}: source_id and page_or_slide are required")
        if key in seen:
            errors.append(f"line {line}: duplicate ledger key {source!r}/{page!r}")
        seen.add(key)
        if disposition not in DISPOSITIONS:
            errors.append(f"line {line}: invalid disposition {disposition!r}")
        else:
            counts[disposition] += 1
        check = row["visual_check"].strip()
        if check not in {"checked", "not_required"} or (key in visual and check != "checked"):
            errors.append(f"line {line}: invalid or missing visual check")
        if check == "checked" and not row["notes"].strip():
            errors.append(f"line {line}: missing visual findings")
        if disposition == "duplicate":
            duplicates[key] = row["concept_id"].strip()
        if disposition == "covered":
            covered.add(row["concept_id"].strip())
            if not row["summary_location"].strip():
                errors.append(f"line {line}: covered row lacks summary_location")
            if not row["citation"].strip():
                errors.append(f"line {line}: covered row lacks citation")
            if not row["concept_id"].strip():
                errors.append(f"line {line}: covered row lacks concept_id")
            if row["importance"].strip() not in {"A","B","C"}:
                errors.append(f"line {line}: covered row lacks importance")
            if row["explanation_depth"].strip() not in {"concise","comprehensive","deep"}:
                errors.append(f"line {line}: covered row lacks explanation_depth")
        if disposition in REASON_REQUIRED and not row["notes"].strip():
            errors.append(f"line {line}: {disposition} row lacks reason in notes")

    for key in sorted(expected - seen):
        errors.append(f"missing page {key}")
    for key in sorted(seen - expected):
        errors.append(f"unexpected page {key}")
    for key, concept in duplicates.items():
        if not concept or concept not in covered:
            errors.append(f"duplicate {key} lacks covered concept")
    if not rows:
        errors.append("ledger has no data rows")
    if counts["uncertain"]:
        errors.append(f"{counts['uncertain']} row(s) remain uncertain")

    if errors:
        print("FAIL")
        for error in errors:
            print("- " + error)
        return 1

    print(f"PASS rows={len(rows)} dispositions={dict(sorted(counts.items()))}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

