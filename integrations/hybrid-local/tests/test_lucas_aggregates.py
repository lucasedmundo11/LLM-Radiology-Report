import importlib.util
from pathlib import Path
import unittest

spec = importlib.util.spec_from_file_location(
    "import_lucas", Path(__file__).resolve().parents[1] / "scripts/import_lucas_aggregates.py"
)
module = importlib.util.module_from_spec(spec)
spec.loader.exec_module(module)


class LucasAggregateTests(unittest.TestCase):
    def table(self):
        names = [r"Ensemble-5$^\ast$", *[f"model-{i}" for i in range(8)]]
        return "Modelo & Sensibilidade & Especificidade & AUROC & Se90 \\\\\n" + "\n".join(
            name + r" & 0,61 [0,56--0,67] & 0,87 [0,83--0,91] & 0,75 [0,72--0,78] & 0,29 \\"
            for name in names
        )

    def test_import_preserves_metric_scale_intervals_and_posthoc_status(self):
        rows = module.parse_detection(self.table())
        self.assertEqual(len(rows), 9)
        self.assertEqual(rows[0]["model"], "Ensemble-5")
        self.assertTrue(rows[0]["exploratory_posthoc"])
        self.assertEqual(rows[1]["auroc"]["estimate"], .75)
        self.assertEqual(rows[1]["auroc"]["ci95"], [.72, .78])
        self.assertEqual(rows[1]["sensitivity_at_specificity_90"], .29)

    def test_corrupted_source_table_fails_instead_of_inventing_values(self):
        for text in (self.table().replace("0,75 [0,72--0,78]", "1,75 [0,72--0,78]", 1),
                     self.table().replace("0,29", "unknown", 1),
                     self.table().replace("model-7", "model-6")):
            with self.assertRaises(ValueError):
                module.parse_detection(text)


if __name__ == "__main__":
    unittest.main()
