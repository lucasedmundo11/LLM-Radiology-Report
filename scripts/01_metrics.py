"""Etapa 1 — métricas determinísticas em todas as notas (≤ 2M) e descritivas por modalidade.

uso: python scripts/01_metrics.py [--nrows N] [--workers 10]
saídas: outputs/metrics.parquet, outputs/analysis/tab1_descritivas.csv
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))  # dispensa instalação do pacote
import argparse
import time
from multiprocessing import Pool

import pandas as pd

from llmrr import config
from llmrr.data import attach_metadata, load_detail, load_notes
from llmrr.metrics import describe_by, note_metrics


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--nrows", type=int, default=2_000_000)
    ap.add_argument("--workers", type=int, default=10)
    args = ap.parse_args()

    t0 = time.time()
    notes = attach_metadata(load_notes(nrows=args.nrows), load_detail())
    print(f"{len(notes):,} notas carregadas em {time.time()-t0:.0f}s", flush=True)

    with Pool(args.workers) as pool:
        rows = pool.map(note_metrics, notes.text.tolist(), chunksize=2000)
    met = pd.concat([notes.drop(columns=["text"]).reset_index(drop=True), pd.DataFrame(rows)], axis=1)
    print(f"métricas em {time.time()-t0:.0f}s", flush=True)

    (config.OUTPUTS / "analysis").mkdir(parents=True, exist_ok=True)
    met.to_parquet(config.OUTPUTS / "metrics.parquet", index=False)

    rr = met[met.note_type == "RR"]
    tab = describe_by(rr, "modality")
    tab.loc["TOTAL"] = describe_by(rr.assign(_all="TOTAL"), "_all").iloc[0]
    tab.to_csv(config.OUTPUTS / "analysis" / "tab1_descritivas.csv")
    with pd.option_context("display.width", 200, "display.max_columns", 12):
        print(tab[["n", "n_words_q50", "findings_words_q50", "impression_words_q50", "n_core_sections_mean",
                   "hedges_per_100w_mean", "has_findings", "has_impression"]].round(2))


if __name__ == "__main__":  # obrigatório: multiprocessing usa "spawn" no macOS/Windows
    main()
