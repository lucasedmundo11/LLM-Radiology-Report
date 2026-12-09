"""Plot only measured metrics; no placeholder model scores."""

import argparse
import json
from pathlib import Path


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("experiments", nargs="+", type=Path)
    parser.add_argument("--output", type=Path, default=Path("outputs/synthetic/comparison.png"))
    args = parser.parse_args()
    import matplotlib.pyplot as plt

    names, metrics = [], []
    for experiment in args.experiments:
        config = json.loads((experiment / "config.json").read_text())
        if config["source"] != "synthetic":
            raise PermissionError("This publication plotter only accepts synthetic experiments.")
        names.append(config["model"].split("/")[-1])
        metrics.append(json.loads((experiment / "metrics.json").read_text()))
    fig, axes = plt.subplots(1, 3, figsize=(12, 4))
    for axis, key, title in zip(axes, ("auroc", "macro_f1", "score_coverage"),
                                ("AUROC (edicoes artificiais)", "Macro-F1", "Cobertura")):
        available = [(name, item[key]) for name, item in zip(names, metrics) if item[key] is not None]
        axis.bar([name for name, _ in available], [value for _, value in available], color="#2864b4")
        axis.set_ylim(0, 1)
        axis.set_title(title)
        axis.tick_params(axis="x", rotation=20)
    fig.suptitle("Somente execucoes medidas; nao representa validacao clinica")
    fig.tight_layout()
    args.output.parent.mkdir(parents=True, exist_ok=True)
    fig.savefig(args.output, dpi=160)
    plt.close(fig)
    variants = sorted({name for item in metrics for name in item["by_variant"]})
    fig, axis = plt.subplots(figsize=(10, 4))
    width = .8 / len(metrics)
    for index, (name, item) in enumerate(zip(names, metrics)):
        positions, fractions = [], []
        for position, variant in enumerate(variants):
            value = item["by_variant"].get(variant, {}).get("flagged_fraction_scored")
            if value is not None:
                positions.append(position - .4 + width / 2 + index * width)
                fractions.append(value)
        axis.bar(positions, fractions, width=width, label=name)
    axis.set_xticks(range(len(variants)), variants, rotation=15)
    axis.set_ylim(0, 1.08)
    axis.set_ylabel("Fracao sinalizada entre casos pontuados")
    axis.set_title("Sinalizacao por variante sintetica; nao equivale a erro clinico")
    axis.legend()
    fig.tight_layout()
    fig.savefig(args.output.with_name(args.output.stem + "-variants.png"), dpi=160)
    plt.close(fig)


if __name__ == "__main__":
    main()
