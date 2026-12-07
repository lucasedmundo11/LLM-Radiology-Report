"""Figuras do artigo."""
from __future__ import annotations

from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

from . import config

ERR_LABEL = {"omissao": "Omissão", "insercao": "Inserção", "ortografia": "Ortografia",
             "lateralidade": "Lateralidade", "outros": "Negação/\ngravidade"}
plt.rcParams.update({"font.size": 9, "figure.dpi": 150, "savefig.bbox": "tight"})


def _order(models) -> list[str]:
    keys = [m.key for m in config.MODELS]
    return [k for k in keys if k in set(models)]


def heatmap_error_types(bt: pd.DataFrame, out: Path, col: str = "sens") -> None:
    w = bt.pivot(index="model", columns="error_type", values=col)
    w = w.loc[_order(w.index), [e for e in config.ERROR_TYPES if e in w.columns]]
    fig, ax = plt.subplots(figsize=(5.2, 0.45 * len(w) + 1))
    im = ax.imshow(w.values.astype(float), cmap="Blues", vmin=0, vmax=1, aspect="auto")
    ax.set_xticks(range(w.shape[1]), [ERR_LABEL[c] for c in w.columns])
    ax.set_yticks(range(w.shape[0]), w.index)
    for i in range(w.shape[0]):
        for j in range(w.shape[1]):
            v = w.values[i, j]
            if pd.notna(v):
                ax.text(j, i, f"{v:.2f}", ha="center", va="center", color="white" if v > 0.6 else "black", fontsize=8)
    fig.colorbar(im, ax=ax, fraction=0.04, label="Sensibilidade" if col == "sens" else "Sens. do tipo correto")
    fig.savefig(out)
    plt.close(fig)


def forest_auroc(det: pd.DataFrame, out: Path) -> None:
    d = det.set_index("model").loc[_order(det.model)].reset_index()
    kinds = {m.key: m.kind for m in config.MODELS}
    colors = {"geral": "#4C72B0", "medico": "#DD8452", "juiz_medico": "#C44E52", "juiz_geral": "#8172B3"}
    fig, ax = plt.subplots(figsize=(5, 0.4 * len(d) + 0.8))
    y = np.arange(len(d))[::-1]
    for yi, r in zip(y, d.itertuples()):
        c = colors.get(kinds.get(r.model, ""), "gray")
        ax.errorbar(r.auroc, yi, xerr=[[r.auroc - r.auroc_lo], [r.auroc_hi - r.auroc]], fmt="o", color=c, capsize=3)
    ax.axvline(0.5, ls="--", color="gray", lw=0.8)
    ax.set_yticks(y, d.model)
    ax.set_xlabel("AUROC (IC95% DeLong)")
    ax.set_xlim(0.3, 1.0)
    handles = [plt.Line2D([], [], marker="o", ls="", color=v, label=k.replace("_", " ")) for k, v in colors.items()]
    ax.legend(handles=handles, fontsize=7, loc="lower right")
    fig.savefig(out)
    plt.close(fig)
