import contextlib
import csv
import io
import sqlite3
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from laudos.llm import ReportTooLong
from laudos.llm_analysis import ResearchAgents, run


class StubAgents(ResearchAgents):
    def __init__(self, **kwargs):
        self.model_id = "test-only-not-a-real-model"
        self.revision = "test-revision"
        self.inputs_seen = []

    def classify(self, system, data, labels):
        self.inputs_seen.append(data)
        if "OVER_CONTEXT" in data:
            raise ReportTooLong("Test failure.")
        return next(iter(labels.values())), {}

    def reconstruct(self, findings):
        self.inputs_seen.append(findings)
        return "No acute abnormality.", True

    def close(self):
        pass


class AgentTests(unittest.TestCase):
    def test_impression_is_withheld_until_comparison(self):
        agents = StubAgents()
        report = "FINDINGS: Clear lungs.\nIMPRESSION: UNIQUE_PHYSICIAN_CONCLUSION"
        result = agents.analyze(report)
        self.assertEqual(result["quality"], "boa")
        self.assertNotIn("UNIQUE_PHYSICIAN_CONCLUSION", agents.inputs_seen[1])
        self.assertIn("UNIQUE_PHYSICIAN_CONCLUSION", agents.inputs_seen[2])
        self.assertEqual(result["agreement"], "concordante")

    def test_missing_findings_and_context_do_not_become_normal_results(self):
        agents = StubAgents()
        result = agents.analyze("IMPRESSION: No abnormality.")
        self.assertEqual(result["reconstruction_status"], "missing_findings")
        self.assertIsNone(result["agreement"])
        result = agents.analyze("FINDINGS: OVER_CONTEXT")
        self.assertEqual(result["quality_status"], "over_context")
        self.assertIsNone(result["quality"])

    def test_generation_limit_skips_agreement(self):
        agents = StubAgents()
        with patch.object(agents, "reconstruct", return_value=("Incomplete impression", False)):
            result = agents.analyze("FINDINGS: Example.\nIMPRESSION: Example.")
        self.assertEqual(result["agreement_status"], "generation_limit")
        self.assertIsNone(result["agreement"])

    def test_one_note_commit_survives_interruption_and_resume(self):
        class Interrupted(StubAgents):
            count = 0

            def analyze(self, text):
                self.count += 1
                if self.count == 2:
                    raise KeyboardInterrupt()
                return super().analyze(text)

        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            source = root / "input.csv"
            with source.open("w", newline="") as stream:
                writer = csv.writer(stream)
                writer.writerow(["note_id", "subject_id", "text"])
                for i in range(3):
                    writer.writerow([f"fictional-{i}", "fictional-patient",
                                     "FINDINGS: Clear lungs.\nIMPRESSION: No acute abnormality."])
            output = root / "outputs/private/test"
            with (patch("laudos.cli.Path.cwd", return_value=root),
                  patch("laudos.llm_analysis.importlib.metadata.version", return_value="test-version"),
                  contextlib.redirect_stdout(io.StringIO())):
                with self.assertRaises(KeyboardInterrupt):
                    run(source, output, True, agent_factory=Interrupted)
                with sqlite3.connect(output / "agents.sqlite") as db:
                    self.assertEqual(db.execute("SELECT COUNT(*) FROM evaluations").fetchone()[0], 1)
                db.close()
                final = run(source, output, True, agent_factory=StubAgents)
                again = run(source, output, True, agent_factory=StubAgents)
            self.assertTrue(final["completed"])
            self.assertEqual(final["n_notes"], 3)
            self.assertEqual(final["n_patients"], 1)
            self.assertEqual(again, final)

    def test_degenerate_output_is_not_compared(self):
        agents = StubAgents()
        with patch.object(agents, "reconstruct", return_value=("!" * 20, True)):
            result = agents.analyze("FINDINGS: Example.\nIMPRESSION: Example.")
        self.assertEqual(result["agreement_status"], "degenerate_output")
        self.assertIsNone(result["agreement"])


if __name__ == "__main__":
    unittest.main()
