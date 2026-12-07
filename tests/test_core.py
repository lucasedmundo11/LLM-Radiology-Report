"""Testes com laudos sintéticos (nenhum texto do MIMIC é versionado)."""
import difflib
import random

import pandas as pd
import pytest

from llmrr import config
from llmrr.data import modality, principal_exam_names
from llmrr.metrics import note_metrics
from llmrr.perturb import impression_units, inject
from llmrr.sampling import build_sample, eligible
from llmrr.sections import parse_sections

REPORT = """EXAMINATION:  CHEST (PA AND LAT)

INDICATION:  ___ year old man with cough, evaluate for pneumonia.

TECHNIQUE:  Chest PA and lateral

COMPARISON:  ___

FINDINGS:

There is a small left pleural effusion. No pneumothorax. Heart size is mildly
enlarged. Mild pulmonary edema.

IMPRESSION:

1. Small left pleural effusion.
2. Mild pulmonary edema.  No pneumothorax.
"""

REPORT_PROSE = """FINDINGS:  Liver is normal. PANCREAS: unremarkable.

IMPRESSION:  Right lower lobe opacity, likely atelectasis. No acute fracture.
"""


def n_change_blocks(a: str, b: str) -> int:
    sm = difflib.SequenceMatcher(None, a, b, autojunk=False)
    return sum(1 for op in sm.get_opcodes() if op[0] != "equal")


def test_sections_basic():
    s = parse_sections(REPORT)
    assert {"EXAMINATION", "INDICATION", "TECHNIQUE", "COMPARISON", "FINDINGS", "IMPRESSION"} <= set(s)
    assert s["IMPRESSION"].startswith("1. Small left")


def test_subheaders_stay_in_findings():
    s = parse_sections(REPORT_PROSE)
    assert "PANCREAS" in s["FINDINGS"] and "PANCREAS" not in s


def test_impression_units():
    assert len(impression_units(REPORT)) == 2
    assert len(impression_units(REPORT_PROSE)) == 2


@pytest.mark.parametrize("et", config.ERROR_TYPES)
@pytest.mark.parametrize("seed", range(5))
def test_each_injector_single_change(et, seed):
    p = inject(et, REPORT, random.Random(seed), modality="RX_torax")
    assert p is not None and p.error_type == et
    assert p.text != REPORT
    # alteração confinada à IMPRESSION
    head = REPORT.split("IMPRESSION:")[0]
    assert p.text.startswith(head)
    # erro ortográfico/lado/outros = 1 bloco contíguo (omissão/inserção também)
    blocks = n_change_blocks(REPORT, p.text)
    assert blocks >= 1 and (blocks <= 2 if et == "ortografia" else True)
    assert p.before in REPORT
    if p.after:
        assert p.after in p.text


def test_omission_requires_two_units():
    one = "FINDINGS: x y.\n\nIMPRESSION: No acute process.\n"
    assert inject("omissao", one, random.Random(0)) is None


def test_omission_skips_negative_units():
    rep = ("FINDINGS: Large right effusion.\n\nIMPRESSION:\n1. No pneumothorax.\n"
           "2. Large right pleural effusion.\n3. Dr. ___ was notified.\n")
    p = inject("omissao", rep, random.Random(0))
    assert "effusion" in p.before and "pneumothorax" not in p.before
    only_neg = "FINDINGS: ok.\n\nIMPRESSION: No acute process. No fracture.\n"
    assert inject("omissao", only_neg, random.Random(0)) is None


def test_insertion_region_aware():
    from llmrr.perturb import region
    head = "EXAMINATION: CT HEAD W/O CONTRAST\nFINDINGS: No intracranial hemorrhage. Ventricles normal.\n\nIMPRESSION: No acute intracranial process. Mild atrophy.\n"
    assert region(head) == "head"
    p = inject("insercao", head, random.Random(0), modality="TC")
    assert any(k in p.after.lower() for k in ("infarct", "mass"))


def test_laterality_swaps_case():
    p = inject("lateralidade", REPORT, random.Random(0))
    assert p.before.lower() in {"left", "right"} and p.after.lower() != p.before.lower()


def test_insertion_term_absent_before():
    p = inject("insercao", REPORT, random.Random(1), modality="RX_torax")
    assert "pneumothorax" not in p.after.lower() and "effusion" not in p.after.lower()
    assert p.after.startswith("3.")  # mantém a numeração


def test_metrics():
    m = note_metrics(REPORT)
    assert m["n_core_sections"] == 6 and m["hedges"] == 0 and m["deid_tokens"] == 2


def test_modality_and_exam_names():
    assert modality("CHEST (PA & LAT)") == "RX_torax"
    assert modality("CT HEAD W/O CONTRAST") == "TC"
    assert modality("MR HEAD W & W/O CONTRAST") == "RM"
    assert modality("LIVER OR GALLBLADDER US (SINGLE ORGAN)") == "US"
    assert modality("-76 BY SAME PHYSICIAN") == "sem_exame"
    d = pd.DataFrame({"note_id": ["a", "a"], "field_name": ["exam_name"] * 2, "field_ordinal": [1, 2],
                      "field_value": ["-59 DISTINCT PROCEDURAL SERVICE", "CT HEAD W/O CONTRAST"]})
    assert principal_exam_names(d)["a"] == "CT HEAD W/O CONTRAST"


def test_sampling_balanced():
    rows = []
    for mod in config.MODALITIES:
        for i in range(40):
            rows.append({"note_id": f"{mod}-{i}", "subject_id": hash((mod, i)) % 10**9, "note_type": "RR",
                         "modality": mod, "exam_name": mod, "has_addendum": False, "text": REPORT})
    notes = pd.DataFrame(rows)
    el = eligible(notes)
    orig, pert = build_sample(el, n_per_modality=10)
    assert len(orig) == len(pert) == 50
    assert pert.error_type.value_counts().eq(10).all()
    assert orig.modality.value_counts().eq(10).all()
    assert orig.subject_id.is_unique
    # determinístico
    orig2, pert2 = build_sample(el, n_per_modality=10)
    assert orig.note_id.tolist() == orig2.note_id.tolist() and pert.text.tolist() == pert2.text.tolist()


def test_baseline_rules():
    from collections import Counter
    from llmrr.baseline import judge
    vocab = Counter({w: 100 for w in "small left pleural effusion mild pulmonary edema pneumothorax".split()})
    clean = judge(REPORT, vocab)
    assert not clean["laterality"] and not clean["spelling"]
    swapped = REPORT.replace("1. Small left pleural", "1. Small right pleural")
    assert judge(swapped, vocab)["laterality"]
    typo = REPORT.replace("2. Mild pulmonary edema", "2. Mild pulmonary edmea")
    assert judge(typo, vocab)["spelling"]
