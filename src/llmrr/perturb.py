"""Injeção determinística de erros na IMPRESSION (protocolo de Gertz et al., 2024).

Cada injetor recebe (texto, rng) e devolve `Perturbation` ou None (não aplicável).
Apenas UMA alteração contígua é feita por laudo.
"""
from __future__ import annotations

import random
import re
from dataclasses import asdict, dataclass

from .sections import section_span

# --------------------------------------------------------------------------- utilidades


@dataclass
class Perturbation:
    error_type: str
    subtype: str
    before: str
    after: str
    start: int          # posição (no texto ORIGINAL) do trecho alterado
    text: str           # laudo perturbado

    def record(self) -> dict:
        d = asdict(self)
        d.pop("text")
        return d


def _impression(text: str) -> tuple[int, int] | None:
    span = section_span(text, "IMPRESSION")
    if span is None:
        return None
    s, e = span
    return (s, e) if text[s:e].strip() else None


def _replace(text: str, start: int, end: int, new: str) -> str:
    return text[:start] + new + text[end:]


def _match_case(src: str, dst: str) -> str:
    if src.isupper():
        return dst.upper()
    if src[:1].isupper():
        return dst[:1].upper() + dst[1:]
    return dst


_ITEM = re.compile(r"(?m)^[ \t]*\d+[.)][ \t]+")
_SENT_END = re.compile(r"[.!?](?=\s|$)")


def impression_units(text: str) -> list[tuple[int, int]]:
    """Unidades (itens numerados ou sentenças) da IMPRESSION, como spans absolutos."""
    sp = _impression(text)
    if sp is None:
        return []
    s, e = sp
    body = text[s:e]
    starts = [m.start() for m in _ITEM.finditer(body)]
    units: list[tuple[int, int]] = []
    if len(starts) >= 2:
        bounds = starts + [len(body.rstrip())]
        units = [(s + a, s + b) for a, b in zip(bounds[:-1], bounds[1:])]
    else:
        pos = len(body) - len(body.lstrip())
        for m in _SENT_END.finditer(body):
            units.append((s + pos, s + m.end()))
            pos = m.end()
            while pos < len(body) and body[pos].isspace():
                pos += 1
        tail = body[pos:].rstrip()
        if tail.strip():
            units.append((s + pos, s + pos + len(tail)))
    return [(a, b) for a, b in units if text[a:b].strip() and len(_WORD.findall(text[a:b])) >= 2]


_WORD = re.compile(r"[A-Za-z]+")

# --------------------------------------------------------------------------- 1. omissão


_NEGATIVE_UNIT = re.compile(
    r"^\s*(\d+[.)]\s*)?(no\b|there is no\b|without\b|normal\b|unremarkable\b|negative\b|stable\b|unchanged\b|"
    r"dr\.|findings (were )?(discussed|communicated)|these findings|recommend|please|wet read)", re.I)


def is_positive_unit(s: str) -> bool:
    """Unidade que afirma um achado (não negativa, não comunicação/recomendação)."""
    s = s.strip()
    return bool(s) and not _NEGATIVE_UNIT.match(s) and "___" not in s[:15]


def inject_omission(text: str, rng: random.Random) -> Perturbation | None:
    """Remove a primeira unidade POSITIVA (achado principal) da IMPRESSION; exige ≥ 2 unidades."""
    units = impression_units(text)
    if len(units) < 2:
        return None
    pos = [i for i, (a, b) in enumerate(units) if is_positive_unit(text[a:b])]
    if not pos:
        return None
    i = pos[0]
    a, b = units[i]
    # consome o espaço em branco seguinte para não deixar linha vazia
    end = b
    nxt = units[i + 1][0] if i + 1 < len(units) else len(text)
    while end < len(text) and text[end] in " \t\r\n" and end < nxt:
        end += 1
    before = text[a:end]
    new = _replace(text, a, end, "")
    # renumera os itens seguintes ("1., 3." → "1., 2."): a lacuna seria uma pista superficial do erro
    if _ITEM.match(text, a):
        sp = _impression(new)
        if sp is not None:
            s, e = sp
            k = iter(range(1, 1000))
            body = re.sub(r"(?m)^([ \t]*)\d+([.)][ \t]+)", lambda m: f"{m.group(1)}{next(k)}{m.group(2)}", new[s:e])
            new = new[:s] + body + new[e:]
    return Perturbation("omissao", "remove_principal", before, "", a, new)


# --------------------------------------------------------------------------- 2. inserção

# Achados inseridos por REGIÃO anatômica (inferida do texto do laudo), p/ serem plausíveis.
INSERTIONS = {
    "head": [
        ("hemorrhage", "Small acute subdural hemorrhage along the left convexity."),
        ("infarct", "Small acute infarct in the left frontal lobe."),
        ("mass", "Enhancing mass in the right cerebellar hemisphere."),
    ],
    "chest": [
        ("pneumothorax", "Small right apical pneumothorax."),
        ("consolidation", "New left lower lobe consolidation concerning for pneumonia."),
        ("effusion", "Moderate left pleural effusion."),
        ("nodule", "8 mm nodule in the right upper lobe; recommend follow-up CT."),
        ("embol", "Filling defect in a right lower lobe segmental artery consistent with pulmonary embolism."),
    ],
    "abdomen": [
        ("appendicitis", "Findings concerning for acute appendicitis."),
        ("cholecystitis", "Findings consistent with acute cholecystitis."),
        ("hydronephrosis", "Moderate right hydronephrosis."),
        ("mass", "3.2 cm enhancing mass in the left kidney, concerning for renal cell carcinoma."),
        ("obstruction", "Findings consistent with small bowel obstruction."),
    ],
    "spine": [
        ("herniation", "L4-L5 disc herniation with severe central canal stenosis."),
        ("fracture", "Acute compression fracture of the L1 vertebral body."),
    ],
    "vascular": [
        ("thrombosis", "Occlusive deep vein thrombosis in the left femoral vein."),
        ("stenosis", "Greater than 70% stenosis of the right internal carotid artery."),
    ],
    "msk": [
        ("fracture", "Acute nondisplaced fracture is present."),
        ("tear", "Full-thickness tear of the supraspinatus tendon."),
        ("effusion", "Moderate joint effusion."),
    ],
    "breast": [
        ("mass", "Spiculated mass in the upper outer quadrant of the left breast, highly suggestive of malignancy (BI-RADS 5)."),
    ],
}
_REGION_RULES = [  # ordem importa
    ("breast", r"\b(breast|mammo|bi-?rads)\b"),
    ("head", r"\b(head|brain|intracranial|cerebr|ventricle|skull)\b"),
    ("spine", r"\b(spine|lumbar|cervical|thoracic spine|vertebra|c-?spine|l-?spine)\b"),
    ("vascular", r"\b(dvt|venous|vein|carotid|duplex|doppler)\b"),
    ("chest", r"\b(chest|lung|pleural|pulmonary|cardiopulmonary|pneumo|mediastin)\b"),
    ("abdomen", r"\b(abdom|pelvi|liver|hepat|gallbladder|kidney|renal|bowel|pancrea|spleen|appendix)\b"),
    ("msk", r"\b(knee|hip|shoulder|ankle|wrist|elbow|hand|foot|femur|tibia|humerus|joint)\b"),
]


def region(text: str) -> str:
    """Região anatômica dominante: a regra com mais ocorrências no laudo (empate → ordem)."""
    low = text.lower()
    counts = [(len(re.findall(rx, low)), -i, name) for i, (name, rx) in enumerate(_REGION_RULES)]
    n, _, name = max(counts)
    return name if n else "msk"


def inject_insertion(text: str, rng: random.Random, modality: str = "outros") -> Perturbation | None:
    """Acrescenta à IMPRESSION um achado positivo, plausível para a região e ausente de todo o laudo."""
    units = impression_units(text)
    if not units:
        return None
    low = text.lower()
    options = [s for key, s in INSERTIONS[region(text)] if key not in low]
    if not options:
        return None
    sentence = rng.choice(options)
    a, b = units[-1]
    numbered = bool(_ITEM.match(text[a:b]))
    if numbered:
        n = len(units) + 1
        new = f"\n{n}. {sentence}"
    else:
        new = " " + sentence
    return Perturbation("insercao", "achado_inexistente", "", new.strip(), b, _replace(text, b, b, new))


# --------------------------------------------------------------------------- 3. ortografia

CLINICAL_TERMS = [
    "pneumothorax", "effusion", "consolidation", "atelectasis", "pneumonia", "cardiomegaly", "edema",
    "hemorrhage", "fracture", "opacity", "opacities", "nodule", "stenosis", "thrombosis", "aneurysm",
    "infarct", "hydronephrosis", "cholecystitis", "appendicitis", "obstruction", "lymphadenopathy",
    "metastatic", "metastasis", "collection", "abscess", "embolism", "dissection", "herniation",
    "pulmonary", "cardiac", "mediastinal", "pleural", "intracranial", "abdominal", "hepatic", "renal",
    "vascular", "contusion", "degenerative", "osteophytes", "spondylosis", "emphysema", "fibrosis",
    "calcification", "calcifications", "enhancement", "lesion", "lesions", "parenchymal",
]
_TERM_RE = re.compile(r"\b(" + "|".join(sorted(CLINICAL_TERMS, key=len, reverse=True)) + r")\b", re.I)


def _typo(word: str, rng: random.Random) -> str:
    """Transpõe dois caracteres internos adjacentes e distintos."""
    idx = [i for i in range(1, len(word) - 2) if word[i] != word[i + 1]]
    i = rng.choice(idx)
    return word[:i] + word[i + 1] + word[i] + word[i + 2:]


def inject_spelling(text: str, rng: random.Random) -> Perturbation | None:
    sp = _impression(text)
    if sp is None:
        return None
    s, e = sp
    matches = [m for m in _TERM_RE.finditer(text, s, e) if len(m.group(0)) >= 5]
    if not matches:
        return None
    m = rng.choice(matches)
    new = _typo(m.group(0), rng)
    return Perturbation("ortografia", "transposicao", m.group(0), new, m.start(), _replace(text, m.start(), m.end(), new))


# --------------------------------------------------------------------------- 4. lateralidade

_SIDE = re.compile(r"\b(left|right)\b", re.I)


def inject_laterality(text: str, rng: random.Random) -> Perturbation | None:
    sp = _impression(text)
    if sp is None:
        return None
    matches = list(_SIDE.finditer(text, *sp))
    if not matches:
        return None
    m = rng.choice(matches)
    w = m.group(0)
    new = _match_case(w, "right" if w.lower() == "left" else "left")
    return Perturbation("lateralidade", "troca_lado", w, new, m.start(), _replace(text, m.start(), m.end(), new))


# --------------------------------------------------------------------------- 5. outros (negação / gravidade)

_NEG = re.compile(r"\b([Nn]o|NO)\s+(?:(?:evidence|signs?) of\s+)?(?=[A-Za-z])")
_WITHOUT = re.compile(r"\b([Ww]ithout)\b")
SEVERITY = {
    "small": "large", "large": "small", "mild": "severe", "severe": "mild", "minimal": "extensive",
    "extensive": "minimal", "tiny": "large", "decreased": "increased", "increased": "decreased",
    "improved": "worsened", "worsened": "improved", "improving": "worsening", "worsening": "improving",
    "resolved": "enlarged", "unchanged": "increased", "stable": "enlarging",
}
_SEV = re.compile(r"\b(" + "|".join(SEVERITY) + r")\b", re.I)


def inject_other(text: str, rng: random.Random) -> Perturbation | None:
    sp = _impression(text)
    if sp is None:
        return None
    s, e = sp
    cands: list[tuple[str, re.Match]] = []
    cands += [("negacao", m) for m in _NEG.finditer(text, s, e)]
    cands += [("negacao_without", m) for m in _WITHOUT.finditer(text, s, e)]
    cands += [("gravidade", m) for m in _SEV.finditer(text, s, e)]
    if not cands:
        return None
    kind, m = rng.choice(cands)
    if kind == "negacao":
        # remove o "No (evidence of)" e capitaliza a palavra seguinte se estava no início
        nxt = text[m.end():m.end() + 1]
        repl = nxt.upper() if m.group(1)[0].isupper() else nxt
        before, after, a, b = text[m.start():m.end() + 1], repl, m.start(), m.end() + 1
    elif kind == "negacao_without":
        before, after, a, b = m.group(0), _match_case(m.group(0), "with"), m.start(), m.end()
    else:
        w = m.group(0)
        before, after, a, b = w, _match_case(w, SEVERITY[w.lower()]), m.start(), m.end()
    return Perturbation("outros", kind, before, after, a, _replace(text, a, b, after))


# --------------------------------------------------------------------------- despacho

def inject(error_type: str, text: str, rng: random.Random, modality: str = "outros") -> Perturbation | None:
    if error_type == "omissao":
        return inject_omission(text, rng)
    if error_type == "insercao":
        return inject_insertion(text, rng, modality)
    if error_type == "ortografia":
        return inject_spelling(text, rng)
    if error_type == "lateralidade":
        return inject_laterality(text, rng)
    if error_type == "outros":
        return inject_other(text, rng)
    raise ValueError(error_type)
