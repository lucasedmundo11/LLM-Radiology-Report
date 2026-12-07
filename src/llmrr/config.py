"""Configuração central: caminhos, semente e modelos do estudo."""
from __future__ import annotations

import os
from dataclasses import dataclass
from pathlib import Path

ROOT = Path(os.environ.get("LLMRR_ROOT", Path(__file__).resolve().parents[2]))
DATA_RAW = Path(os.environ.get("LLMRR_DATA", ROOT / "data" / "raw"))
OUTPUTS = Path(os.environ.get("LLMRR_OUTPUTS", ROOT / "outputs"))
PROMPTS = ROOT / "prompts"

NOTES_CSV = "radiology_primeiras_2000000_notas.csv"
NOTES_DEV_CSV = "radiology_primeiras_100000_notas.csv"
DETAIL_CSV = "radiology_detail.csv.gz"

SEED = 42
N_PER_MODALITY = 60
MODALITIES = ["RX_torax", "TC", "RM", "US", "outros"]
ERROR_TYPES = ["omissao", "insercao", "ortografia", "lateralidade", "outros"]


@dataclass(frozen=True)
class ModelSpec:
    key: str          # nome curto usado em arquivos/tabelas
    ollama: str       # tag no Ollama (execução local)
    hf_id: str        # id no HF Hub (Colab/vLLM)
    family: str       # backbone comum do par
    kind: str         # "geral" | "medico" | "juiz_geral" | "juiz_medico"
    template: str     # "generic" | "huatuo" | "prometheus"


MODELS: list[ModelSpec] = [
    ModelSpec("gemma3-4b", "gemma3:4b", "google/gemma-3-4b-it", "Gemma3-4B", "geral", "generic"),
    ModelSpec("medgemma-4b", "hf.co/unsloth/medgemma-1.5-4b-it-GGUF:Q4_K_M", "google/medgemma-1.5-4b-it", "Gemma3-4B", "medico", "generic"),
    ModelSpec("phi3.5-mini", "phi3.5:3.8b", "microsoft/Phi-3.5-mini-instruct", "Phi3.5-3.8B", "geral", "generic"),
    ModelSpec("mediphi-clinical", "hf.co/mradermacher/MediPhi-Clinical-GGUF:Q4_K_M", "microsoft/MediPhi-Clinical", "Phi3.5-3.8B", "medico", "generic"),
    ModelSpec("qwen3-8b", "qwen3:8b", "Qwen/Qwen3-8B", "Qwen3-8B", "geral", "generic"),
    ModelSpec("huatuo-grader-8b", "hf.co/mradermacher/HuatuoGPT-3-Grader-8B-GGUF:Q4_K_M", "FreedomIntelligence/HuatuoGPT-3-Grader-8B", "Qwen3-8B", "juiz_medico", "huatuo"),
    ModelSpec("prometheus-7b", "hf.co/prometheus-eval/prometheus-7b-v2.0-GGUF:Q4_K_M", "prometheus-eval/prometheus-7b-v2.0", "Mistral-7B", "juiz_geral", "prometheus"),
]
MODEL_BY_KEY = {m.key: m for m in MODELS}

# Pares controlados (geral, especializado) com o mesmo backbone
PAIRS = [("gemma3-4b", "medgemma-4b"), ("phi3.5-mini", "mediphi-clinical"), ("qwen3-8b", "huatuo-grader-8b")]
