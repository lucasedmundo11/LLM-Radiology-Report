"""Freeze a live SQLite checkpoint and prepare an aggregate report and blinded review inputs."""

import argparse
from collections import Counter, defaultdict
import csv
from datetime import datetime, timezone
import hashlib
import json
import os
from pathlib import Path
import random
import sqlite3

from laudos.cli import private_destination
from laudos.data import write_jsonl
from laudos.population import getmeta, source_hash, token

DIMENSIONS = ("completeness", "consistency", "clarity", "conclusion")


def aggregate(db):
    metadata = getmeta(db)
    count, patients, minimum, maximum, seconds = db.execute(
        "SELECT COUNT(*),COUNT(DISTINCT patient_token),MIN(input_row),MAX(input_row),"
        "SUM(elapsed_seconds) FROM evaluations"
    ).fetchone()
    if not count or minimum != 1 or maximum != count or metadata["processed_rows"] != count:
        raise ValueError("Expected a nonempty, contiguous, fully committed checkpoint.")
    counts = {
        column: {
            value if value is not None else "unassessed": number
            for value, number in db.execute(
                f"SELECT {column},COUNT(*) FROM evaluations GROUP BY {column}"
            )
        }
        for column in ("quality", "quality_status", "agreement", "agreement_status")
    }
    criteria, origins = {}, {}
    for dim in DIMENSIONS:
        criteria[dim] = {
            str(value) if value is not None else "unassessed": number
            for value, number in db.execute(
                f"SELECT json_extract(result_json,'$.scores.{dim}'),COUNT(*) "
                "FROM evaluations GROUP BY 1"
            )
        }
        origins[dim] = {
            value if value is not None else "unassessed": number
            for value, number in db.execute(
                f"SELECT json_extract(result_json,'$.criterion_sources.{dim}'),COUNT(*) "
                "FROM evaluations GROUP BY 1"
            )
        }
    poor = counts["quality"].get("ruim", 0)
    structural = db.execute(
        "SELECT COUNT(*) FROM evaluations WHERE quality='ruim' "
        "AND json_extract(result_json,'$.scores.completeness')=0"
    ).fetchone()[0]
    comparable = sum(counts["agreement"].get(key, 0) for key in
                     ("concordante", "parcialmente_concordante", "discordante"))
    return {
        "n_notes": count, "n_patients": patients, "first_row": minimum, "last_row": maximum,
        "expected_full_total": 500000, "completed_full_input": metadata["completed"],
        "progress_percent": count * 100 / 500000,
        "counts": counts, "criterion_counts": criteria, "criterion_sources": origins,
        "poor_with_completeness_zero": structural,
        "poor_with_completeness_zero_percent": structural * 100 / poor if poor else None,
        "quality_coverage_percent": (count - counts["quality"].get("unassessed", 0)) * 100 / count,
        "n_comparable": comparable, "agreement_coverage_percent": comparable * 100 / count,
        "mean_processing_seconds": seconds / count, "total_processing_seconds": seconds,
        "configuration": {key: metadata[key] for key in (
            "model", "revision", "source_sha256", "code_sha256", "prompt_sha256",
            "max_input_tokens", "max_new_tokens", "packages", "agent_configuration",
        )},
        "interpretation": "Descriptive automatic outputs, not expert labels or diagnostic accuracy.",
        "sampling": "Consecutive prefix of the supplied 500000-note extraction; repeated patients.",
    }


def review_selection(db, count, seed):
    by_patient = defaultdict(list)
    for row, patient in db.execute("SELECT input_row,patient_token FROM evaluations ORDER BY input_row"):
        by_patient[patient].append(row)
    if count < 1 or count > len(by_patient):
        raise ValueError("Review size must be between one and the number of unique patients.")
    generator = random.Random(seed)
    patients = generator.sample(sorted(by_patient), count)
    return [generator.choice(by_patient[patient]) for patient in patients]


def review_inputs(db, source, selected):
    metadata = getmeta(db)
    if source_hash(source) != metadata["source_sha256"]:
        raise ValueError("CSV does not match the frozen experiment input.")
    key = bytes.fromhex(metadata["key_hex"])
    cases = {}
    predictions = []
    for case_number, index in enumerate(selected, 1):
        note, patient, result_json = db.execute(
            "SELECT note_token,patient_token,result_json FROM evaluations WHERE input_row=?", (index,)
        ).fetchone()
        result = json.loads(result_json)
        record_id = f"case-{case_number:03d}"
        cases[index] = {
            "record_id": record_id, "group_id": patient, "source": "mimic", "note_token": note,
        }
        predictions.append({
            "record_id": record_id, "input_row": index, "quality": result["quality"],
            "agreement": result["agreement"], "scores": result["scores"],
            "quality_status": result["quality_status"], "agreement_status": result["agreement_status"],
            "reconstructed_impression": result["reconstructed_impression"],
        })
    records = []
    with Path(source).open(newline="", encoding="utf-8") as stream:
        csv.field_size_limit(2**31 - 1)
        for index, row in enumerate(csv.DictReader(stream), 1):
            if index in cases:
                case = cases[index]
                if (token(key, "note", row["note_id"]) != case["note_token"]
                        or token(key, "patient", row["subject_id"]) != case["group_id"]):
                    raise ValueError("Selected CSV row does not match the frozen checkpoint.")
                records.append({name: case[name] for name in ("record_id", "group_id", "source")}
                               | {"text": row["text"]})
            if index >= max(selected):
                break
    if len(records) != len(selected):
        raise ValueError("CSV ended before every selected case could be recovered.")
    return sorted(records, key=lambda row: row["record_id"]), predictions


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--database", required=True, type=Path)
    parser.add_argument("--source", required=True, type=Path)
    parser.add_argument("--private-output", required=True, type=Path)
    parser.add_argument("--aggregate-output", required=True, type=Path)
    parser.add_argument("--review-count", default=100, type=int)
    parser.add_argument("--seed", default=42, type=int)
    args = parser.parse_args()
    private_destination(args.private_output)
    if args.private_output.exists() or args.aggregate_output.exists():
        raise FileExistsError("Frozen outputs must use new destinations.")
    os.umask(0o077)
    args.private_output.mkdir(parents=True, mode=0o700)
    frozen = args.private_output / "checkpoint.sqlite"
    started = datetime.now(timezone.utc).isoformat()
    source = sqlite3.connect(f"{args.database.resolve().as_uri()}?mode=ro", uri=True, timeout=10)
    try:
        with sqlite3.connect(frozen) as destination:
            source.backup(destination, pages=512, sleep=.05)
    finally:
        source.close()
    with sqlite3.connect(f"{frozen.resolve().as_uri()}?mode=ro", uri=True) as db:
        if db.execute("PRAGMA integrity_check").fetchone()[0] != "ok":
            raise ValueError("Frozen checkpoint integrity check failed.")
        summary = aggregate(db)
        selection = review_selection(db, args.review_count, args.seed)
        records, predictions = review_inputs(db, args.source, selection)
    summary.update({
        "snapshot_started_at": started, "snapshot_finished_at": datetime.now(timezone.utc).isoformat(),
        "snapshot_sha256": source_hash(frozen),
        "analysis_script_sha256": hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),
        "human_review": {
            "n_selected": len(records), "n_distinct_patients": len({r["group_id"] for r in records}),
            "seed": args.seed, "status": "pending", "completed_annotations": 0,
            "selection": "Uniform sample of distinct patients, then one uniformly selected note per patient.",
            "estimand": "Patient-balanced textual agreement, not a uniform sample of notes.",
        },
    })
    write_jsonl(args.private_output / "review-source.jsonl", records)
    (args.private_output / "predictions-private.json").write_text(json.dumps(predictions))
    (args.private_output / "manifest.json").write_text(json.dumps(summary, indent=2))
    args.aggregate_output.mkdir(parents=True)
    (args.aggregate_output / "summary.json").write_text(json.dumps(summary, indent=2))
    print(json.dumps({key: summary[key] for key in (
        "n_notes", "n_patients", "progress_percent", "counts", "human_review",
    )}, indent=2))


if __name__ == "__main__":
    main()
