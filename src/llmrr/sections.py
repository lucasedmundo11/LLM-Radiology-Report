"""Parser de seções de laudos radiológicos (cabeçalhos em caixa alta seguidos de ':')."""
from __future__ import annotations

import re

# Cabeçalhos de nível superior e seus nomes canônicos. Subcabeçalhos de achados
# (PANCREAS:, SPLEEN: ...) não estão aqui e permanecem dentro de FINDINGS.
ALIASES = {
    "EXAMINATION": "EXAMINATION", "EXAM": "EXAMINATION", "STUDY": "EXAMINATION",
    "INDICATION": "INDICATION", "HISTORY": "INDICATION", "CLINICAL HISTORY": "INDICATION",
    "CLINICAL INFORMATION": "INDICATION", "CLINICAL INDICATION": "INDICATION", "REASON FOR EXAM": "INDICATION",
    "TECHNIQUE": "TECHNIQUE", "DOSE": "TECHNIQUE", "PROCEDURE": "TECHNIQUE",
    "COMPARISON": "COMPARISON", "COMPARISONS": "COMPARISON",
    "FINDINGS": "FINDINGS",
    "IMPRESSION": "IMPRESSION", "CONCLUSION": "IMPRESSION", "IMPRESSIONS": "IMPRESSION",
    "RECOMMENDATION": "RECOMMENDATION", "RECOMMENDATIONS": "RECOMMENDATION",
    "NOTIFICATION": "NOTIFICATION",
    "ADDENDUM": "ADDENDUM",
}
CORE_SECTIONS = ["EXAMINATION", "INDICATION", "TECHNIQUE", "COMPARISON", "FINDINGS", "IMPRESSION"]

_HEADER = re.compile(
    r"(?m)^[ \t]*(" + "|".join(sorted(map(re.escape, ALIASES), key=len, reverse=True)) + r")[ \t]*:"
)


def find_headers(text: str) -> list[tuple[str, int, int]]:
    """Retorna [(nome_canônico, início_do_cabeçalho, início_do_conteúdo)]."""
    return [(ALIASES[m.group(1)], m.start(), m.end()) for m in _HEADER.finditer(text)]


def parse_sections(text: str) -> dict[str, str]:
    """Divide o laudo em seções canônicas. Seções repetidas são concatenadas."""
    heads = find_headers(text)
    out: dict[str, str] = {}
    for i, (name, _s, c) in enumerate(heads):
        end = heads[i + 1][1] if i + 1 < len(heads) else len(text)
        body = text[c:end].strip()
        out[name] = (out[name] + "\n" + body).strip() if name in out else body
    return out


def section_span(text: str, name: str) -> tuple[int, int] | None:
    """(início, fim) do conteúdo da ÚLTIMA ocorrência da seção `name` no texto bruto."""
    heads = find_headers(text)
    span = None
    for i, (n, _s, c) in enumerate(heads):
        if n == name:
            end = heads[i + 1][1] if i + 1 < len(heads) else len(text)
            span = (c, end)
    return span
