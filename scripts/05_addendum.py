"""Etapa 5 (exploratória) — laudos que receberam adendo vs. laudos sem adendo.

Adendos frequentemente corrigem ou complementam o laudo original. Se o juiz capta problemas
reais, laudos com adendo deveriam receber escores de suspeita maiores (teste de grupos conhecidos).

uso: python scripts/05_addendum.py --model huatuo-grader-8b --n 250
saídas: outputs/judge/addendum_pareado/<model>.jsonl, outputs/analysis/addendum_<model>.csv
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))  # dispensa instalação do pacote
import argparse

import pandas as pd
from scipy import stats

from llmrr import config
from llmrr.data import attach_metadata, load_detail, load_notes
from llmrr.judge import OllamaBackend, run_judge
from llmrr.sections import parse_sections

ap = argparse.ArgumentParser()
ap.add_argument("--model", default="huatuo-grader-8b")
ap.add_argument("--n", type=int, default=250, help="laudos por grupo")
ap.add_argument("--variant", default="v2")
args = ap.parse_args()

notes = attach_metadata(load_notes(), load_detail())
rr = notes[(notes.note_type == "RR") & notes.modality.isin(config.MODALITIES)]
secs = rr.text.map(parse_sections)
rr = rr[secs.map(lambda s: bool(s.get("FINDINGS", "").strip()) and bool(s.get("IMPRESSION", "").strip()))]
lo, hi = rr.text.str.len().quantile([0.05, 0.95])
rr = rr[rr.text.str.len().between(lo, hi)]

# grupos pareados por modalidade (mesma distribuição de modalidade nos dois grupos)
# pareamento por modalidade × tercil de tamanho: laudos com adendo são mais longos, e o tamanho
# afeta o juiz (análise por tamanho), então sem esse pareamento o tamanho confundiria a comparação
rr = rr.assign(len_bin=rr.groupby("modality").text.transform(lambda t: pd.qcut(t.str.len(), 3, labels=False)))
k = args.n // len(config.MODALITIES)
with_add = pd.concat([g.sample(min(len(g), k), random_state=config.SEED)
                      for _, g in rr[rr.has_addendum].groupby("modality")])
pool = rr[~rr.has_addendum & ~rr.subject_id.isin(with_add.subject_id)]
without = pd.concat([pool[(pool.modality == m) & (pool.len_bin == b)].sample(int(c), random_state=config.SEED)
                     for (m, b), c in with_add.groupby(["modality", "len_bin"]).size().items()])
grp = pd.concat([with_add.assign(group="com_adendo"), without.assign(group="sem_adendo")])
grp["item_id"] = grp.note_id + "::addendum_study"
print(grp.groupby(["group", "modality"]).size().unstack())

spec = config.MODEL_BY_KEY[args.model]
out = config.OUTPUTS / "judge" / "addendum_pareado" / f"{spec.key}.jsonl"
run_judge(grp[["item_id", "text"]].to_dict("records"), spec, OllamaBackend(), out, variant=args.variant)

res = pd.read_json(out, lines=True).merge(grp[["item_id", "group", "modality"]], on="item_id")
res = res[res.parse_ok.astype(bool)]
a, b = res[res.group == "com_adendo"].score, res[res.group == "sem_adendo"].score
u = stats.mannwhitneyu(a, b, alternative="greater")
L = grp.set_index("item_id").text.str.len()
print("mediana de caracteres com/sem:", L[grp.group.values == "com_adendo"].median(), L[grp.group.values == "sem_adendo"].median())
summary = pd.DataFrame([{
    "model": spec.key, "n_com": len(a), "n_sem": len(b),
    "flag_com": res[res.group == "com_adendo"].has_error.astype(bool).mean(),
    "flag_sem": res[res.group == "sem_adendo"].has_error.astype(bool).mean(),
    "score_med_com": a.mean(), "score_med_sem": b.mean(),
    "auc_grupo": u.statistic / (len(a) * len(b)), "p_mannwhitney_unilateral": u.pvalue}])
(config.OUTPUTS / "analysis").mkdir(parents=True, exist_ok=True)
summary.to_csv(config.OUTPUTS / "analysis" / f"addendum_{spec.key}.csv", index=False)
print(summary.round(3).T)
