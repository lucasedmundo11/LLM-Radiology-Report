"""Controlled synthetic evaluation with disjoint source groups, not clinical gold labels."""

import json
from pathlib import Path

from laudos.data import write_jsonl


def records():
    scenarios = [
        ("development", "wrist", "A small left wrist fracture is present.",
         "Small left wrist fracture.", "Small right wrist fracture.", "No left wrist fracture."),
        ("development", "pleura", "A moderate right pleural effusion is present.",
         "Moderate right pleural effusion.", "Moderate left pleural effusion.", "No right pleural effusion."),
        ("test", "subdural", "A small left subdural hemorrhage is present.",
         "Small left subdural hemorrhage.", "Small right subdural hemorrhage.", "No left subdural hemorrhage."),
        ("test", "renal", "Mild hydronephrosis of the left kidney is present.",
         "Mild left renal hydronephrosis.", "Mild right renal hydronephrosis.", "No left renal hydronephrosis."),
        ("test", "pneumo", "A trace right pneumothorax is present.",
         "Trace right pneumothorax.", "Trace left pneumothorax.", "No right pneumothorax."),
    ]
    result = []
    for split, group, finding, original, side, negation in scenarios:
        variants = [
            ("original", original, "boa"),
            ("laterality", side, "ruim"),
            ("negation", negation, "ruim"),
            ("vague", "Something is there. Details are unclear.", "regular"),
            ("missing_impression", "", "ruim"),
        ]
        for variant, impression, expected in variants:
            result.append({
                "record_id": f"{group}-{variant}", "group_id": group, "source": "synthetic",
                "split": split, "variant": variant, "expected_quality": expected,
                "text": f"INDICATION: Research example.\nFINDINGS: {finding}\n" +
                        (f"IMPRESSION: {impression}" if impression else ""),
                "label_basis": "Controlled text edits; not radiologist annotation.",
            })
    return result


def write(root):
    root = Path(root)
    for split in ("development", "test"):
        write_jsonl(root / f"{split}.jsonl", [row for row in records() if row["split"] == split])
    (root / "README.txt").write_text(
        "Entirely fictional data. Development/test have disjoint source groups.\n"
        "Test is held out from prompt adjustment; never claim clinical validation.\n"
        "Expected labels reflect controlled textual edits, not expert medical judgment.\n"
    )
