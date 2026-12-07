"""Baseline sem LLM: regras lexicais simples, para dimensionar o ganho dos LLMs.

Regras (cada uma vira um item do mesmo checklist dos LLMs):
- spelling: palavra da IMPRESSION (≥5 letras) rara no corpus (frequência < `min_freq`);
- laterality: par (lado, palavra seguinte) da IMPRESSION ausente nos FINDINGS, mas com o lado
  oposto + mesma palavra presente nos FINDINGS;
- insertion: sentença da IMPRESSION com ≥3 palavras de conteúdo e sobreposição < 20% com os FINDINGS;
- other_contradiction: termo clínico só aparece negado nos FINDINGS e aparece afirmado na IMPRESSION;
- omission: não coberto (exigiria entender relevância clínica) → sempre False.
Não é treinado nem ajustado no conjunto de avaliação; as regras são genéricas.
"""
from __future__ import annotations

import re
from collections import Counter
from typing import Iterable

from .perturb import CLINICAL_TERMS
from .prompts import ITEMS
from .sections import parse_sections

_W = re.compile(r"[a-z]+")
STOP = set("""the and with without there this that from into onto which were was are been being have has had
also than then them they their these those within about after before over under between while where when
since prior study exam examination images image seen noted given patient findings impression change changes
interval again previously compared comparison right left side""".split())
_NEG = re.compile(r"\b(no|without|negative for|free of|absence of)\b(?:\s+\w+){0,4}\s*$")


def build_vocab(texts: Iterable[str]) -> Counter:
    c: Counter = Counter()
    for t in texts:
        c.update(_W.findall(t.lower()))
    return c


def _content(s: str) -> set[str]:
    return {w for w in _W.findall(s.lower()) if len(w) >= 4 and w not in STOP}


def _sentences(s: str) -> list[str]:
    return [x for x in re.split(r"(?<=[.!?])\s+|\n\s*\d+[.)]\s+", s) if x.strip()]


def _affirmed(term: str, text: str) -> bool:
    for m in re.finditer(r"\b" + re.escape(term) + r"\b", text):
        if not _NEG.search(text[max(0, m.start() - 60):m.start()]):
            return True
    return False


def judge(text: str, vocab: Counter, min_freq: int = 3) -> dict:
    sec = parse_sections(text)
    F, I = sec.get("FINDINGS", "").lower(), sec.get("IMPRESSION", "").lower()
    out = dict.fromkeys(ITEMS, False)
    rare = [w for w in _W.findall(I) if len(w) >= 5 and vocab.get(w, 0) < min_freq]
    out["spelling"] = bool(rare)
    for side, word in re.findall(r"\b(left|right)\s+([a-z]{4,})", I):
        opp = "right" if side == "left" else "left"
        if f"{side} {word}" not in F and f"{opp} {word}" in F:
            out["laterality"] = True
    fc = _content(F)
    for s in _sentences(I):
        c = _content(s)
        if len(c) >= 3 and fc and len(c & fc) / len(c) < 0.2:
            out["insertion"] = True
    for term in CLINICAL_TERMS:
        if term in F and term in I and not _affirmed(term, F) and _affirmed(term, I):
            out["other_contradiction"] = True
    n = sum(out.values())
    return {**out, "has_error": n > 0, "score": float(n), "parse_ok": True, "evidence": ",".join(rare[:3])}
