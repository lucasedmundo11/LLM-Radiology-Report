"""Offline GGUF inference with a schema grammar and verified local weight identity."""

import hashlib
import json
from pathlib import Path

from laudos.evaluate import InvalidEvaluation
from laudos.llm import ReportTooLong
from laudos.population import source_hash


class GGUFBackend:
    package_names = ("llama-cpp-python",)

    def __init__(self, model_path, gpu_layers=-1, max_input_tokens=3072,
                 max_new_tokens=512, model_id="Qwen2.5-7B-Instruct-GGUF"):
        from llama_cpp import Llama

        path = Path(model_path).resolve()
        if not path.is_file():
            raise FileNotFoundError("GGUF weights must be downloaded before offline inference.")
        if "-00001-of-" in path.name:
            prefix = path.name.split("-00001-of-")[0]
            parts = sorted(path.parent.glob(prefix + "-*-of-*.gguf"))
            expected = int(path.stem.rsplit("-of-", 1)[1])
            if len(parts) != expected:
                raise ValueError("Not all split GGUF weight files are present.")
        else:
            parts = [path]
        self.revision = hashlib.sha256("".join(source_hash(part) for part in parts).encode()).hexdigest()
        self.model_id = model_id
        self.max_input_tokens, self.max_new_tokens = max_input_tokens, max_new_tokens
        self.configuration = {"backend": "llama.cpp", "quantization": "Q4_K_M",
                              "gpu_layers": gpu_layers, "weight_sha256": self.revision}
        self.model = Llama(model_path=str(path), n_ctx=max_input_tokens + max_new_tokens,
                           n_gpu_layers=gpu_layers, n_threads=2, chat_format="chatml",
                           seed=42, verbose=False, logits_all=False)

    def messages(self, system, data):
        prompt = f"<|im_start|>system\n{system}<|im_end|>\n<|im_start|>user\n{data}<|im_end|>\n<|im_start|>assistant\n"
        tokens = self.model.tokenize(prompt.encode(), add_bos=False, special=True)
        if len(tokens) > self.max_input_tokens:
            raise ReportTooLong("Full report exceeds budget; no silent truncation.")
        return [{"role": "system", "content": system}, {"role": "user", "content": data}]

    def json(self, system, data, schema):
        response = self.model.create_chat_completion(
            messages=self.messages(system, data), temperature=0,
            max_tokens=self.max_new_tokens,
            response_format={"type": "json_object", "schema": schema},
        )
        choice = response["choices"][0]
        if choice["finish_reason"] != "stop":
            raise InvalidEvaluation("Structured generation reached its limit.")
        try:
            return json.loads(choice["message"]["content"])
        except (json.JSONDecodeError, TypeError) as error:
            raise InvalidEvaluation("Structured output is not a JSON object.") from error

    def text(self, system, data):
        response = self.model.create_chat_completion(
            messages=self.messages(system, data), temperature=0, max_tokens=160,
        )
        choice = response["choices"][0]
        return choice["message"]["content"] or "", choice["finish_reason"] == "stop"

    def close(self):
        self.model.close()
