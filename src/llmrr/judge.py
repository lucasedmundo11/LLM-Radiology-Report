"""Execução do LLM-juiz com cache JSONL resumível. Backends: Ollama (local) e vLLM (Colab)."""
from __future__ import annotations

import json
import time
from pathlib import Path
from typing import Iterable, Protocol

import requests

from . import config
from .prompts import build, interpret

GEN_OPTIONS = {"temperature": 0, "seed": config.SEED, "num_ctx": 4096, "num_predict": 600}
THINKING_MODELS = {"qwen3-8b", "huatuo-grader-8b"}


class Backend(Protocol):
    def generate(self, spec: config.ModelSpec, messages: list[dict], schema: dict | None) -> tuple[str, dict]: ...


class OllamaBackend:
    def __init__(self, host: str = "http://localhost:11434", timeout: int = 300):
        self.host, self.timeout = host, timeout
        self._no_think: set[str] = set()

    def digest(self, tag: str) -> str | None:
        r = requests.get(f"{self.host}/api/tags", timeout=30).json()
        return next((m["digest"] for m in r.get("models", []) if m["name"] == tag or m["model"] == tag), None)

    def generate(self, spec, messages, schema):
        body = {"model": spec.ollama, "messages": messages, "stream": False, "options": GEN_OPTIONS,
                "keep_alive": "30m"}
        if schema is not None:
            body["format"] = schema
        if spec.key in THINKING_MODELS and spec.key not in self._no_think:
            body["think"] = False
        r = requests.post(f"{self.host}/api/chat", json=body, timeout=self.timeout)
        if r.status_code == 400 and "think" in r.text and "think" in body:
            self._no_think.add(spec.key)
            return self.generate(spec, messages, schema)
        r.raise_for_status()
        j = r.json()
        meta = {"prompt_tokens": j.get("prompt_eval_count"), "output_tokens": j.get("eval_count"),
                "gen_seconds": (j.get("total_duration") or 0) / 1e9}
        return j["message"]["content"], meta


class VLLMBackend:
    """Para o Colab: um modelo carregado por vez (pesos do HF Hub)."""

    def __init__(self, spec: config.ModelSpec, max_model_len: int = 4096, dtype: str = "auto", **kw):
        from vllm import LLM  # import tardio: vllm só existe no Colab
        self.spec = spec
        self.llm = LLM(model=spec.hf_id, max_model_len=max_model_len, dtype=dtype, seed=config.SEED, **kw)

    def generate(self, spec, messages, schema):
        from vllm import SamplingParams
        try:
            from vllm.sampling_params import GuidedDecodingParams
            guided = GuidedDecodingParams(json=schema) if schema else None
            sp = SamplingParams(temperature=0, max_tokens=600, seed=config.SEED, guided_decoding=guided)
        except ImportError:  # versões antigas
            sp = SamplingParams(temperature=0, max_tokens=600, seed=config.SEED)
        kw = {"chat_template_kwargs": {"enable_thinking": False}} if spec.key in THINKING_MODELS else {}
        t0 = time.time()
        out = self.llm.chat(messages, sp, use_tqdm=False, **kw)[0]
        return out.outputs[0].text, {"prompt_tokens": len(out.prompt_token_ids),
                                     "output_tokens": len(out.outputs[0].token_ids), "gen_seconds": time.time() - t0}


def _done_ids(path: Path) -> set[str]:
    if not path.exists():
        return set()
    with path.open() as f:
        return {json.loads(l)["item_id"] for l in f if l.strip()}


def run_judge(
    items: Iterable[dict],
    spec: config.ModelSpec,
    backend: Backend,
    out_path: Path,
    variant: str = "v1",
    retries: int = 1,
    progress: bool = True,
) -> Path:
    """Avalia `items` (dicts com item_id e text) e acrescenta resultados ao JSONL `out_path`.
    Itens já presentes no arquivo são pulados (execução resumível)."""
    out_path.parent.mkdir(parents=True, exist_ok=True)
    done = _done_ids(out_path)
    todo = [it for it in items if it["item_id"] not in done]
    digest = backend.digest(spec.ollama) if isinstance(backend, OllamaBackend) else spec.hf_id
    if progress:
        from tqdm import tqdm
        todo_iter = tqdm(todo, desc=f"{spec.key}/{variant}", unit="laudo")
    else:
        todo_iter = todo
    with out_path.open("a") as f:
        for it in todo_iter:
            messages, schema = build(spec.template, it["text"], variant)
            rec = {"item_id": it["item_id"], "model": spec.key, "variant_prompt": variant, "model_digest": digest}
            raw, err = "", None
            for attempt in range(retries + 1):
                t0 = time.time()
                try:
                    raw, meta = backend.generate(spec, messages, schema)
                    rec.update(meta, wall_seconds=time.time() - t0, attempts=attempt + 1)
                    rec.update(interpret(spec.template, raw), parse_ok=True)
                    err = None
                    break
                except Exception as e:  # noqa: BLE001 — registramos qualquer falha e seguimos
                    err = f"{type(e).__name__}: {e}"
            if err:
                rec.update(parse_ok=False, error=err, has_error=None, score=None)
            rec["raw"] = raw[:2000]
            f.write(json.dumps(rec, ensure_ascii=False) + "\n")
            f.flush()
    return out_path
