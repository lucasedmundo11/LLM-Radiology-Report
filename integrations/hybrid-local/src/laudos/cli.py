import argparse
import csv
import gzip
import hashlib
import importlib.metadata
import json
import platform
import time
import zlib
from pathlib import Path

from laudos.data import partition, read_jsonl, sample_mimic, synthetic_records, write_jsonl
from laudos.evaluate import InvalidEvaluation, RUBRIC_VERSION, SYSTEM_PROMPT, baseline, parse_evaluation, quality
from laudos.metrics import summarize


def private_destination(path):
    path = Path(path).resolve()
    try:
        relative = path.relative_to(Path.cwd().resolve())
    except ValueError as error:
        raise PermissionError("Restricted outputs must stay inside this project's private storage.") from error
    if relative.parts[:2] not in (("data", "private"), ("outputs", "private")):
        raise PermissionError("Restricted artifacts must remain in data/private/ or outputs/private/.")


def run(args):
    if not 0 < args.threshold <= 2 or args.limit < 0 or args.bootstrap < 0:
        raise ValueError("Invalid threshold, limit, or bootstrap count.")
    records = read_jsonl(args.input)
    restricted = any(record["source"] == "mimic" for record in records)
    if restricted:
        if not args.authorized:
            raise PermissionError("Use --authorized only after fulfilling individual MIMIC requirements.")
        private_destination(args.output)
        if args.model != "baseline" and not args.offline:
            raise PermissionError("MIMIC LLM evaluation requires predownloaded weights and --offline.")
    records = [record for record in records if args.split == "all"
               or partition(record["group_id"], args.seed) == args.split]
    # Limit complete groups, not rows, preserving original/edited pairs.
    if args.limit:
        groups = list(dict.fromkeys(record["group_id"] for record in records))[:args.limit]
        records = [record for record in records if record["group_id"] in groups]
    if not records:
        raise ValueError("Selected split is empty.")
    output = Path(args.output)
    if output.exists() and any(output.iterdir()):
        raise FileExistsError("Use a new output directory; existing experiment artifacts are never overwritten.")
    output.mkdir(parents=True, exist_ok=True)
    judge = None
    if args.model != "baseline":
        from laudos.llm import LocalJudge
        judge = LocalJudge(args.model, args.seed, args.revision, args.offline, args.max_input_tokens)
    rows = []
    try:
        for record in records:
            row = {key: record.get(key) for key in (
                "record_id", "group_id", "source", "variant", "label"
            )}
            row.update(status="ok", scores=None, quality=None, error=None, latency_seconds=None)
            start = time.perf_counter()
            try:
                if judge:
                    raw, timing = judge.generate(record["text"])
                    row.update(timing)
                    row["raw_response"] = raw
                    result = parse_evaluation(raw, record["text"])
                else:
                    result = baseline(record["text"])
                    row["latency_seconds"] = time.perf_counter() - start
                row.update(result)
                row["quality"] = quality(result["scores"])
            except InvalidEvaluation as error:
                row.update(status="invalid_output", error=str(error))
                print(f"Invalid output for record {len(rows) + 1}: {error}")
            except ValueError as error:
                from laudos.llm import ReportTooLong
                if not isinstance(error, ReportTooLong):
                    raise
                row.update(status="over_context", error=str(error))
                print(f"Skipped over-context record {len(rows) + 1}.")
            rows.append(row)
            write_jsonl(output / "predictions.jsonl", rows)
    finally:
        if judge:
            judge.close()
    versions = {}
    for package in ("torch", "transformers", "accelerate", "matplotlib"):
        try:
            versions[package] = importlib.metadata.version(package)
        except importlib.metadata.PackageNotFoundError:
            versions[package] = None
    config = {
        "model": args.model, "model_revision": judge.revision if judge else None,
        "rubric_version": RUBRIC_VERSION,
        "prompt_sha256": hashlib.sha256(SYSTEM_PROMPT.encode()).hexdigest(),
        "input_sha256": hashlib.sha256(Path(args.input).read_bytes()).hexdigest(),
        "split": args.split, "limit_groups": args.limit, "seed": args.seed,
        "threshold": args.threshold, "bootstrap": args.bootstrap,
        "max_input_tokens": args.max_input_tokens, "max_new_tokens": 512,
        "python": platform.python_version(), "platform": platform.platform(),
        "packages": versions, "source": "mimic" if restricted else "synthetic",
        "hardware": (
            judge.torch.cuda.get_device_name(0) if judge and judge.torch.cuda.is_available()
            else platform.machine()
        ),
    }
    (output / "config.json").write_text(json.dumps(config, indent=2), encoding="utf-8")
    metrics = summarize(rows, args.threshold, args.bootstrap, args.seed)
    (output / "metrics.json").write_text(json.dumps(metrics, indent=2), encoding="utf-8")
    print(json.dumps(metrics, indent=2))


def main(argv=None):
    parser = argparse.ArgumentParser(description="Research only. Never use scores for patient care.")
    sub = parser.add_subparsers(dest="command", required=True)
    generate = sub.add_parser("synthetic")
    generate.add_argument("--output", default="data/synthetic/reports.jsonl")
    sample = sub.add_parser("sample-mimic")
    sample.add_argument("--input", required=True)
    sample.add_argument("--output", default="data/private/reports.jsonl")
    sample.add_argument("--count", type=int, default=100)
    sample.add_argument("--seed", type=int, default=42)
    sample.add_argument("--authorized", action="store_true")
    evaluate = sub.add_parser("run")
    evaluate.add_argument("--input", default="data/synthetic/reports.jsonl")
    evaluate.add_argument("--output", required=True)
    evaluate.add_argument("--model", default="baseline")
    evaluate.add_argument("--split", choices=("all", "development", "test"), default="test")
    evaluate.add_argument("--limit", type=int, default=0, help="Maximum complete groups; 0 means all.")
    evaluate.add_argument("--seed", type=int, default=42)
    evaluate.add_argument("--threshold", type=float, default=1.5)
    evaluate.add_argument("--bootstrap", type=int, default=1000)
    evaluate.add_argument("--max-input-tokens", type=int, default=2048)
    evaluate.add_argument("--revision", default=None, help="Pin a recorded HF commit for repeat runs.")
    evaluate.add_argument("--offline", action="store_true")
    evaluate.add_argument("--authorized", action="store_true")
    args = parser.parse_args(argv)
    if args.command == "synthetic":
        write_jsonl(args.output, synthetic_records())
        print("Generated 120 fictional reports across 24 source groups.")
    elif args.command == "sample-mimic":
        private_destination(args.output)
        audit = {}
        try:
            sample = sample_mimic(args.input, args.count, args.seed, args.authorized, audit)
        except (csv.Error, gzip.BadGzipFile, EOFError, zlib.error) as error:
            raise ValueError("Source CSV/gzip is corrupt or incomplete; no sample was written.") from error
        write_jsonl(args.output, sample)
        Path(args.output).with_suffix(".sampling.json").write_text(
            json.dumps(audit, indent=2), encoding="utf-8"
        )
        print("Wrote restricted sample to private storage; do not publish.")
    else:
        run(args)


if __name__ == "__main__":
    main()
