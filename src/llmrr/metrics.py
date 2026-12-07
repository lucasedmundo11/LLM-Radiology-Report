"""Métricas determinísticas de qualidade por laudo (dimensões D1 e D4 por regras)."""
from __future__ import annotations

import re

import pandas as pd

from .sections import CORE_SECTIONS, parse_sections

HEDGING = re.compile(
    r"\b(cannot be (?:excluded|ruled out)|can ?not be excluded|possibl[ey]|probabl[ey]|may represent|"
    r"could represent|likely|suggest(?:s|ive)?|questionable|equivocal|not excluded|"
    r"versus|vs\.?|indeterminate|concerning for|compatible with)\b",
    re.I,
)
WORD = re.compile(r"[A-Za-z]+")
_SENT = re.compile(r"[.!?]+(?:\s|$)")


def _words(s: str) -> list[str]:
    return WORD.findall(s)


def _flesch_reading_ease(text: str) -> float:
    words = _words(text)
    if not words:
        return float("nan")
    sentences = max(1, len(_SENT.findall(text)))
    syll = sum(max(1, len(re.findall(r"[aeiouy]+", w.lower()))) for w in words)
    return 206.835 - 1.015 * (len(words) / sentences) - 84.6 * (syll / len(words))


def note_metrics(text: str) -> dict:
    sec = parse_sections(text)
    n_words = len(_words(text))
    f_words = len(_words(sec.get("FINDINGS", "")))
    i_words = len(_words(sec.get("IMPRESSION", "")))
    hedges = len(HEDGING.findall(text))
    m = {f"has_{s.lower()}": s in sec and bool(sec[s].strip()) for s in CORE_SECTIONS}
    m.update(
        n_core_sections=sum(m.values()),
        n_chars=len(text),
        n_words=n_words,
        findings_words=f_words,
        impression_words=i_words,
        impression_findings_ratio=(i_words / f_words) if f_words else float("nan"),
        hedges=hedges,
        hedges_per_100w=100 * hedges / n_words if n_words else 0.0,
        deid_tokens=text.count("___"),
        flesch=_flesch_reading_ease(text),
        has_recommendation=bool(re.search(r"\brecommend", text, re.I)),
    )
    return m


def compute_metrics(notes: pd.DataFrame) -> pd.DataFrame:
    rows = [note_metrics(t) for t in notes["text"].tolist()]
    return pd.concat([notes.drop(columns=["text"]).reset_index(drop=True), pd.DataFrame(rows)], axis=1)


def describe_by(metrics: pd.DataFrame, by: str = "modality") -> pd.DataFrame:
    """Média, mediana e quartis por grupo para as principais métricas (Tabela 1)."""
    cols = ["n_words", "findings_words", "impression_words", "n_core_sections", "hedges_per_100w", "flesch"]
    g = metrics.groupby(by)[cols]
    q = g.quantile([0.25, 0.5, 0.75]).unstack()
    q.columns = [f"{c}_q{int(p*100)}" for c, p in q.columns]
    mean = g.mean().add_suffix("_mean")
    pres = metrics.groupby(by)[[f"has_{s.lower()}" for s in CORE_SECTIONS]].mean()
    n = metrics.groupby(by).size().rename("n")
    return pd.concat([n, mean, q, pres], axis=1)
