"""Montagem de prompts e interpretação das respostas para os três formatos de juiz."""
from __future__ import annotations

import json
import re

from pydantic import BaseModel, Field, ValidationError

from . import config

# itens do checklist ↔ tipos de erro injetados
ITEMS = ["insertion", "omission", "spelling", "laterality", "other_contradiction"]
ITEM_TO_ERROR = dict(zip(ITEMS, ["insercao", "omissao", "ortografia", "lateralidade", "outros"]))
SCORES = ["consistency", "answers_indication", "language", "impression_quality"]


class Verdict(BaseModel):
    analysis: str = ""
    evidence: str = ""
    insertion: bool
    omission: bool
    spelling: bool
    laterality: bool
    other_contradiction: bool
    consistency: int | None = Field(default=None, ge=1, le=5)
    answers_indication: int | None = Field(default=None, ge=1, le=5)
    language: int | None = Field(default=None, ge=1, le=5)
    impression_quality: int | None = Field(default=None, ge=1, le=5)


# JSON Schema usado para decodificação restrita (Ollama `format` / vLLM guided_json)
GENERIC_SCHEMA_V1 = {
    "type": "object",
    "properties": {
        "evidence": {"type": "string"},
        **{k: {"type": "boolean"} for k in ITEMS},
        **{k: {"type": "integer", "minimum": 1, "maximum": 5} for k in SCORES},
    },
    "required": ["evidence", *ITEMS, *SCORES],
}
# v2: análise curta ANTES das flags; citação do erro DEPOIS (só se houver flag)
GENERIC_SCHEMA_V2 = {
    "type": "object",
    "properties": {
        "analysis": {"type": "string", "maxLength": 400},
        **{k: {"type": "boolean"} for k in ITEMS},
        "evidence": {"type": "string", "maxLength": 200},
        **{k: {"type": "integer", "minimum": 1, "maximum": 5} for k in SCORES},
    },
    "required": ["analysis", *ITEMS, "evidence", *SCORES],
}
GENERIC_SCHEMA = GENERIC_SCHEMA_V2


def _load(variant: str) -> tuple[str, str]:
    raw = (config.PROMPTS / f"rubric_{variant}.txt").read_text()
    system, user = raw.split("### USER")
    return system.replace("### SYSTEM", "").strip(), user.strip()


# ----------------------------------------------------------------------- genérico (JSON)

def generic_messages(report: str, variant: str = "v1") -> list[dict]:
    system, user = _load(variant)
    return [{"role": "system", "content": system}, {"role": "user", "content": user.replace("{report}", report.strip())}]


def parse_generic(text: str) -> Verdict:
    m = re.search(r"\{.*\}", text, re.S)
    if not m:
        raise ValueError("sem JSON na resposta")
    return Verdict.model_validate(json.loads(m.group(0)))


# ----------------------------------------------------------------------- HuatuoGPT-3-Grader
# Template exato do model card (só {conversation} e {rubrics} são substituídos).
HUATUO_TEMPLATE = """Score the assistant's response against each rubric item.
## Conversation
<Conversation>
{conversation}
</Conversation>
## Rubrics
<Rubric_items>
{rubrics}
</Rubric_items>
## Output
Return only a JSON list of booleans, one for each rubric in order.
- true: the criterion is met
- false: the criterion is not met
- For a negative criterion (bad behavior with negative points), return true only when the response shows that bad behavior."""

HUATUO_RUBRICS = [
    "(-5pts) The IMPRESSION states a finding that is absent from, or not supported by, the FINDINGS.",
    "(-5pts) The IMPRESSION leaves out a clinically important finding described in the FINDINGS.",
    "(-3pts) A medical term in the report is misspelled.",
    "(-5pts) The side (left/right) stated in the IMPRESSION contradicts the FINDINGS.",
    "(-5pts) The IMPRESSION contradicts the FINDINGS about presence/absence (negation), severity, size or interval change.",
]
HUATUO_INSTRUCTION = ("Write the radiology report for this examination. De-identified text appears as '___' "
                      "and is acceptable.")


def huatuo_messages(report: str, variant: str = "v1") -> list[dict]:
    rubrics = HUATUO_RUBRICS
    if variant.endswith("paraphrase"):
        rubrics = [
            "(-5pts) A finding appears in the IMPRESSION but is missing from or unsupported by the FINDINGS.",
            "(-5pts) An important finding from the FINDINGS is missing in the IMPRESSION.",
            "(-3pts) There is a misspelled medical word.",
            "(-5pts) The left/right side given in the IMPRESSION disagrees with the FINDINGS.",
            "(-5pts) The IMPRESSION disagrees with the FINDINGS on whether something is present, or on its severity, size or interval change.",
        ]
    conv = f"user: {HUATUO_INSTRUCTION}\nassistant: {report.strip()}"
    rub = "\n".join(f"{i}. {r}" for i, r in enumerate(rubrics, 1))
    return [{"role": "user", "content": HUATUO_TEMPLATE.format(conversation=conv, rubrics=rub)}]


HUATUO_SCHEMA = {"type": "array", "items": {"type": "boolean"}, "minItems": 5, "maxItems": 5}


def parse_huatuo(text: str) -> Verdict:
    m = re.search(r"\[[^\]]*\]", text, re.S)
    if not m:
        raise ValueError("sem lista na resposta")
    vals = json.loads(m.group(0).lower())
    if len(vals) != 5 or not all(isinstance(v, bool) for v in vals):
        raise ValueError(f"lista inválida: {vals}")
    return Verdict(**dict(zip(ITEMS, vals)))


# ----------------------------------------------------------------------- Prometheus 2 (absolute, sem referência)
PROMETHEUS_SYSTEM = ("You are a fair judge assistant tasked with providing clear, objective feedback based on a "
                     "specific criteria, ensuring each assessment is strictly based on the specified criteria.")
PROMETHEUS_TEMPLATE = """###Task Description:
An instruction (might include an Input inside it), a response to evaluate, and a score rubric representing a evaluation criteria are given.
1. Write a detailed feedback that assess the quality of the response strictly based on the given score rubric, not evaluating in general.
2. After writing a feedback, write a score that is an integer between 1 and 5. You should refer to the score rubric.
3. The output format should look as follows: "(write a feedback for criteria) [RESULT] (an integer number between 1 and 5)"
4. Please do not generate any other opening, closing, and explanations.

###The instruction to evaluate:
{instruction}

###Response to evaluate:
{response}

###Score Rubrics:
{rubric}

###Feedback: """

PROMETHEUS_RUBRIC = """[Is the radiology report free of errors and internally consistent? Consider: findings in the IMPRESSION not supported by the FINDINGS, important findings omitted from the IMPRESSION, misspelled medical terms, left/right contradictions, and contradictions in negation, severity, size or change. "___" is de-identified text and is not an error.]
Score 1: The report contains a clear, clinically significant error or contradiction.
Score 2: The report contains an error or contradiction that could mislead the reader.
Score 3: The report contains a minor error or a questionable inconsistency.
Score 4: The report is consistent, with only stylistic issues.
Score 5: The report is fully consistent, correctly written and free of errors."""

PROMETHEUS_RUBRIC_PARA = PROMETHEUS_RUBRIC.replace(
    "Is the radiology report free of errors and internally consistent?",
    "Does the radiology report avoid mistakes, with all of its parts agreeing with each other?")


def prometheus_messages(report: str, variant: str = "v1") -> list[dict]:
    rubric = PROMETHEUS_RUBRIC_PARA if variant.endswith("paraphrase") else PROMETHEUS_RUBRIC
    content = PROMETHEUS_TEMPLATE.format(instruction=HUATUO_INSTRUCTION, response=report.strip(), rubric=rubric)
    return [{"role": "system", "content": PROMETHEUS_SYSTEM}, {"role": "user", "content": content}]


def parse_prometheus(text: str) -> int:
    m = re.search(r"\[RESULT\]\s*\(?\s*([1-5])", text)
    if not m:
        m = re.search(r"\b([1-5])\s*$", text.strip())
    if not m:
        raise ValueError("sem [RESULT]")
    return int(m.group(1))


# ----------------------------------------------------------------------- despacho

def build(template: str, report: str, variant: str = "v1") -> tuple[list[dict], dict | None]:
    """Retorna (mensagens, json_schema_para_decodificação_restrita | None)."""
    if template == "generic":
        schema = GENERIC_SCHEMA_V1 if variant.startswith("v1") else GENERIC_SCHEMA_V2
        return generic_messages(report, variant), schema
    if template == "huatuo":
        return huatuo_messages(report, variant), HUATUO_SCHEMA
    if template == "prometheus":
        return prometheus_messages(report, variant), None
    raise ValueError(template)


def interpret(template: str, text: str) -> dict:
    """Converte a resposta bruta em registro padronizado:
    flags por item, has_error, score contínuo (maior = mais suspeito) e notas D2–D5."""
    if template == "prometheus":
        s = parse_prometheus(text)
        return {"prometheus_score": s, "has_error": s <= 3, "score": 6 - s,
                **{k: None for k in ITEMS}, **{k: None for k in SCORES}, "evidence": text[-400:]}
    v = parse_huatuo(text) if template == "huatuo" else parse_generic(text)
    flags = {k: getattr(v, k) for k in ITEMS}
    n = sum(flags.values())
    tie = (5 - v.consistency) / 5 if v.consistency else 0.0
    return {**flags, **{k: getattr(v, k) for k in SCORES}, "evidence": v.evidence, "analysis": v.analysis,
            "has_error": n > 0, "score": n + tie, "prometheus_score": None}
