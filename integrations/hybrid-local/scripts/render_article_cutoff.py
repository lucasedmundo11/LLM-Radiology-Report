"""Generate the paper table and figure from a frozen, aggregate-only summary."""

import argparse
import json
from pathlib import Path


def table(summary):
    n = summary["n_notes"]
    groups = (
        ("Qualidade", summary["counts"]["quality"], (
            ("boa", "Boa"), ("regular", "Regular"), ("ruim", "Ruim"), ("unassessed", "Não classificável"),
        )),
        ("Comparação", summary["counts"]["agreement"], (
            ("concordante", "Concordante"), ("parcialmente_concordante", "Parcialmente concordante"),
            ("discordante", "Discordante"), ("nao_avaliavel", "Não avaliável"),
            ("unassessed", "Sem comparação"),
        )),
    )
    lines = [
        r"\begin{table}[ht]", r"\centering",
        r"\caption{Recorte congelado: resultados automáticos, não rótulos clínicos. "
        r"Todos os percentuais usam o total de laudos do recorte.}",
        r"\label{tab:real-cutoff}", r"\begin{tabular}{llrr}", r"\hline",
        r"Tarefa & Saída & $n$ & \% \\ \hline",
    ]
    for task, counts, entries in groups:
        for key, label in entries:
            value = counts.get(key, 0)
            percent = f"{value * 100 / n:.2f}".replace(".", ",")
            lines.append(f"{task} & {label} & {value} & {percent}" + r" \\")
        lines.append(r"\hline")
    return "\n".join([*lines, r"\end{tabular}", r"\end{table}", ""])


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--summary", required=True, type=Path)
    parser.add_argument("--table", required=True, type=Path)
    parser.add_argument("--figure", required=True, type=Path)
    args = parser.parse_args()
    summary = json.loads(args.summary.read_text())
    n = summary["n_notes"]
    if any(sum(counts.values()) != n for counts in summary["counts"].values()):
        raise ValueError("Aggregate denominators are inconsistent.")
    args.table.write_text(table(summary))
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    with plt.rc_context({"font.size": 10}):
        fig, axes = plt.subplots(1, 2, figsize=(10, 4), layout="constrained")
        entries = (
            ("quality", ["boa", "regular", "ruim", "unassessed"],
             ["Boa", "Regular", "Ruim", "Não classificável"], "Classificação automática"),
            ("agreement", ["concordante", "parcialmente_concordante", "discordante",
                           "nao_avaliavel", "unassessed"],
             ["Concordante", "Parcial", "Discordante", "Não avaliável", "Sem comparação"],
             "Concordância textual limitada"),
        )
        for ax, (task, keys, names, title) in zip(axes, entries):
            values = [summary["counts"][task].get(key, 0) * 100 / n for key in keys]
            bars = ax.barh(names, values)
            ax.bar_label(bars, labels=[f"{value:.1f}%" for value in values], padding=4)
            ax.set_xlim(0, 100)
            ax.set_xlabel("% de todos os laudos do recorte")
            ax.set_title(title)
            ax.invert_yaxis()
            ax.spines[["top", "right"]].set_visible(False)
        fig.suptitle(f"{n:,} laudos · saídas sem validação clínica".replace(",", "."))
        args.figure.parent.mkdir(parents=True, exist_ok=True)
        fig.savefig(args.figure, dpi=160)
        plt.close(fig)
    print(json.dumps({"n_notes": n, "table_generated": True, "figure_generated": True}))


if __name__ == "__main__":
    main()
