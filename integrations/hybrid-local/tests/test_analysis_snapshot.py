import importlib.util
import json
from pathlib import Path
import sqlite3
import unittest

spec = importlib.util.spec_from_file_location(
    "freeze_analysis", Path(__file__).resolve().parents[1] / "scripts/freeze_analysis.py"
)
module = importlib.util.module_from_spec(spec)
spec.loader.exec_module(module)


class AnalysisSnapshotTests(unittest.TestCase):
    def setUp(self):
        self.db = sqlite3.connect(":memory:")
        self.addCleanup(self.db.close)
        self.db.executescript("""
            CREATE TABLE metadata(key TEXT PRIMARY KEY,value TEXT);
            CREATE TABLE evaluations(
                input_row INTEGER,patient_token TEXT,quality TEXT,quality_status TEXT,
                agreement TEXT,agreement_status TEXT,elapsed_seconds REAL,result_json TEXT
            );
        """)
        metadata = {key: "DO_NOT_LEAK" for key in (
            "model", "revision", "source_sha256", "code_sha256", "prompt_sha256",
            "max_input_tokens", "max_new_tokens", "packages", "agent_configuration",
        )}
        metadata.update(processed_rows=3, completed=False, key_hex="SECRET_KEY")
        self.db.executemany("INSERT INTO metadata VALUES (?,?)",
                            [(key, json.dumps(value)) for key, value in metadata.items()])
        for index, patient, quality, agreement in (
            (1, "SECRET_PATIENT_A", "boa", "concordante"),
            (2, "SECRET_PATIENT_A", "ruim", "nao_avaliavel"),
            (3, "SECRET_PATIENT_B", None, None),
        ):
            result = {"scores": {dim: (0 if quality == "ruim" else 2) for dim in module.DIMENSIONS},
                      "criterion_sources": {dim: "rule" for dim in module.DIMENSIONS},
                      "evidence": "SECRET_CLINICAL_TEXT"}
            self.db.execute("INSERT INTO evaluations VALUES (?,?,?,?,?,?,?,?)", (
                index, patient, quality, "ok", agreement, "ok", 3, json.dumps(result),
            ))

    def test_denominators_and_private_fields_do_not_enter_aggregate(self):
        result = module.aggregate(self.db)
        self.assertEqual(result["n_notes"], 3)
        self.assertEqual(result["n_patients"], 2)
        self.assertEqual(result["counts"]["quality"]["unassessed"], 1)
        self.assertAlmostEqual(result["quality_coverage_percent"], 200 / 3)
        self.assertAlmostEqual(result["agreement_coverage_percent"], 100 / 3)
        self.assertEqual(result["poor_with_completeness_zero_percent"], 100)
        self.assertNotIn("SECRET_", json.dumps(result))

    def test_review_selection_is_reproducible_and_one_note_per_patient(self):
        selected = module.review_selection(self.db, 2, 42)
        self.assertEqual(selected, module.review_selection(self.db, 2, 42))
        patients = [
            self.db.execute("SELECT patient_token FROM evaluations WHERE input_row=?", (row,)).fetchone()[0]
            for row in selected
        ]
        self.assertEqual(len(set(patients)), 2)
        with self.assertRaises(ValueError):
            module.review_selection(self.db, 3, 42)

    def test_incomplete_checkpoint_is_rejected(self):
        self.db.execute("UPDATE metadata SET value='4' WHERE key='processed_rows'")
        with self.assertRaisesRegex(ValueError, "contiguous"):
            module.aggregate(self.db)


if __name__ == "__main__":
    unittest.main()
