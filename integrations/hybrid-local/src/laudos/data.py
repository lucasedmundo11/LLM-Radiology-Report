"""Synthetic experiments and bounded-memory, authorized MIMIC ingestion."""

import csv
import gzip
import hashlib
import json
import random
import sys
import warnings
from pathlib import Path

FINDINGS = ("pleural effusion", "pulmonary opacity", "pneumothorax")
VARIANTS = ("original", "missing_impression", "laterality", "negation", "vague")


def synthetic_records():
    """Create 24 fictional source reports and four controlled edits per source."""
    records = []
    for finding in FINDINGS:
        for side in ("left", "right"):
            for extent in ("small", "moderate", "large", "trace"):
                group = f"synthetic-{len(records) // len(VARIANTS):03d}"
                opposite = "right" if side == "left" else "left"
                prefix = (
                    "INDICATION: Evaluation of respiratory symptoms.\n"
                    "TECHNIQUE: Chest radiograph.\n"
                    f"FINDINGS: A {extent} {side} {finding} is present.\n"
                )
                impressions = {
                    "original": f"IMPRESSION: {extent.capitalize()} {side} {finding}.",
                    "missing_impression": "",
                    "laterality": f"IMPRESSION: {extent.capitalize()} {opposite} {finding}.",
                    "negation": f"IMPRESSION: No {side} {finding} is present.",
                    "vague": "IMPRESSION: Something may be there. Further details are unclear.",
                }
                for variant, impression in impressions.items():
                    records.append({
                        "record_id": f"{group}-{variant}",
                        "group_id": group,
                        "source": "synthetic",
                        "variant": variant,
                        "label": int(variant != "original"),
                        "text": prefix + impression,
                    })
    return records


def partition(group_id, seed=42):
    bucket = int(hashlib.sha256(f"{seed}:{group_id}".encode()).hexdigest()[:8], 16) % 10
    return "development" if bucket < 3 else "test"


def write_jsonl(path, records):
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", encoding="utf-8") as stream:
        for record in records:
            stream.write(json.dumps(record, ensure_ascii=False) + "\n")


def read_jsonl(path):
    with Path(path).open(encoding="utf-8") as stream:
        records = [json.loads(line) for line in stream if line.strip()]
    if not records:
        raise ValueError("Empty input dataset.")
    ids = set()
    for record in records:
        for field in ("record_id", "group_id", "text", "source"):
            if not isinstance(record.get(field), str) or not record[field].strip():
                raise ValueError(f"Missing or invalid field: {field}")
        if record["source"] not in ("synthetic", "mimic"):
            raise ValueError("Only synthetic or explicitly authorized MIMIC data are supported.")
        if record["record_id"] in ids:
            raise ValueError("Duplicate record_id.")
        ids.add(record["record_id"])
        if record.get("label") is not None and (
            type(record["label"]) is not int or record["label"] not in (0, 1)
        ):
            raise ValueError("Labels must be 0, 1, or null.")
    return records


def sample_mimic(path, count=100, seed=42, authorized=False, audit=None):
    """Reservoir sample radiology.csv[.gz], keeping at most count reports in memory."""
    if not authorized:
        raise PermissionError("MIMIC requires individual credentialing, training and signed DUA.")
    if count < 1:
        raise ValueError("Sample count must be positive.")
    if str(path).endswith(".crdownload"):
        raise ValueError("Incomplete .crdownload files are not accepted.")
    # Clinical CSV fields can exceed the platform's small default field limit.
    csv.field_size_limit(min(sys.maxsize, 2**31 - 1))
    opener = gzip.open if str(path).endswith(".gz") else open
    rng = random.Random(seed)
    reservoir = []
    seen = 0
    empty = 0
    with opener(path, "rt", encoding="utf-8", newline="") as stream:
        reader = csv.DictReader(stream, strict=True)
        if not {"note_id", "subject_id", "text"}.issubset(reader.fieldnames or []):
            raise ValueError("Expected MIMIC radiology columns: note_id, subject_id, text.")
        for row in reader:
            if None in row or any(value is None for value in row.values()):
                raise ValueError(
                    f"Malformed CSV at physical line {reader.line_num}: missing or extra fields. "
                    "No sample was returned; use a complete, correctly exported CSV."
                )
            if not all(row[key].strip() for key in ("note_id", "subject_id", "text")):
                empty += 1
                continue
            seen += 1
            record = {
                "record_id": row["note_id"],
                "group_id": row["subject_id"],
                "source": "mimic",
                "variant": "observational",
                "label": None,
                "text": row["text"],
            }
            if len(reservoir) < count:
                reservoir.append(record)
            else:
                position = rng.randrange(seen)
                if position < count:
                    reservoir[position] = record
    if not reservoir:
        raise ValueError("No usable reports found.")
    if empty:
        warnings.warn(f"Excluded {empty} records with empty required fields.", stacklevel=2)
    if audit is not None:
        audit.update(eligible_records=seen, excluded_empty_records=empty,
                     sampled_records=len(reservoir), seed=seed, sampling="reservoir")
    return reservoir
