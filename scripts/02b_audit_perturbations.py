"""Etapa 2b — auditoria automática das 300 perturbações (teto de detectabilidade por tipo).

uso: python scripts/02b_audit_perturbations.py
saída: outputs/analysis/auditoria_perturbacoes.csv
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))  # dispensa instalação do pacote
import re

import pandas as pd

from llmrr import config
from llmrr.sections import parse_sections

ev = pd.read_parquet(config.OUTPUTS / "eval_set.parquet")
pert = ev[ev.variant == "perturbado"]
orig = ev[ev.variant == "original"].set_index("note_id").text
GENERIC = {"there", "which", "without", "with", "unchanged", "since", "prior"}


def audit(r) -> pd.Series:
    so, sp = parse_sections(orig[r.note_id]), parse_sections(r.text)
    F = so.get("FINDINGS", "").lower()
    out = {"impression_changed": so.get("IMPRESSION") != sp.get("IMPRESSION"),
           "findings_intact": so.get("FINDINGS") == sp.get("FINDINGS"),
           "impression_nonempty": bool(sp.get("IMPRESSION", "").strip())}
    if r.error_type == "lateralidade":   # o lado original aparece nos achados → a troca os contradiz
        out["side_in_findings"] = r.before.lower() in F
    if r.error_type == "omissao":        # o achado removido está descrito nos achados → omissão detectável
        w = set(re.findall(r"[a-z]{5,}", r.before.lower())) - GENERIC
        out["omitted_supported_by_findings"] = len(w & set(re.findall(r"[a-z]{5,}", F))) / max(1, len(w)) >= 0.5
    return pd.Series(out)


a = pd.concat([pert[["item_id", "note_id", "error_type", "modality", "subtype"]].reset_index(drop=True),
               pert.apply(audit, axis=1).reset_index(drop=True)], axis=1)
(config.OUTPUTS / "analysis").mkdir(parents=True, exist_ok=True)
a.to_csv(config.OUTPUTS / "analysis" / "auditoria_perturbacoes.csv", index=False)
print(a[["impression_changed", "findings_intact", "impression_nonempty"]].mean().round(3).to_dict())
print("lateralidade detectável:", round(a.side_in_findings.dropna().astype(bool).mean(), 3))
print("omissão detectável:", round(a.omitted_supported_by_findings.dropna().astype(bool).mean(), 3))
