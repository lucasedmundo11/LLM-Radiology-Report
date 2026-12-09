"""Local inference only, without APIs or remote custom model code."""

import hashlib
import time

from laudos.evaluate import SYSTEM_PROMPT

MODELS = ("Qwen/Qwen2.5-0.5B-Instruct", "Qwen/Qwen2.5-1.5B-Instruct")


class ReportTooLong(ValueError):
    pass


class LocalJudge:
    def __init__(self, model_id, seed=42, revision=None, offline=False, max_input_tokens=2048):
        if model_id not in MODELS:
            raise ValueError(f"Model must be one of {MODELS}.")
        if max_input_tokens < 256:
            raise ValueError("Token budget is too small for the rubric.")
        import torch
        from transformers import AutoModelForCausalLM, AutoTokenizer, set_seed

        set_seed(seed)
        self.torch = torch
        self.model_id = model_id
        self.max_input_tokens = max_input_tokens
        options = {"revision": revision, "local_files_only": offline, "trust_remote_code": False}
        self.tokenizer = AutoTokenizer.from_pretrained(model_id, **options)
        self.model = AutoModelForCausalLM.from_pretrained(
            model_id,
            torch_dtype=torch.float16 if torch.cuda.is_available() else torch.float32,
            device_map="auto" if torch.cuda.is_available() else "cpu",
            **options,
        )
        self.model.eval()
        self.revision = getattr(self.model.config, "_commit_hash", None) or revision
        self.prompt_hash = hashlib.sha256(SYSTEM_PROMPT.encode()).hexdigest()

    def generate(self, text, max_new_tokens=512):
        prompt = self.tokenizer.apply_chat_template([
            {"role": "system", "content": SYSTEM_PROMPT},
            {"role": "user", "content": "Evaluate only the following report:\n<report>\n" + text + "\n</report>"},
        ], tokenize=False, add_generation_prompt=True)
        inputs = self.tokenizer(prompt, return_tensors="pt", truncation=False)
        input_tokens = inputs["input_ids"].shape[1]
        if input_tokens > self.max_input_tokens:
            raise ReportTooLong("Full report exceeds budget; report was not silently truncated.")
        limit = self.model.config.max_position_embeddings
        if input_tokens + max_new_tokens > limit:
            raise ReportTooLong("Input and generation exceed model context.")
        inputs = inputs.to(self.model.device)
        if self.torch.cuda.is_available():
            self.torch.cuda.synchronize()
        start = time.perf_counter()
        with self.torch.inference_mode():
            output = self.model.generate(
                **inputs, max_new_tokens=max_new_tokens, do_sample=False,
                pad_token_id=self.tokenizer.eos_token_id,
            )
        if self.torch.cuda.is_available():
            self.torch.cuda.synchronize()
        elapsed = time.perf_counter() - start
        completion = output[0, input_tokens:]
        return self.tokenizer.decode(completion, skip_special_tokens=True), {
            "latency_seconds": elapsed,
            "input_tokens": input_tokens,
            "output_tokens": len(completion),
        }

    def close(self):
        del self.model
        del self.tokenizer
        import gc
        gc.collect()
        if self.torch.cuda.is_available():
            self.torch.cuda.empty_cache()
