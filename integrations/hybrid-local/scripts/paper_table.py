"""Produce a LaTeX table directly from recorded synthetic experiment metrics."""

import argparse
import json
from pathlib import Path


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("experiments", nargs="+", type=Path)
    parser.add_argument("--output", type=Path, default=Path("paper/results_table.tex"))
    args = parser.parse_args()
    lines = [
        r"\begin{table}[ht]", r"\centering",
        r"\caption{Resultados medidos no conjunto sintético de teste.}",
        r"\label{tab:results}", r"\begin{tabular}{lrrrr}",
        r"\hline Método & $n$ & AUROC & Macro-F1 & Pares $>$ \\ \hline",
    ]
    for path in args.experiments:
        config = json.loads((path / "config.json").read_text())
        if config["source"] != "synthetic":
            raise PermissionError("Only synthetic results may enter the public draft automatically.")
        metrics = json.loads((path / "metrics.json").read_text())
        name = config["model"].split("/")[-1].replace("_", r"\_")
        values = [metrics["auroc"], metrics["macro_f1"], metrics["paired_ranking_accuracy"]]
        formatted = ["--" if value is None else f"{value:.3f}" for value in values]
        lines.append(f"{name} & {metrics['n_total']} & " + " & ".join(formatted) + r" \\")
    lines += [r"\hline", r"\end{tabular}", r"\end{table}"]
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text("\n".join(lines) + "\n", encoding="utf-8")


if __name__ == "__main__":
    main()
