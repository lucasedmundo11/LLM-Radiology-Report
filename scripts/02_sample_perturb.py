"""Etapa 2 — amostra estratificada (5×60) e conjunto perturbado (5 tipos × 60).

uso: python scripts/02_sample_perturb.py [--n-per-modality 60]
saídas: outputs/eval_set.parquet, outputs/inspecao_perturbacoes.md (NÃO versionar: contém texto MIMIC)
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))  # dispensa instalação do pacote
import argparse
import difflib
import random

from llmrr import config
from llmrr.data import attach_metadata, load_detail, load_notes
from llmrr.sampling import build_sample, eligible, evaluation_set

ap = argparse.ArgumentParser()
ap.add_argument("--n-per-modality", type=int, default=config.N_PER_MODALITY)
ap.add_argument("--nrows", type=int, default=2_000_000)
args = ap.parse_args()

notes = attach_metadata(load_notes(nrows=args.nrows), load_detail())
el = eligible(notes)
print(f"elegíveis: {len(el):,}\n{el.modality.value_counts().to_dict()}")
orig, pert = build_sample(el, n_per_modality=args.n_per_modality)
ev = evaluation_set(orig, pert)
config.OUTPUTS.mkdir(exist_ok=True)
ev.to_parquet(config.OUTPUTS / "eval_set.parquet", index=False)
print(ev.groupby(["variant", "error_type"]).size())
print(pert.groupby(["error_type", "subtype"]).size())

# relatório de inspeção: até 20 casos por tipo, com diff da IMPRESSION
rng = random.Random(config.SEED)
lines = ["# Inspeção das perturbações (uso interno — contém texto MIMIC, não versionar)\n"]
for et, g in pert.groupby("error_type"):
    lines.append(f"\n## {et}\n")
    for r in g.sample(min(20, len(g)), random_state=config.SEED).itertuples():
        o = orig.set_index("note_id").text[r.note_id]
        d = [l for l in difflib.unified_diff(o.splitlines(), r.text.splitlines(), lineterm="", n=0)
             if l[:1] in "+-" and not l.startswith(("+++", "---"))]
        lines.append(f"- `{r.note_id}` ({r.modality}, {r.subtype}): **{r.before!r} → {r.after!r}**  \n  " + "  \n  ".join(d[:6]))
(config.OUTPUTS / "inspecao_perturbacoes.md").write_text("\n".join(lines))
print("relatório:", config.OUTPUTS / "inspecao_perturbacoes.md")
