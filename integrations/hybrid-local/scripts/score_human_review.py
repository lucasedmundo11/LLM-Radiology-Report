"""Compute inter-rater agreement only from actual complete annotations."""

import argparse
import csv
import json
from pathlib import Path


def read(path):
    with path.open(newline="") as stream:
        rows = list(csv.DictReader(stream))
    if any(not row.get("record_id") for row in rows) or len({r["record_id"] for r in rows}) != len(rows):
        raise ValueError("Missing or duplicate review IDs.")
    return {row["record_id"]: row for row in rows}


def kappa(first, second):
    count = len(first)
    if not count:
        return None
    labels = set(first) | set(second)
    observed = sum(a == b for a, b in zip(first, second)) / count
    chance = sum(first.count(label) * second.count(label) for label in labels) / count**2
    return (observed - chance) / (1 - chance) if chance < 1 else None


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--reviewer-a", required=True, type=Path)
    parser.add_argument("--reviewer-b", required=True, type=Path)
    parser.add_argument("--output", required=True, type=Path)
    parser.add_argument("--field", choices=("quality", "agreement"), default="quality")
    args = parser.parse_args()
    first, second = read(args.reviewer_a), read(args.reviewer_b)
    if set(first) != set(second):
        raise ValueError("Reviewers must receive exactly the same cases.")
    paired = []
    allowed = (("boa", "regular", "ruim", "nao_avaliavel") if args.field == "quality" else
               ("concordante", "parcialmente_concordante", "discordante", "nao_avaliavel"))
    for key in first:
        if args.field not in first[key] or args.field not in second[key]:
            raise ValueError("Review files do not contain the selected annotation field.")
        a, b = first[key][args.field].strip(), second[key][args.field].strip()
        if (a and a not in allowed) or (b and b not in allowed):
            raise ValueError("Unknown annotation label.")
        if a and b:
            paired.append((a, b))
    result = {"n_assigned": len(first), "n_paired_annotations": len(paired),
              "status": "pending" if len(paired) < len(first) else "complete",
              "field": args.field,
              "observed_agreement": sum(a == b for a, b in paired) / len(paired) if paired else None,
              "cohen_kappa": kappa([a for a, _ in paired], [b for _, b in paired]),
              "adjudication_required": sum(a != b for a, b in paired),
              "note": "Not a measure of diagnostic accuracy; disagreements require human adjudication."}
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(json.dumps(result, indent=2))
    print(json.dumps(result, indent=2))


if __name__ == "__main__":
    main()
