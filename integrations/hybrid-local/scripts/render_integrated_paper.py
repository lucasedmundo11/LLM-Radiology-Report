"""Render integrated paper assets from separate, provenance-labelled aggregate files."""

import argparse
import json
from pathlib import Path


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--lucas", required=True, type=Path)
    parser.add_argument("--local", required=True, type=Path)
    parser.add_argument("--table", required=True, type=Path)
    parser.add_argument("--figure", required=True, type=Path)
    args = parser.parse_args()
    collaborator = json.loads(args.lucas.read_text())
    local = json.loads(args.local.read_text())
    if collaborator["recomputed_from_individual_predictions"]:
        raise ValueError("This renderer expects imported, explicitly reported collaborator results.")
    if any(sum(values.values()) != local["n_notes"] for values in local["counts"].values()):
        raise ValueError("Inconsistent local snapshot denominators.")
    lines = [
        r"\begin{table}[ht]", r"\centering", r"\small",
        r"\caption{Desempenho dos avaliadores no benchmark pareado (metodologia 2): valores "
        r"reportados por Silva, não recalculados nesta integração. AUROC não é acurácia. "
        r"O ensemble foi selecionado após a observação dos resultados.}",
        r"\label{tab:lucas}", r"\begin{tabular}{lrrrr}",
        r"\hline Modelo & Se & Esp & AUROC & Se@Esp$\geq$0,90 \\ \hline",
    ]
    for row in collaborator["detection"]:
        name = row["model"] + (r"$^\ast$" if row["exploratory_posthoc"] else "")
        values = [row[key]["estimate"] for key in ("sensitivity", "specificity", "auroc")]
        values.append(row["sensitivity_at_specificity_90"])
        lines.append(name + " & " + " & ".join(f"{value:.2f}".replace(".", ",") for value in values) + r" \\")
    args.table.write_text("\n".join([*lines, r"\hline", r"\end{tabular}", r"\end{table}", ""]))
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    rows = collaborator["detection"]
    with plt.rc_context({"font.size": 10}):
        fig, ax = plt.subplots(figsize=(9, 5), layout="constrained")
        fig.get_layout_engine().set(rect=(0, .06, 1, .94))
        names = [row["model"] + (" *" if row["exploratory_posthoc"] else "") for row in rows]
        bars = ax.barh(names, [row["auroc"]["estimate"] for row in rows], color="0.35")
        ax.bar_label(bars, labels=[f"{row['auroc']['estimate']:.2f}".replace(".", ",") for row in rows], padding=4)
        ax.axvline(.5, linestyle="--", color="0.6", linewidth=1)
        ax.set_xlim(0, 1)
        ax.invert_yaxis()
        ax.set_xlabel("AUROC reportada no conjunto de 600 itens")
        ax.set_title("Detecção de alterações introduzidas · não é acurácia clínica")
        ax.spines[["top", "right"]].set_visible(False)
        fig.text(.01, .005, "* Ensemble pós-hoc exploratório. Fonte: repositório de Lucas, revisão 8b73e0cc.", fontsize=8)
        args.figure.parent.mkdir(parents=True, exist_ok=True)
        fig.savefig(args.figure, dpi=160)
        plt.close(fig)
    print(json.dumps({"lucas_reported_rows": len(rows), "local_frozen_notes": local["n_notes"],
                      "pooled_patient_or_report_count": None, "assets_generated": True}))


if __name__ == "__main__":
    main()
