import contextlib
import importlib.util
import io
import json
import sys
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from laudos.data import write_jsonl
from laudos.validation_set import records


def module(name):
    path = Path(__file__).resolve().parents[1] / "scripts" / f"{name}.py"
    spec = importlib.util.spec_from_file_location(name, path)
    loaded = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(loaded)
    return loaded


class ReviewProtocolTests(unittest.TestCase):
    def test_source_groups_are_disjoint_and_labels_are_not_expert_annotations(self):
        rows = records()
        dev = {r["group_id"] for r in rows if r["split"] == "development"}
        test = {r["group_id"] for r in rows if r["split"] == "test"}
        self.assertFalse(dev & test)
        self.assertTrue(all(r["source"] == "synthetic" and "not radiologist" in r["label_basis"] for r in rows))

    def test_blank_blinded_forms_produce_pending_not_fake_agreement(self):
        prepare = module("prepare_human_review")
        score = module("score_human_review")
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            source, output = root / "input.jsonl", root / "forms"
            write_jsonl(source, records()[:3])
            with patch.object(sys, "argv", ["prepare", "--input", str(source), "--output", str(output)]):
                prepare.main()
            content = (output / "review_items.jsonl").read_text()
            self.assertNotIn("expected_quality", content)
            self.assertNotIn("label_basis", content)
            with patch.object(sys, "argv", [
                "score", "--reviewer-a", str(output / "reviewer_a.csv"),
                "--reviewer-b", str(output / "reviewer_b.csv"),
                "--output", str(output / "agreement.json"),
            ]), contextlib.redirect_stdout(io.StringIO()):
                score.main()
            result = json.loads((output / "agreement.json").read_text())
            self.assertEqual(result["status"], "pending")
            self.assertEqual(result["n_paired_annotations"], 0)
            self.assertIsNone(result["cohen_kappa"])

    def test_missing_prediction_does_not_leave_partial_review_forms(self):
        prepare = module("prepare_human_review")
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            source, output = root / "input.jsonl", root / "forms"
            predictions = root / "predictions.json"
            write_jsonl(source, records()[:3])
            predictions.write_text("[]")
            with patch.object(sys, "argv", [
                "prepare", "--input", str(source), "--output", str(output),
                "--predictions", str(predictions),
            ]), self.assertRaisesRegex(ValueError, "Every assigned"):
                prepare.main()
            self.assertFalse(output.exists())

    def test_kappa_and_unassessed_classification_denominators(self):
        score = module("score_human_review")
        self.assertAlmostEqual(score.kappa(["boa", "regular", "ruim"], ["boa", "ruim", "ruim"]), .5)
        self.assertIsNone(score.kappa([], []))
        self.assertIsNone(score.kappa(["boa"], ["boa"]))
        benchmark = module("benchmark_hybrid")
        result = benchmark.classification_metrics([
            {"expected_quality": "boa", "quality": "boa"},
            {"expected_quality": "ruim", "quality": None},
        ], "quality")
        self.assertEqual(result["coverage"], .5)
        self.assertEqual(result["accuracy_all_cases_failures_not_correct"], .5)

    def test_reference_evaluation_never_turns_blanks_into_accuracy(self):
        evaluate = module("evaluate_human_reference").evaluate
        result = evaluate({"a": {"quality": ""}}, {"a": {"quality": "boa"}}, "quality")
        self.assertEqual(result["status"], "pending")
        self.assertIsNone(result["accuracy_abstentions_not_correct"])
        self.assertIsNone(result["confusion_matrix"])

    def test_reference_abstention_denominators_and_human_unassessed_are_explicit(self):
        evaluate = module("evaluate_human_reference").evaluate
        reference = {"a": {"quality": "boa"}, "b": {"quality": "ruim"},
                     "c": {"quality": "nao_avaliavel"}}
        predictions = {"a": {"quality": "boa"}, "b": {"quality": None}, "c": {"quality": "ruim"}}
        result = evaluate(reference, predictions, "quality")
        self.assertEqual(result["status"], "complete")
        self.assertEqual(result["n_reference_assessable"], 2)
        self.assertEqual(result["n_reference_unassessed"], 1)
        self.assertEqual(result["accuracy_abstentions_not_correct"], .5)
        self.assertEqual(result["model_coverage_on_assessable"], .5)
        self.assertEqual(result["confusion_matrix"]["ruim"]["abstention"], 1)
        reference["a"]["quality"] = "invented"
        with self.assertRaises(ValueError):
            evaluate(reference, predictions, "quality")


if __name__ == "__main__":
    unittest.main()
