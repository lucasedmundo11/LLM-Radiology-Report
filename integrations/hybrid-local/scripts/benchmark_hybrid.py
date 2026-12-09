"""Evaluate once on frozen synthetic test data; checkpoints contain no real patients."""

import argparse
import hashlib
import json
import os
import time
from pathlib import Path

from laudos.backends import GGUFBackend
from laudos.data import read_jsonl
from laudos.hybrid import HybridAgents, aggregate
from laudos.population import source_hash

LABELS = ("boa", "regular", "ruim")


def classification_metrics(rows, field):
    labeled = [row for row in rows if row.get(field) in LABELS]
    accuracy_all = sum(row.get(field) == row["expected_quality"] for row in rows) / len(rows)
    f1 = []
    for label in LABELS:
        tp = sum(r[field] == r["expected_quality"] == label for r in labeled)
        fp = sum(r[field] == label and r["expected_quality"] != label for r in labeled)
        fn = sum(r["expected_quality"] == label and r[field] != label for r in labeled)
        denominator = 2 * tp + fp + fn
        f1.append(2 * tp / denominator if denominator else 0)
    return {"n_scored": len(labeled), "coverage": len(labeled) / len(rows),
            "accuracy_all_cases_failures_not_correct": accuracy_all,
            "macro_f1_scored_only": sum(f1) / len(f1) if labeled else None}


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--weights", required=True)
    parser.add_argument("--model-id", required=True)
    parser.add_argument("--input", default="data/synthetic/independent/test.jsonl")
    parser.add_argument("--output", required=True, type=Path)
    args = parser.parse_args()
    records = read_jsonl(args.input)
    if any(row["source"] != "synthetic" or row.get("split") != "test" for row in records):
        raise PermissionError("This benchmark only accepts the frozen synthetic test split.")
    backend = GGUFBackend(args.weights, model_id=args.model_id)
    agents = HybridAgents(backend)
    try:
        code_hash = hashlib.sha256("".join(source_hash(path) for path in (
            Path("src/laudos/hybrid.py"), Path("src/laudos/backends.py"), Path(__file__),
        )).encode()).hexdigest()
        config = {"model_id": args.model_id, "weights_sha256": backend.revision,
                  "test_sha256": source_hash(Path(args.input)), "code_sha256": code_hash,
                  "configuration": backend.configuration, "n_test": len(records)}
        args.output.mkdir(parents=True, exist_ok=True)
        config_path = args.output / "config.json"
        if config_path.exists() and json.loads(config_path.read_text()) != config:
            raise ValueError("Benchmark configuration changed; use a new output directory.")
        config_path.write_text(json.dumps(config, indent=2))
        predictions = args.output / "predictions.json"
        rows = json.loads(predictions.read_text()) if predictions.exists() else []
        saved_ids = {row["record_id"] for row in rows}
        for record in records:
            if record["record_id"] in saved_ids:
                continue
            start = time.perf_counter()
            result = agents.analyze(record["text"])
            rows.append({
                "record_id": record["record_id"], "group_id": record["group_id"],
                "variant": record["variant"], "expected_quality": record["expected_quality"],
                "model_only_quality": aggregate(result["model_scores"]) if result["model_scores"] else None,
                "elapsed_seconds": time.perf_counter() - start, **result,
            })
            temp = predictions.with_suffix(".json.tmp")
            with temp.open("w") as stream:
                json.dump(rows, stream, indent=2)
                stream.flush()
                os.fsync(stream.fileno())
            os.replace(temp, predictions)
            print(f"Synthetic checkpoint: {len(rows)}/{len(records)}.", flush=True)
        summary = {
            "n_test": len(rows), "n_source_groups": len({r["group_id"] for r in rows}),
            "hybrid": classification_metrics(rows, "quality"),
            "model_only": classification_metrics(rows, "model_only_quality"),
            "mean_seconds_per_record": sum(r["elapsed_seconds"] for r in rows) / len(rows),
            "n_valid_model_outputs": sum(r["quality_status"] == "ok" for r in rows),
            "by_variant": {
                variant: classification_metrics([r for r in rows if r["variant"] == variant], "quality")
                for variant in sorted({r["variant"] for r in rows})
            },
            "interpretation": "Controlled synthetic edits; no clinician annotation or diagnostic validation.",
        }
        (args.output / "summary.json").write_text(json.dumps(summary, indent=2))
        print(json.dumps(summary, indent=2))
    finally:
        agents.close()


if __name__ == "__main__":
    main()
