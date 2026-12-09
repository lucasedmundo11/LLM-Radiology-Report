"""Create blinded forms, keeping reference labels and model judgments out of them."""

import argparse
import json
import os
from pathlib import Path

from laudos.data import read_jsonl, write_jsonl
from laudos.population import atomic_csv


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--input", required=True, help="JSONL with record_id, group_id, text, source.")
    parser.add_argument("--output", required=True, type=Path)
    parser.add_argument("--predictions", type=Path,
                        help="Optional synthetic benchmark predictions for independent comparison review.")
    args = parser.parse_args()
    records = read_jsonl(args.input)
    restricted = any(row["source"] == "mimic" for row in records)
    if restricted:
        from laudos.cli import private_destination
        private_destination(args.output)
    if args.output.exists() and any(args.output.iterdir()):
        raise FileExistsError("Use a new folder so completed human annotations cannot be overwritten.")
    if len({row["record_id"] for row in records}) != len(records):
        raise ValueError("Duplicate review IDs.")
    items = []
    if args.predictions:
        from laudos.hybrid import parse_report
        prediction_rows = json.loads(args.predictions.read_text())
        predictions = {row["record_id"]: row for row in prediction_rows}
        if len(predictions) != len(prediction_rows):
            raise ValueError("Duplicate prediction IDs.")
        for row in records:
            prediction = predictions.get(row["record_id"])
            if prediction is None:
                raise ValueError("Every assigned review case must have a prediction.")
            found, _ = parse_report(row["text"])
            items.append({
                "record_id": row["record_id"], "findings": found.get("FINDINGS", ""),
                "physician_impression": found.get("IMPRESSION", ""),
                "reconstructed_impression": prediction.get("reconstructed_impression"),
            })
    args.output.mkdir(parents=True, exist_ok=True)
    if restricted:
        os.chmod(args.output, 0o700)
    write_jsonl(args.output / "review_items.jsonl", [
        {"record_id": row["record_id"], "text": row["text"]} for row in records
    ])
    header = ["record_id", "quality", "completeness", "consistency", "clarity", "conclusion", "notes"]
    for name in ("reviewer_a.csv", "reviewer_b.csv"):
        atomic_csv(args.output / name, header, ([row["record_id"], "", "", "", "", "", ""] for row in records))
    if args.predictions:
        write_jsonl(args.output / "comparison_items.jsonl", items)
        for name in ("comparison_reviewer_a.csv", "comparison_reviewer_b.csv"):
            atomic_csv(args.output / name, ["record_id", "agreement", "supported_by_findings", "notes"],
                       ([row["record_id"], "", "", ""] for row in records))
    (args.output / "status.json").write_text(json.dumps({
        "status": "pending_human_review", "n_items": len(records),
        "human_annotations_completed": 0, "comparison_forms_prepared": bool(args.predictions),
        "blinding": "No model scores or controlled-edit reference labels included in the review items/forms.",
    }, indent=2))
    if restricted:
        for path in args.output.iterdir():
            os.chmod(path, 0o600)


if __name__ == "__main__":
    main()
