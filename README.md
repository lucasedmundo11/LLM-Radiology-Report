# LLM-Radiology-Report

Avaliação **sem referência** da qualidade de laudos radiológicos (MIMIC-IV-Note) com LLMs **abertos**, validada por injeção controlada de erros (protocolo de Gertz et al., 2024).

- Contexto e dados: [`docs/01-dados.md`](docs/01-dados.md)
- Referencial teórico: [`docs/02-referencial-teorico.md`](docs/02-referencial-teorico.md) · BibTeX: [`refs/referencias.bib`](refs/referencias.bib)
- Metodologia: [`docs/03-metodologia.md`](docs/03-metodologia.md)
- Ambiente, hardware e modelos: [`docs/04-ambiente.md`](docs/04-ambiente.md)
- Artigo (SBC, LaTeX): [`paper/`](paper/) · Notebook Colab: [`notebooks/pipeline.ipynb`](notebooks/pipeline.ipynb)

> Os dados do MIMIC-IV-Note estão sob a DUA do PhysioNet e **não** são versionados (`data/` e `outputs/` estão no `.gitignore`). Nenhum texto é enviado a APIs externas.

## Pipeline

| Etapa | Script | Saída |
|---|---|---|
| 1. Métricas determinísticas (2M notas) | `scripts/01_metrics.py` | `outputs/metrics.parquet`, Tabela 1 |
| 2. Amostra 5×60 + injeção de 5 tipos de erro | `scripts/02_sample_perturb.py` | `outputs/eval_set.parquet` (600 itens) |
| 3. LLM-juiz (7 modelos) | `scripts/03_judge.py` / `scripts/run_all.sh` | `outputs/judge/<prompt>/<modelo>.jsonl` |
| 4. Análise e figuras | `scripts/04_analysis.py` | `outputs/analysis/*.csv`, `paper/figs`, `paper/tabelas` |
| 5. Exploratória: laudos com adendo | `scripts/05_addendum.py` | `outputs/analysis/addendum_*.csv` |

## Reprodução local (macOS/Linux com Ollama)

```bash
# 1) dados do curso em data/raw/: radiology_primeiras_2000000_notas.csv, radiology_detail.csv.gz
uv venv .venv && uv pip install -e ".[dev]" --python .venv/bin/python
.venv/bin/python -m pytest                      # 53 testes com laudos sintéticos

# 2) modelos (GGUF Q4_K_M)
for m in gemma3:4b phi3.5:3.8b qwen3:8b \
  hf.co/unsloth/medgemma-1.5-4b-it-GGUF:Q4_K_M hf.co/mradermacher/MediPhi-Clinical-GGUF:Q4_K_M \
  hf.co/mradermacher/HuatuoGPT-3-Grader-8B-GGUF:Q4_K_M hf.co/prometheus-eval/prometheus-7b-v2.0-GGUF:Q4_K_M
do ollama pull $m; done

# 3) pipeline
.venv/bin/python scripts/01_metrics.py
.venv/bin/python scripts/02_sample_perturb.py
caffeinate -i bash scripts/run_all.sh         # ~4,5 h num M4 Pro (7 modelos × 600 + estabilidade)
.venv/bin/python scripts/04_analysis.py --run v2 --stability v2_paraphrase
cd paper && tectonic -X compile main.tex
```

## Reprodução no Google Colab
Abra `notebooks/pipeline.ipynb`, aponte `DRIVE_DATA` para a pasta do Drive com os CSVs, configure `HF_TOKEN` (licenças Gemma/MedGemma aceitas) e rode. Por padrão o notebook avalia um subconjunto (`SUBSET=20`) com vLLM.
