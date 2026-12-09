import contextlib
import csv
import io
import json
import sqlite3
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from laudos.population import extract, process


class PopulationTests(unittest.TestCase):
    def test_assertions_sections_and_no_health_inference(self):
        text = (
            "INDICATION: History of pneumonia.\n"
            "FINDINGS: No pleural effusion or pneumothorax. Possible pneumonia.\n"
            "IMPRESSION: No change in pulmonary edema. Fracture is absent."
        )
        status, mentions = extract(text)
        self.assertEqual(status, "ok")
        values = {(m["term"], m["state"]) for m in mentions}
        self.assertIn(("effusion", "negated"), values)
        self.assertIn(("pneumothorax", "negated"), values)
        self.assertIn(("pneumonia", "uncertain"), values)
        self.assertIn(("pulmonary_edema", "affirmed"), values)
        self.assertIn(("fracture", "negated"), values)
        self.assertNotIn(("pneumonia", "historical"), values)
        self.assertTrue(all(m["evidence"] in text for m in mentions))
        self.assertEqual(extract("HISTORY: pneumonia.")[0], "unassessed_sections")
        self.assertEqual(extract("FINDINGS: Clear lungs.")[0], "no_vocabulary_match")
        self.assertEqual(extract("")[0], "empty_text")

    def fixture(self, root):
        source = root / "input.csv"
        with source.open("w", newline="") as stream:
            writer = csv.writer(stream)
            writer.writerow(["note_id", "subject_id", "text"])
            for index in range(5):
                writer.writerow([f"fake-note-{index}", f"fake-patient-{index // 2}",
                                 "FINDINGS: Pleural effusion.\nIMPRESSION: No pneumothorax."])
        return source

    def test_resume_multiline_grouped_frequencies_and_same_completed_job(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            source = self.fixture(root)
            output = root / "outputs/private/job"
            with patch("laudos.cli.Path.cwd", return_value=root), contextlib.redirect_stdout(io.StringIO()):
                first = process(source, output, True, batch_size=2, stop_after=3)
                self.assertFalse(first["completed"])
                self.assertEqual(first["n_notes"], 3)
                second = process(source, output, True, batch_size=2)
                third = process(source, output, True, batch_size=2)
            self.assertTrue(second["completed"])
            self.assertEqual(second["n_notes"], 5)
            self.assertEqual(second["n_patients"], 3)
            self.assertEqual(second, third)
            effusion = next(f for f in second["frequencies"] if f["term"] == "effusion")
            self.assertEqual(effusion["affirmed_notes"], 5)
            self.assertEqual(effusion["affirmed_patients"], 3)
            with (output / "notes.csv").open() as stream:
                exported = list(csv.DictReader(stream))
            self.assertEqual(len(exported), 5)
            self.assertNotIn("fake-patient", (output / "patients.csv").read_text())
            self.assertTrue(all(len(row["note_token"]) == 64 for row in exported))

    def test_interruption_rolls_back_only_uncommitted_batch(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            source = self.fixture(root)
            output = root / "outputs/private/job"
            calls = 0

            def interrupted(text):
                nonlocal calls
                calls += 1
                if calls == 4:
                    raise KeyboardInterrupt()
                return extract(text)

            with patch("laudos.cli.Path.cwd", return_value=root), contextlib.redirect_stdout(io.StringIO()):
                with self.assertRaises(KeyboardInterrupt):
                    process(source, output, True, batch_size=2, extractor=interrupted)
                db = sqlite3.connect(output / "results.sqlite")
                self.assertEqual(db.execute("SELECT COUNT(*) FROM notes").fetchone()[0], 2)
                committed = json.loads(db.execute(
                    "SELECT value FROM metadata WHERE key='processed_rows'"
                ).fetchone()[0])
                self.assertEqual(committed, 2)
                db.close()
                final = process(source, output, True, batch_size=2)
            self.assertEqual(final["n_notes"], 5)

    def test_source_changes_and_missing_authorization_rejected(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            source = self.fixture(root)
            output = root / "outputs/private/job"
            with patch("laudos.cli.Path.cwd", return_value=root), contextlib.redirect_stdout(io.StringIO()):
                with self.assertRaises(PermissionError):
                    process(source, output)
                process(source, output, True, stop_after=2)
                with source.open("a") as stream:
                    stream.write("fake-extra,fake-extra,FINDINGS: pneumonia.\n")
                with self.assertRaisesRegex(ValueError, "changed"):
                    process(source, output, True)


if __name__ == "__main__":
    unittest.main()
