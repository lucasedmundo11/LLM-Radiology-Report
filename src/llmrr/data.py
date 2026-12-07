"""Leitura das notas de radiologia do MIMIC-IV-Note e mapeamento de modalidade."""
from __future__ import annotations

import re
from pathlib import Path

import pandas as pd

from . import config

_MODIFIER = re.compile(r"^\s*(-\d+|___)")


def load_notes(path: Path | str | None = None, nrows: int | None = None) -> pd.DataFrame:
    """Lê o CSV de notas (no máximo 2M linhas, conforme readme do curso)."""
    path = Path(path) if path else config.DATA_RAW / config.NOTES_CSV
    nrows = min(nrows or 2_000_000, 2_000_000)
    df = pd.read_csv(path, nrows=nrows, usecols=["note_id", "subject_id", "hadm_id", "note_type", "charttime", "text"])
    df["text"] = df["text"].fillna("")
    return df


def load_detail(path: Path | str | None = None) -> pd.DataFrame:
    path = Path(path) if path else config.DATA_RAW / config.DETAIL_CSV
    return pd.read_csv(path)


def principal_exam_names(detail: pd.DataFrame) -> pd.Series:
    """Um exam_name por nota: o de menor field_ordinal que não seja modificador ('-76 …', '___')."""
    e = detail[detail.field_name == "exam_name"][["note_id", "field_ordinal", "field_value"]].copy()
    e["is_mod"] = e.field_value.astype(str).str.match(_MODIFIER)
    e = e.sort_values(["note_id", "is_mod", "field_ordinal"])
    return e.drop_duplicates("note_id").set_index("note_id").field_value


def addendum_note_ids(detail: pd.DataFrame) -> set[str]:
    """Notas RR que receberam adendo."""
    return set(detail.loc[detail.field_name == "addendum_note_id", "note_id"])


def modality(exam_name: object) -> str:
    s = str(exam_name).upper().strip()
    if s in ("NAN", "", "NONE") or _MODIFIER.match(s):
        return "sem_exame"
    if s.startswith("CHEST") and re.search(r"\b(PA|AP|PORT|PORTABLE|LAT)\b", s):
        return "RX_torax"
    if s.startswith(("CT ", "CTA ")) or s.startswith("CT"):
        return "TC"
    if s.startswith(("MR ", "MRA ", "MRI")) or s.startswith("MR"):
        return "RM"
    if re.search(r"(\bUS\b|U\.S\.|ULTRASOUND|DUPLEX|DOPP|SONO)", s):
        return "US"
    return "outros"


def attach_metadata(notes: pd.DataFrame, detail: pd.DataFrame) -> pd.DataFrame:
    ex = principal_exam_names(detail)
    out = notes.copy()
    out["exam_name"] = out.note_id.map(ex)
    out["modality"] = out.exam_name.map(modality)
    out["has_addendum"] = out.note_id.isin(addendum_note_ids(detail))
    return out
