"""Etapa 3b — baseline por regras (sem LLM) no mesmo conjunto de 600 itens.

uso: python scripts/03b_baseline.py
saída: outputs/judge/baseline/baseline-regras.jsonl
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))  # dispensa instalação do pacote
import pandas as pd

from llmrr import config
from llmrr.baseline import build_vocab, judge

ev = pd.read_parquet(config.OUTPUTS / "eval_set.parquet")
notes = pd.read_csv(config.DATA_RAW / config.NOTES_CSV, usecols=["note_id", "text"])
# vocabulário do corpus SEM os laudos da amostra (o próprio laudo não conta como evidência)
vocab = build_vocab(notes[~notes.note_id.isin(ev.note_id)].text.fillna(""))
print(f"vocabulário: {len(vocab):,} palavras")
rows = [{"item_id": r.item_id, "model": "baseline-regras", **judge(r.text, vocab)} for r in ev.itertuples()]
out = config.OUTPUTS / "judge" / "baseline"
out.mkdir(parents=True, exist_ok=True)
pd.DataFrame(rows).to_json(out / "baseline-regras.jsonl", orient="records", lines=True)
print("ok:", out / "baseline-regras.jsonl")
