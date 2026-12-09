import importlib.util
import json
from pathlib import Path
import sqlite3
import tempfile
import unittest

spec = importlib.util.spec_from_file_location(
    "checkpoint_monitor", Path(__file__).resolve().parents[1] / "monitor/server.py"
)
monitor_module = importlib.util.module_from_spec(spec)
spec.loader.exec_module(monitor_module)


class MonitorTests(unittest.TestCase):
    def setUp(self):
        self.directory = tempfile.TemporaryDirectory()
        self.addCleanup(self.directory.cleanup)
        self.path = Path(self.directory.name) / "checkpoint.sqlite"
        with sqlite3.connect(self.path) as db:
            db.executescript("""
                CREATE TABLE metadata(key TEXT PRIMARY KEY, value TEXT);
                CREATE TABLE evaluations(
                    input_row INTEGER UNIQUE, quality TEXT, quality_status TEXT,
                    agreement TEXT, agreement_status TEXT, elapsed_seconds REAL,
                    note_token TEXT, patient_token TEXT, result_json TEXT
                );
            """)
            db.executemany("INSERT INTO metadata VALUES (?,?)", [
                ("model", json.dumps("Qwen2.5-1.5B-Instruct-GGUF")),
                ("completed", "false"), ("processed_rows", "2"),
                ("code_sha256", json.dumps("fixed")), ("key_hex", json.dumps("DO_NOT_EXPOSE_KEY")),
            ])
            db.executemany("INSERT INTO evaluations VALUES (?,?,?,?,?,?,?,?,?)", [
                (1, "boa", "ok", "concordante", "ok", 2.0, "DO_NOT_EXPOSE_ID",
                 "DO_NOT_EXPOSE_PATIENT", '{"text":"DO_NOT_EXPOSE_REPORT"}'),
                (2, None, "invalid_output", None, "invalid_generation", 4.0,
                 "OTHER_ID", "OTHER_PATIENT", '{"evidence":"DO_NOT_EXPOSE_EVIDENCE"}'),
            ])
        self.time = 0
        self.monitor = monitor_module.Monitor(self.path, 4, clock=lambda: self.time)

    def test_aggregate_only_payload_with_failure_and_coverage_denominators(self):
        result = self.monitor.snapshot()
        self.assertEqual(result["saved"], 2)
        self.assertEqual(result["progress_percent"], 50)
        self.assertEqual(result["quality_counts"], {"boa": 1, "nao_classificavel": 1})
        self.assertEqual(result["quality_coverage_percent"], 50)
        self.assertEqual(result["agreement_coverage_percent"], 50)
        self.assertEqual(result["mean_inference_seconds"], 3)
        self.assertIsNone(result["observed_eta_seconds"])
        self.assertNotIn("DO_NOT_EXPOSE", json.dumps(result))

    def test_incremental_refresh_does_not_double_count_and_uses_observed_rate(self):
        self.monitor.snapshot()
        with sqlite3.connect(self.path) as db:
            db.execute("INSERT INTO evaluations VALUES (3,'ruim','ok','nao_avaliavel','ok',3,?,?,?)",
                       ("PRIVATE_ID", "PRIVATE_PATIENT", "PRIVATE_RESULT"))
            db.execute("UPDATE metadata SET value='3' WHERE key='processed_rows'")
        self.time = 60
        result = self.monitor.snapshot()
        self.assertEqual(result["saved"], 3)
        self.assertEqual(sum(result["quality_counts"].values()), 3)
        self.assertEqual(result["observed_reports_per_minute"], 1)
        self.assertEqual(result["observed_eta_seconds"], 60)
        self.time = 61
        self.assertEqual(self.monitor.snapshot()["saved"], 3)
        self.time = 160
        self.assertEqual(self.monitor.snapshot()["activity"], "no_recent_progress")

    def test_readonly_connection_blocks_writes_and_inconsistent_offset_is_explicit(self):
        db = monitor_module.readonly_connection(self.path)
        try:
            with self.assertRaises(sqlite3.OperationalError):
                db.execute("DELETE FROM evaluations")
        finally:
            db.close()
        self.monitor.snapshot()
        with sqlite3.connect(self.path) as db:
            db.execute("UPDATE metadata SET value='1' WHERE key='processed_rows'")
        self.time = 60
        with self.assertRaisesRegex(ValueError, "reset"):
            self.monitor.snapshot()


if __name__ == "__main__":
    unittest.main()
