import contextlib
import gzip
import io
import json
import tempfile
import unittest
from unittest.mock import patch
from pathlib import Path
from types import SimpleNamespace

from laudos.cli import main
from laudos.data import partition, sample_mimic, synthetic_records, write_jsonl
from laudos.evaluate import InvalidEvaluation, baseline, parse_evaluation, quality
from laudos.metrics import auc, macro_f1, summarize
from laudos.llm import ReportTooLong


class PipelineTests(unittest.TestCase):
    def test_corruptions_and_patient_split(self):
        records = synthetic_records()
        self.assertEqual(len(records), 120)
        self.assertEqual(len({r["group_id"] for r in records}), 24)
        for name in ("laterality", "negation", "missing_impression", "vague"):
            changed = next(r for r in records if r["variant"] == name)
            original = next(r for r in records if r["group_id"] == changed["group_id"]
                            and r["variant"] == "original")
            self.assertNotEqual(changed["text"], original["text"])
            self.assertEqual(partition(changed["group_id"]), partition(original["group_id"]))
        self.assertEqual({partition(r["group_id"]) for r in records}, {"development", "test"})

    def test_baseline_missing_and_vague_but_not_clinical_correctness(self):
        for record in synthetic_records()[:5]:
            result = baseline(record["text"])
            self.assertIsNone(result["scores"]["consistency"])
            flagged = quality(result["scores"]) < 1.5
            self.assertEqual(flagged, record["variant"] in ("missing_impression", "vague"))

    def test_model_output_invalid_scores_evidence_and_missing_explanation(self):
        text = "FINDINGS: Something is unclear.\nIMPRESSION: Something."
        valid = baseline(text)
        self.assertEqual(parse_evaluation(json.dumps(valid), text), valid)
        for score in (True, 3, -1, 1.2, "2"):
            altered = json.loads(json.dumps(valid))
            altered["scores"]["clarity"] = score
            with self.assertRaises(InvalidEvaluation):
                parse_evaluation(json.dumps(altered), text)
        altered = json.loads(json.dumps(valid))
        altered["issues"][0]["evidence"] = "invented evidence"
        with self.assertRaises(InvalidEvaluation):
            parse_evaluation(json.dumps(altered), text)
        altered["issues"] = []
        with self.assertRaises(InvalidEvaluation):
            parse_evaluation(json.dumps(altered), text)
        with self.assertRaises(InvalidEvaluation):
            parse_evaluation("```json\n{}\n```", text)

    def test_metrics_ties_failures_and_pair_coverage(self):
        self.assertEqual(auc([0, 1], [1, 1]), .5)
        self.assertEqual(auc([0, 1], [0, 1]), 1)
        self.assertIsNone(auc([1, 1], [0, 1]))
        self.assertEqual(macro_f1([0, 1], [0, 1]), 1)
        rows = [
            {"group_id": "a", "variant": "original", "label": 0, "quality": 2, "status": "ok"},
            {"group_id": "a", "variant": "negation", "label": 1, "quality": None,
             "status": "invalid_output"},
        ]
        result = summarize(rows)
        self.assertEqual(result["valid_json_rate"], .5)
        self.assertEqual(result["score_coverage"], .5)
        self.assertEqual(result["paired_n_expected"], 1)
        self.assertEqual(result["paired_n_scored"], 0)
        self.assertIsNone(result["macro_f1"])
        self.assertIsNone(result["paired_ranking_accuracy"])

    def test_authorized_streaming_mimic_without_labels(self):
        with tempfile.TemporaryDirectory() as directory:
            source = Path(directory) / "radiology.csv.gz"
            with gzip.open(source, "wt") as stream:
                stream.write("note_id,subject_id,text\n")
                for index in range(15):
                    stream.write(f"r-{index},p-{index},FICTIONAL EXAMPLE {index}\n")
            with self.assertRaises(PermissionError):
                sample_mimic(source)
            first = sample_mimic(source, 4, 42, True)
            self.assertEqual(first, sample_mimic(source, 4, 42, True))
            self.assertEqual(len(first), 4)
            self.assertTrue(all(r["label"] is None for r in first))

    def test_malformed_csv_and_incomplete_download_are_rejected(self):
        with tempfile.TemporaryDirectory() as directory:
            source = Path(directory) / "radiology.csv"
            source.write_text("note_id,subject_id,text\nfake,fake\n")
            with self.assertRaisesRegex(ValueError, "Malformed CSV"):
                sample_mimic(source, authorized=True)
            with self.assertRaisesRegex(ValueError, "crdownload"):
                sample_mimic(Path(directory) / "partial.csv.crdownload", authorized=True)

    def test_cli_end_to_end_complete_groups_and_no_overwrites(self):
        with tempfile.TemporaryDirectory() as directory:
            source = Path(directory) / "reports.jsonl"
            output = Path(directory) / "results"
            write_jsonl(source, synthetic_records())
            args = ["run", "--input", str(source), "--output", str(output),
                    "--split", "test", "--limit", "2", "--bootstrap", "20"]
            with contextlib.redirect_stdout(io.StringIO()):
                main(args)
            rows = [json.loads(line) for line in (output / "predictions.jsonl").read_text().splitlines()]
            self.assertEqual(len(rows), 10)
            self.assertEqual(len({r["group_id"] for r in rows}), 2)
            metrics = json.loads((output / "metrics.json").read_text())
            self.assertAlmostEqual(metrics["auroc"], .75)
            self.assertEqual(metrics["paired_ranking_accuracy"], .5)
            with self.assertRaises(FileExistsError):
                main(args)

    def test_restricted_artifacts_and_offline_gate(self):
        with tempfile.TemporaryDirectory() as directory:
            source = Path(directory) / "fictional-mimic.jsonl"
            write_jsonl(source, [{"record_id": "fake", "group_id": "fake", "source": "mimic",
                                 "variant": "observational", "label": None,
                                 "text": "FICTIONAL TEST DATA ONLY"}])
            args = ["run", "--input", str(source), "--output", str(Path(directory) / "public")]
            with self.assertRaises(PermissionError):
                main(args)
            with self.assertRaises(PermissionError):
                main(args + ["--authorized"])
            args = ["run", "--input", str(source),
                    "--output", str(Path(directory) / "outputs" / "private" / "experiment"),
                    "--authorized", "--model", "Qwen/Qwen2.5-0.5B-Instruct"]
            with patch("laudos.cli.Path.cwd", return_value=Path(directory)):
                with self.assertRaisesRegex(PermissionError, "offline"):
                    main(args)

    def test_llm_failures_remain_visible_in_saved_results(self):
        class FakeJudge:
            revision = "mock-not-a-model-result"
            torch = SimpleNamespace(cuda=SimpleNamespace(is_available=lambda: False))

            def __init__(self, *args):
                self.closed = False

            def generate(self, text):
                if "Something" in text:
                    raise ReportTooLong("Test over-context failure.")
                raw = "not JSON" if "IMPRESSION: No" in text else json.dumps(baseline(text))
                return raw, {"latency_seconds": 0.01, "input_tokens": 50, "output_tokens": 20}

            def close(self):
                self.closed = True

        with tempfile.TemporaryDirectory() as directory:
            source = Path(directory) / "reports.jsonl"
            output = Path(directory) / "results"
            write_jsonl(source, synthetic_records())
            args = ["run", "--input", str(source), "--output", str(output),
                    "--model", "Qwen/Qwen2.5-0.5B-Instruct", "--split", "test",
                    "--limit", "1", "--bootstrap", "0"]
            with patch("laudos.llm.LocalJudge", FakeJudge), contextlib.redirect_stdout(io.StringIO()):
                main(args)
            rows = [json.loads(line) for line in (output / "predictions.jsonl").read_text().splitlines()]
            self.assertEqual(len(rows), 5)
            self.assertEqual({row["status"] for row in rows}, {"ok", "invalid_output", "over_context"})
            failed = [row for row in rows if row["status"] != "ok"]
            self.assertTrue(all(row["quality"] is None and row["error"] for row in failed))
            metrics = json.loads((output / "metrics.json").read_text())
            self.assertEqual(metrics["score_coverage"], .6)
            self.assertEqual(metrics["paired_n_expected"], 4)
            self.assertEqual(metrics["paired_n_scored"], 2)


if __name__ == "__main__":
    unittest.main()
