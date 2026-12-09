import unittest

from laudos.evaluate import InvalidEvaluation
from laudos.hybrid import HybridAgents, explicit_rules, independent_compare, merge_review


class HybridTests(unittest.TestCase):
    def test_explicit_missing_section_and_side_override_llm(self):
        report = ("FINDINGS: A left pleural effusion is present.\n"
                  "IMPRESSION: Right pleural effusion.")
        model = {"scores": dict.fromkeys(("completeness", "consistency", "clarity", "conclusion"), 2),
                 "issues": []}
        result = merge_review(model, explicit_rules(report), report)
        self.assertEqual(result["quality"], "ruim")
        self.assertEqual(result["scores"]["consistency"], 0)
        self.assertEqual(result["criterion_sources"]["consistency"], "rule")
        self.assertTrue(all(issue["evidence"] in report for issue in result["issues"]))
        report = "FINDINGS: A left pleural effusion is present."
        result = merge_review(model, explicit_rules(report), report)
        self.assertEqual(result["quality"], "ruim")
        self.assertEqual(result["scores"]["completeness"], 0)

    def test_no_hard_conflict_for_uncertainty_bilateral_or_different_anatomy(self):
        for findings, impression in (
            ("Possible left pleural effusion.", "No left pleural effusion."),
            ("Left pleural effusion. Right pleural effusion.", "Right pleural effusion."),
            ("Left wrist fracture.", "Right rib fracture."),
            ("Bilateral pleural effusions.", "Left pleural effusion."),
        ):
            rules = explicit_rules(f"FINDINGS: {findings}\nIMPRESSION: {impression}")
            self.assertIsNone(rules["scores"]["consistency"])

    def test_polarity_and_unsupported_equivalence_are_separate(self):
        result = independent_compare("Left pleural effusion.", "No left pleural effusion.")
        self.assertEqual(result["label"], "discordante")
        self.assertEqual(independent_compare("Left pleural effusion.", "Something is unclear.")["label"],
                         "nao_avaliavel")
        self.assertEqual(independent_compare("Left pleural effusion.", "Left pleural effusion.")["label"],
                         "concordante")

    def test_unknown_structure_and_invalid_model_do_not_become_good(self):
        report = "Unstructured text with no recognizable sections."
        result = merge_review(None, explicit_rules(report), report)
        self.assertIsNone(result["quality"])
        self.assertTrue(all(value is None for value in result["scores"].values()))

    def test_model_issues_require_literal_evidence(self):
        report = "FINDINGS: Clear lungs.\nIMPRESSION: Clear lungs."
        with self.assertRaises(InvalidEvaluation):
            merge_review({"scores": {"completeness": 2, "consistency": 2, "clarity": 1, "conclusion": 2},
                          "issues": [{"dimension": "clarity", "evidence": "invented", "explanation": "vague"}]},
                         explicit_rules(report), report)

    def test_reconstruction_does_not_receive_physician_and_comparator_is_not_llm(self):
        class Backend:
            model_id, revision, package_names, configuration = "test", "test", (), {}

            def json(self, system, data, schema):
                return {dim: {"score": 2, "evidence": None, "explanation": None}
                        for dim in ("completeness", "consistency", "clarity", "conclusion")}

            def text(self, system, findings):
                self.seen = findings
                return "Left pleural effusion.", True

            def close(self):
                pass

        backend = Backend()
        result = HybridAgents(backend).analyze(
            "FINDINGS: Left pleural effusion.\nIMPRESSION: No left pleural effusion."
        )
        self.assertNotIn("No left", backend.seen)
        self.assertEqual(result["agreement"], "discordante")
        self.assertEqual(result["comparison"]["method"], "explicit_rule")
        self.assertTrue(result["human_review_required"])


if __name__ == "__main__":
    unittest.main()
