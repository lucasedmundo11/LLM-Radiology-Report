"""Etapa 3 — LLM-juiz sobre o conjunto de avaliação.

uso:
  python scripts/03_judge.py --model qwen3-8b                  # 600 itens
  python scripts/03_judge.py --model all --subset 10           # smoke test
  python scripts/03_judge.py --model all --variant v1_paraphrase --stability 50
saída: outputs/judge/<variant>/<model>.jsonl
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))  # dispensa instalação do pacote
import argparse
import dataclasses

import pandas as pd

from llmrr import config
from llmrr.judge import OllamaBackend, VLLMBackend, run_judge

ap = argparse.ArgumentParser()
ap.add_argument("--model", required=True, help="chave do modelo ou 'all'")
ap.add_argument("--variant", default="v2", choices=["v1", "v1_paraphrase", "v2", "v2_paraphrase"])
ap.add_argument("--subset", type=int, default=None, help="N laudos originais (+ seus perturbados)")
ap.add_argument("--stability", type=int, default=None, help="N itens para o teste de estabilidade")
ap.add_argument("--out", default=None)
ap.add_argument("--backend", default="ollama", choices=["ollama", "vllm"])
ap.add_argument("--quantization", default=None, help="vLLM: ex. 'bitsandbytes' em GPU T4 (16 GB)")
ap.add_argument("--dtype", default="auto", help="vLLM: 'float16' em GPU T4 (sem bf16)")
ap.add_argument("--template", default=None, choices=["generic", "huatuo", "prometheus"],
                help="sobrescreve o template do modelo (experimento de troca de prompt, H2)")
args = ap.parse_args()

ev = pd.read_parquet(config.OUTPUTS / "eval_set.parquet")
if args.subset or args.stability:
    n = args.subset or args.stability
    # amostra balanceada por TIPO DE ERRO (e, por consequência, mista em modalidade),
    # mantendo o par original/perturbado de cada laudo
    pert = ev[ev.variant == "perturbado"].sample(frac=1, random_state=config.SEED)
    per_type = max(1, n // len(config.ERROR_TYPES))
    chosen = pert.groupby("error_type", group_keys=False).head(per_type)
    ev = ev[ev.note_id.isin(chosen.note_id)]
    if args.stability:
        ev = ev.sample(frac=1, random_state=config.SEED).head(args.stability)
items = ev[["item_id", "text"]].to_dict("records")

models = config.MODELS if args.model == "all" else [config.MODEL_BY_KEY[args.model]]
tag = args.out or (f"smoke{args.subset}_{args.variant}" if args.subset else args.variant)
for spec in models:
    if args.template:
        spec = dataclasses.replace(spec, template=args.template)
    if args.backend == "ollama":
        backend = OllamaBackend()
    else:  # Colab: um modelo por processo (chame o script uma vez por modelo)
        kw = {"quantization": args.quantization, "load_format": "bitsandbytes"} if args.quantization == "bitsandbytes" else {}
        backend = VLLMBackend(spec, dtype=args.dtype, **kw)
    out = config.OUTPUTS / "judge" / tag / f"{spec.key}.jsonl"
    run_judge(items, spec, backend, out, variant=args.variant)
    df = pd.read_json(out, lines=True)
    print(f"{spec.key:18s} n={len(df)} parse_ok={df.parse_ok.mean():.2%} "
          f"s/laudo={df.wall_seconds.mean():.1f} has_error={df.has_error.mean():.2f}")
