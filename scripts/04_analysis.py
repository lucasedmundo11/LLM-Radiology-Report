"""Etapa 4 — tabelas e figuras do artigo a partir dos resultados do juiz.

uso: python scripts/04_analysis.py [--run v1] [--stability v1_paraphrase]
saídas: outputs/analysis/*.csv, paper/figs/*.pdf, paper/tabelas/*.tex
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))  # dispensa instalação do pacote
import argparse

import pandas as pd

from llmrr import analysis as A
from llmrr import config, plots

ap = argparse.ArgumentParser()
ap.add_argument("--run", default="v1")
ap.add_argument("--stability", default="v1_paraphrase")
args = ap.parse_args()

OUT = config.OUTPUTS / "analysis"
FIG = config.ROOT / "paper" / "figs"
TAB = config.ROOT / "paper" / "tabelas"
for d in (OUT, FIG, TAB):
    d.mkdir(parents=True, exist_ok=True)

ev = pd.read_parquet(config.OUTPUTS / "eval_set.parquet")
res = A.load_results(config.OUTPUTS / "judge" / args.run, ev)
base_dir = config.OUTPUTS / "judge" / "baseline"
if base_dir.exists():  # baseline por regras (sem LLM) entra como referência em todas as tabelas
    res = pd.concat([res, A.load_results(base_dir, ev)], ignore_index=True)
print("itens por modelo:", res.groupby("model").size().to_dict())


def save(df: pd.DataFrame, name: str, latex: bool = True, **fmt) -> None:
    df.to_csv(OUT / f"{name}.csv", index=False)
    if latex:
        (TAB / f"{name}.tex").write_text(df.to_latex(index=False, float_format="%.2f", na_rep="--", **fmt))
    with pd.option_context("display.width", 220, "display.max_columns", 20):
        print(f"\n== {name}\n", df.round(3).to_string(index=False))


det = A.detection_table(res)
save(det, "tab2_deteccao")
bt = A.by_error_type(res)
save(bt, "tab_tipo_erro", latex=False)
save(A.by_modality(res), "tab_modalidade", latex=False)
save(A.by_length(res, ev), "tab_tamanho", latex=False)
aud = config.OUTPUTS / "analysis" / "auditoria_perturbacoes.csv"
if aud.exists():
    save(A.detectability_ceiling(pd.read_csv(aud)), "teto_detectabilidade", latex=False)
save(A.pair_tests(res), "tab3_pares")
kappa = A.agreement_table(res)
kappa.to_csv(OUT / "tab4a_kappa.csv")
print("\n== kappa\n", kappa.round(2))
alpha = {s: A.krippendorff_alpha(res, s) for s in ["consistency", "answers_indication", "language", "impression_quality"]}
print("\nKrippendorff α (originais, modelos genéricos):", {k: round(v, 3) for k, v in alpha.items()})
pd.Series(alpha, name="alpha").to_csv(OUT / "tab4c_krippendorff.csv")
save(A.cost_table(res), "tab5_custo")
save(A.simulated_sanity(ev)[["model", "sens", "spec", "auroc"]], "sanidade", latex=False)
met_path = config.OUTPUTS / "metrics.parquet"
if met_path.exists():
    save(A.convergent_validity(res, pd.read_parquet(met_path)), "validade_convergente", latex=False)

stab_dir = config.OUTPUTS / "judge" / args.stability
if stab_dir.exists() and any(stab_dir.glob("*.jsonl")):
    save(A.stability_table(res, A.load_results(stab_dir, ev)), "tab4b_estabilidade")

plots.forest_auroc(det, FIG / "fig_auroc.pdf")
plots.heatmap_error_types(bt, FIG / "fig_sens_tipo.pdf", "sens")
plots.heatmap_error_types(bt, FIG / "fig_sens_tipo_correto.pdf", "typed_sens")
print("\nfiguras em", FIG)
