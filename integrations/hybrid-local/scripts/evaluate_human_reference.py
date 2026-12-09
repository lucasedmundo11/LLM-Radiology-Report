"""Compare frozen predictions with actual, independently adjudicated textual labels."""

import argparse
from collections import Counter
import csv
import json
import os
from pathlib import Path

from laudos.cli import private_destination

LABELS = {
    "quality": ("boa", "regular", "ruim"),
    "agreement": ("concordante", "parcialmente_concordante", "discordante"),
}


def evaluate(reference, predictions, field):
    labels = LABELS[field]
    if not reference or set(reference) != set(predictions):
        raise ValueError("Reference and predictions must have the same nonempty set of case IDs.")
    pairs = []
    annotated, reference_unassessed = 0, 0
    for identifier, row in reference.items():
        truth = row.get(field)
        if truth is None:
            raise ValueError("Selected field missing from reference.")
        truth = truth.strip()
        prediction = predictions[identifier].get(field)
        if prediction not in (*labels, "nao_avaliavel", None):
            raise ValueError("Unknown model label.")
        if truth not in (*labels, "nao_avaliavel", ""):
            raise ValueError("Unknown reference label.")
        if not truth:
            continue
        annotated += 1
        if truth == "nao_avaliavel":
            reference_unassessed += 1
        else:
            pairs.append((truth, prediction if prediction in labels else "abstention"))
    matrix = {
        label: {predicted: 0 for predicted in (*labels, "abstention")} for label in labels
    }
    for truth, prediction in pairs:
        matrix[truth][prediction] += 1
    f1 = {}
    for label in labels:
        tp = sum(a == b == label for a, b in pairs)
        fp = sum(a != label and b == label for a, b in pairs)
        fn = sum(a == label and b != label for a, b in pairs)
        denominator = 2 * tp + fp + fn
        f1[label] = 2 * tp / denominator if denominator else None
    supported = [value for value in f1.values() if value is not None]
    n = len(pairs)
    return {
        "status": "pending" if not annotated else "complete" if annotated == len(reference) else "partial",
        "field": field, "n_assigned": len(reference), "n_annotated": annotated,
        "n_reference_unassessed": reference_unassessed, "n_reference_assessable": n,
        "model_coverage_on_assessable": sum(b != "abstention" for _, b in pairs) / n if n else None,
        "accuracy_abstentions_not_correct": sum(a == b for a, b in pairs) / n if n else None,
        "macro_f1_present_classes": sum(supported) / len(supported) if supported else None,
        "per_class_f1": f1, "confusion_matrix": matrix if n else None,
        "reference_class_counts": dict(Counter(a for a, _ in pairs)),
        "note": "Textual labels only; not diagnostic accuracy. Pending/partial annotation is not completed validation.",
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--reference", required=True, type=Path)
    parser.add_argument("--predictions", required=True, type=Path)
    parser.add_argument("--output", required=True, type=Path)
    parser.add_argument("--field", choices=tuple(LABELS), required=True)
    args = parser.parse_args()
    private_destination(args.output)
    with args.reference.open(newline="") as stream:
        rows = list(csv.DictReader(stream))
    prediction_rows = json.loads(args.predictions.read_text())
    if (any(not row.get("record_id") for row in rows + prediction_rows)
            or len({row["record_id"] for row in rows}) != len(rows)
            or len({row["record_id"] for row in prediction_rows}) != len(prediction_rows)):
        raise ValueError("Missing or duplicate reference/prediction IDs.")
    result = evaluate({row["record_id"]: row for row in rows},
                      {row["record_id"]: row for row in prediction_rows}, args.field)
    args.output.parent.mkdir(parents=True, exist_ok=True)
    with args.output.open("w") as stream:
        os.chmod(args.output, 0o600)
        json.dump(result, stream, indent=2)
    print(json.dumps(result, indent=2))


if __name__ == "__main__":
    main()
