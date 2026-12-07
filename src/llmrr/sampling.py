"""Seleção da amostra estratificada e geração do conjunto perturbado."""
from __future__ import annotations

import random

import pandas as pd

from . import config
from .perturb import inject
from .sections import parse_sections


def eligible(notes: pd.DataFrame) -> pd.DataFrame:
    """Laudos RR com FINDINGS e IMPRESSION não vazias, sem adendo, tamanho entre P5 e P95."""
    df = notes[(notes.note_type == "RR") & notes.modality.isin(config.MODALITIES)].copy()
    if "has_addendum" in df:
        df = df[~df.has_addendum]
    secs = df.text.map(parse_sections)
    df = df[secs.map(lambda s: bool(s.get("FINDINGS", "").strip()) and bool(s.get("IMPRESSION", "").strip()))]
    lo, hi = df.text.str.len().quantile([0.05, 0.95])
    return df[df.text.str.len().between(lo, hi)]


def build_sample(
    elig: pd.DataFrame,
    n_per_modality: int = config.N_PER_MODALITY,
    seed: int = config.SEED,
) -> tuple[pd.DataFrame, pd.DataFrame]:
    """Retorna (originais, perturbados).

    Para cada modalidade, sorteia laudos (máx. 1 por paciente) e atribui n/5 de cada
    tipo de erro; se o erro não for aplicável ao laudo, passa ao próximo candidato do
    mesmo estrato. Garante 60 por tipo de erro e 60 por modalidade (com n=60).
    """
    rng = random.Random(seed)
    per_type = n_per_modality // len(config.ERROR_TYPES)
    used_subjects: set[int] = set()
    originals, perturbed = [], []
    for mod in config.MODALITIES:
        pool = elig[elig.modality == mod].sample(frac=1.0, random_state=seed + config.MODALITIES.index(mod))
        pool = pool.drop_duplicates("subject_id")
        it = iter(pool.itertuples(index=False))
        for et in config.ERROR_TYPES:
            got = 0
            while got < per_type:
                row = next(it)  # StopIteration aqui => estrato pequeno demais
                if row.subject_id in used_subjects:
                    continue
                p = inject(et, row.text, rng, modality=mod)
                if p is None:
                    continue
                used_subjects.add(row.subject_id)
                base = {"note_id": row.note_id, "subject_id": row.subject_id, "modality": mod,
                        "exam_name": row.exam_name}
                originals.append({**base, "variant": "original", "error_type": "nenhum", "text": row.text})
                perturbed.append({**base, "variant": "perturbado", **p.record(), "text": p.text})
                got += 1
    return pd.DataFrame(originals), pd.DataFrame(perturbed)


def evaluation_set(originals: pd.DataFrame, perturbed: pd.DataFrame) -> pd.DataFrame:
    """Conjunto de avaliação: originais + perturbados, com id único por item."""
    ev = pd.concat([originals, perturbed], ignore_index=True)
    ev["item_id"] = ev.note_id + "::" + ev.variant
    ev["label"] = (ev.variant == "perturbado").astype(int)
    return ev
