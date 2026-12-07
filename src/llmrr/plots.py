"""Figuras do artigo."""
from __future__ import annotations

from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import matplotlib.ticker  # noqa: F401
import numpy as np
import pandas as pd

from . import config

ERR_LABEL = {"omissao": "Omissão", "insercao": "Inserção", "ortografia": "Ortografia",
             "lateralidade": "Lateralidade", "outros": "Negação/\ngravidade"}
plt.rcParams.update({"font.size": 9, "figure.dpi": 150, "savefig.bbox": "tight"})


NAMES = {"gemma3-4b": "Gemma3-4B", "medgemma-4b": "MedGemma-1.5-4B", "phi3.5-mini": "Phi-3.5-mini",
         "mediphi-clinical": "MediPhi-Clinical", "qwen3-8b": "Qwen3-8B", "huatuo-grader-8b": "HuatuoGPT-3-Grader-8B",
         "prometheus-7b": "Prometheus-7B-v2", "baseline-regras": "Baseline (regras)", "ensemble-5": "Ensemble-5"}
# paleta categórica validada (scripts/validate_palette.js da skill dataviz): azul, laranja, verde-água, amarelo;
# cinza neutro para as referências. Contraste < 3:1 em 2 cores → identidade também por forma do marcador e rótulo.
KIND_STYLE = {"geral": ("#2a78d6", "o", "geral"), "medico": ("#eb6834", "s", "médico"),
              "juiz_medico": ("#1baf7a", "D", "avaliador médico"), "juiz_geral": ("#eda100", "^", "avaliador geral"),
              "referencia": ("#6b6b6b", "x", "referência (sem LLM / combinação)")}
COMMA = matplotlib.ticker.FuncFormatter(lambda v, _: f"{v:g}".replace(".", ","))
SEQ = matplotlib.colors.LinearSegmentedColormap.from_list(
    "azul", ["#cde2fb", "#9ec5f4", "#6da7ec", "#3987e5", "#256abf", "#184f95", "#0d366b"])


def _kind(model: str) -> str:
    return {m.key: m.kind for m in config.MODELS}.get(model, "referencia")


def _order(models) -> list[str]:
    keys = [m.key for m in config.MODELS] + ["ensemble-5", "baseline-regras"]
    return [k for k in keys if k in set(models)]


def heatmap_error_types(bt: pd.DataFrame, out: Path, col: str = "sens") -> None:
    w = bt.pivot(index="model", columns="error_type", values=col).dropna(how="all")
    w = w.loc[_order(w.index), [e for e in config.ERROR_TYPES if e in w.columns]]
    fig, ax = plt.subplots(figsize=(5.4, 0.42 * len(w) + 1))
    im = ax.imshow(w.values.astype(float), cmap=SEQ, vmin=0, vmax=1, aspect="auto")
    ax.set_xticks(range(w.shape[1]), [ERR_LABEL[c] for c in w.columns])
    ax.set_yticks(range(w.shape[0]), [NAMES.get(m, m) for m in w.index])
    ax.tick_params(length=0)
    for sp in ax.spines.values():
        sp.set_visible(False)
    for i in range(w.shape[0]):
        for j in range(w.shape[1]):
            v = w.values[i, j]
            if pd.notna(v):
                ax.text(j, i, f"{v:.2f}".replace(".", ","), ha="center", va="center",
                        color="white" if v > 0.55 else "#1a1a19", fontsize=8)
    cb = fig.colorbar(im, ax=ax, fraction=0.04, label="Sensibilidade" if col == "sens" else "Sens. do item correto")
    cb.ax.yaxis.set_major_formatter(COMMA)
    fig.savefig(out)
    plt.close(fig)


def forest_auroc(det: pd.DataFrame, out: Path) -> None:
    d = det.sort_values("auroc").reset_index(drop=True)
    fig, ax = plt.subplots(figsize=(5.4, 0.36 * len(d) + 0.9))
    seen = set()
    for yi, r in enumerate(d.itertuples()):
        c, mk, lab = KIND_STYLE[_kind(r.model)]
        ax.errorbar(r.auroc, yi, xerr=[[r.auroc - r.auroc_lo], [r.auroc_hi - r.auroc]], fmt=mk, color=c,
                    ms=6, lw=1.5, capsize=0, label=None if lab in seen else lab)
        seen.add(lab)
        ax.text(r.auroc_hi + 0.012, yi, f"{r.auroc:.2f}".replace(".", ","), va="center", fontsize=8, color="#3d3d3a")
    ax.axvline(0.5, ls="--", color="#9a9a96", lw=0.8)
    ax.text(0.505, -0.9, "acaso", fontsize=7, color="#6b6b6b")
    ax.set_yticks(range(len(d)), [NAMES.get(m, m) for m in d.model])
    ax.set_xlabel("AUROC (IC95% DeLong)")
    ax.set_xlim(0.45, 0.92)
    ax.set_ylim(-1.2, len(d) - 0.4)
    ax.grid(axis="x", color="#e6e6e3", lw=0.6)
    ax.set_axisbelow(True)
    for sp in ("top", "right"):
        ax.spines[sp].set_visible(False)
    h, l = ax.get_legend_handles_labels()
    order = [v[2] for v in KIND_STYLE.values()]
    hl = sorted(zip(h, l), key=lambda x: order.index(x[1]))
    ax.legend([x[0] for x in hl], [x[1] for x in hl], fontsize=7, loc="lower right", frameon=False)
    ax.xaxis.set_major_formatter(COMMA)
    fig.savefig(out)
    plt.close(fig)


def length_auroc(tl: pd.DataFrame, out: Path, models=("ensemble-5", "huatuo-grader-8b", "qwen3-8b", "gemma3-4b",
                                                        "mediphi-clinical", "phi3.5-mini")) -> None:
    """AUROC por tercil de tamanho do laudo (viés de tamanho)."""
    fig, ax = plt.subplots(figsize=(5.4, 3.0))
    cols = ["#6b6b6b", "#1baf7a", "#2a78d6", "#7aa9e6", "#eb6834", "#f2a07f"]
    marks = ["x", "D", "o", "o", "s", "s"]
    for m, c, mk in zip(models, cols, marks):
        g = tl[tl.model == m].sort_values("tercil")
        if g.empty:
            continue
        ax.plot(range(len(g)), g.auroc, marker=mk, color=c, lw=2, ms=6, label=NAMES.get(m, m))
    ax.set_xticks(range(3), ["T1 (curtos)", "T2", "T3 (longos)"])
    ax.set_ylabel("AUROC")
    ax.yaxis.set_major_formatter(COMMA)
    ax.grid(axis="y", color="#e6e6e3", lw=0.6)
    for sp in ("top", "right"):
        ax.spines[sp].set_visible(False)
    ax.legend(fontsize=7, frameon=False, bbox_to_anchor=(1.0, 0.5), loc="center left")
    fig.savefig(out)
    plt.close(fig)
