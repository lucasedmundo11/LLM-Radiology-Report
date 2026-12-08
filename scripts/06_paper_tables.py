"""Etapa 6 — tabelas formatadas do artigo (vírgula decimal, nomes de exibição) a partir dos CSVs de 04_analysis.

uso: python scripts/06_paper_tables.py
saídas: paper/tabelas/p_*.tex (cada número rastreável a outputs/analysis/*.csv)
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))  # dispensa instalação do pacote
import pandas as pd

from llmrr import config
from llmrr.plots import NAMES

A = config.OUTPUTS / "analysis"
TAB = config.ROOT / "paper" / "tabelas"
TAB.mkdir(parents=True, exist_ok=True)


def f(x, d=2):
    return "--" if pd.isna(x) else f"{x:.{d}f}".replace(".", ",")


def p(x):  # precisão compatível com o teste: 3 casas só abaixo de 0,01
    return "$<$0,001" if x < 0.001 else f(x, 3) if x < 0.01 else f(x, 2)


def sg(x):
    return ("+" if x > 0 else "$-$") + f(abs(x))


def ci(v, lo, hi):
    return f"{f(v)} [{f(lo)}--{f(hi)}]"


def write(name, header, rows, align):
    body = "\n".join(" & ".join(r) + r" \\" for r in rows)
    (TAB / f"{name}.tex").write_text(
        f"\\begin{{tabular}}{{{align}}}\n\\toprule\n{header} \\\\\n\\midrule\n{body}\n\\bottomrule\n\\end{{tabular}}\n")
    print("ok:", name)


# --- detecção (H1): ordenada por AUROC
det = pd.read_csv(A / "tab2_deteccao.csv")
s90 = pd.read_csv(A / "rob_sens_esp90.csv").set_index("model").sens
det = det.sort_values("auroc", ascending=False)
write("p_deteccao", "Modelo & Sensibilidade & Especificidade & AUROC & Se@Esp$\\geq$0,90",
      [[NAMES[r.model] + ("$^\\ast$" if r.model == "ensemble-5" else ""),
        ci(r.sens, r.sens_lo, r.sens_hi), ci(r.spec, r.spec_lo, r.spec_hi),
        ci(r.auroc, r.auroc_lo, r.auroc_hi), f(s90[r.model])] for r in det.itertuples()], "lcccc")

# --- pares geral × especializado (H2)
pr = pd.read_csv(A / "tab3_pares.csv")
write("p_pares", "Geral $\\rightarrow$ especializado & Acurácia & $p$ McNemar$^\\dagger$ & $\\Delta$AUROC & $p$ DeLong$^\\dagger$",
      [[f"{NAMES[r.geral]} $\\rightarrow$ {NAMES[r.especializado]}", f"{f(r.acc_geral)} $\\rightarrow$ {f(r.acc_espec)}",
        p(r.p_mcnemar_bonf), sg(r.delta_auroc), p(r.p_delong_bonf)]
       for r in pr.itertuples()], "lcccc")

# --- troca de prompt (controle de H2)
sw = pd.read_csv(A / "rob_troca_prompt.csv")
lab = {"generic": "genérico", "huatuo": "Huatuo"}


SHORT = {"qwen3-8b": "Qwen3", "huatuo-grader-8b": "Huatuo"}


def cell(s):
    m, t = s.split("/")
    return f"{SHORT[m]} (prompt {lab[t]})"


write("p_troca", "Comparação (A $\\rightarrow$ B) & AUROC A & AUROC B & $\\Delta$ & $p$ DeLong",
      [[f"{cell(r.A)} $\\rightarrow$ {cell(r.B)}", f(r.auroc_A), f(r.auroc_B),
        sg(r.delta_B_menos_A), p(r.p_delong)] for r in sw.itertuples()], "lcccc")

# --- estabilidade + custo
st = pd.read_csv(A / "tab4b_estabilidade.csv").set_index("model")
co = pd.read_csv(A / "tab5_custo.csv").set_index("model")
order = [m.key for m in config.MODELS]
write("p_estab_custo", "Modelo & Concordância & $\\kappa$ & $\\rho$ (escore) & s/laudo & tokens de saída",
      [[NAMES[m], f(st.agree[m]), f(st.kappa[m]), f(st.spearman_score[m]), f(co.s_per_report[m], 1),
        f(co.out_tokens[m], 0)] for m in order], "lccccc")
