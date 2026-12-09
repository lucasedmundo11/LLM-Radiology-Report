# LLM-Radiology-Report

Avaliação **sem referência** da qualidade de laudos radiológicos (MIMIC-IV-Note) com LLMs **abertos**, validada por injeção controlada de erros (protocolo de Gertz et al., 2024).

- Contexto e dados: [`docs/01-dados.md`](docs/01-dados.md)
- Referencial teórico: [`docs/02-referencial-teorico.md`](docs/02-referencial-teorico.md) · BibTeX: [`refs/referencias.bib`](refs/referencias.bib)
- Metodologia: [`docs/03-metodologia.md`](docs/03-metodologia.md)
- Ambiente, hardware e modelos: [`docs/04-ambiente.md`](docs/04-ambiente.md)
- Artigo (SBC, LaTeX): [`paper/`](paper/) · Notebook Colab: [`notebooks/pipeline.ipynb`](notebooks/pipeline.ipynb)

> Os dados do MIMIC-IV-Note estão sob a DUA do PhysioNet e **não** são versionados (`data/` e `outputs/` estão no `.gitignore`). A avaliação dos laudos é feita apenas com modelos abertos executados localmente.

## Pipeline

| Etapa | Script | Saída |
|---|---|---|
| 1. Métricas determinísticas (2M notas) | `scripts/01_metrics.py` | `outputs/metrics.parquet`, Tabela 2 do artigo |
| 2. Amostra 5×60 + injeção de 5 tipos de erro | `scripts/02_sample_perturb.py` | `outputs/eval_set.parquet` (600 itens) |
| 2b. Auditoria automática das perturbações | `scripts/02b_audit_perturbations.py` | teto de detectabilidade |
| 3. LLM-juiz (7 modelos + estabilidade) | `scripts/03_judge.py` / `scripts/run_all.sh` | `outputs/judge/<prompt>/<modelo>.jsonl` |
| 3b. Baseline por regras (sem LLM) | `scripts/03b_baseline.py` | `outputs/judge/baseline/` |
| 3c. Robustez (troca de prompt, adendos pareados) | `scripts/run_robustez.sh` | `outputs/judge/swap_v2/`, `addendum_pareado/` |
| 4. Análise e figuras | `scripts/04_analysis.py` | `outputs/analysis/*.csv`, `paper/figs/` |
| 5. Exploratória: laudos com adendo | `scripts/05_addendum.py` | `outputs/analysis/addendum_*.csv` |
| 6. Tabelas do artigo | `scripts/06_paper_tables.py` | `paper/tabelas/p_*.tex` |

## Principais resultados
| Modelo | AUROC [IC95%] |
|---|---|
| Ensemble de 5 LLMs (exploratório) | 0,81 [0,78–0,85] |
| HuatuoGPT-3-Grader-8B | 0,75 [0,72–0,78] |
| Phi-3.5-mini · Gemma3-4B · MediPhi · Qwen3-8B | 0,69–0,70 |
| Baseline por regras (sem LLM) | 0,61 |
| MedGemma-1.5-4B · Prometheus-7B | ≈ acaso |

Detalhes em `docs/05-resultados.md` e `docs/06-analise-adversarial.md`; artigo em `paper/main.pdf`.

## Reprodução local (macOS/Linux com Ollama)

```bash
# 1) dados do curso em data/raw/: radiology_primeiras_2000000_notas.csv, radiology_detail.csv.gz
uv venv .venv && uv pip install -e ".[dev]" --python .venv/bin/python
.venv/bin/python -m pytest                      # 55 testes com laudos sintéticos

# 2) modelos (GGUF Q4_K_M)
for m in gemma3:4b phi3.5:3.8b qwen3:8b \
  hf.co/unsloth/medgemma-1.5-4b-it-GGUF:Q4_K_M hf.co/mradermacher/MediPhi-Clinical-GGUF:Q4_K_M \
  hf.co/mradermacher/HuatuoGPT-3-Grader-8B-GGUF:Q4_K_M hf.co/prometheus-eval/prometheus-7b-v2.0-GGUF:Q4_K_M
do ollama pull $m; done

# 3) pipeline
.venv/bin/python scripts/01_metrics.py
.venv/bin/python scripts/02_sample_perturb.py && .venv/bin/python scripts/02b_audit_perturbations.py
caffeinate -i bash scripts/run_all.sh         # ~4,5 h num M4 Pro (7 modelos × 600 + estabilidade)
caffeinate -i bash scripts/run_robustez.sh    # ~2,5 h: baseline, troca de prompt, adendos pareados
.venv/bin/python scripts/04_analysis.py && .venv/bin/python scripts/06_paper_tables.py
cd paper && tectonic -X compile main.tex
```

## Reprodução no Google Colab
Abra `notebooks/pipeline.ipynb`, aponte `DRIVE_DATA` para a pasta do Drive com os CSVs, configure `HF_TOKEN` (licenças Gemma/MedGemma aceitas) e rode. Por padrão o notebook avalia um subconjunto (`SUBSET=20`) com vLLM.

## Proposta complementar: avaliação híbrida local

O módulo independente [`integrations/hybrid-local/`](integrations/hybrid-local/)
acrescenta um pipeline local com regras explícitas, avaliação por critérios,
checkpoint por nota, monitor somente leitura, testes fictícios e agregados
públicos. Não substitui `src/llmrr`, os scripts acima nem o artigo original
[`paper/main.tex`](paper/main.tex).

O [desenho integrado e seus limites](integrations/hybrid-local/docs/INTEGRACAO_LUCAS.md)
e o [artigo integrado](integrations/hybrid-local/paper/integrado.pdf)
distinguem resultados reportados deste repositório, na revisão
`8b73e0cc18195738cb67566924a81a04e6383cd1`, dos resultados locais congelados.
Não houve nova inferência combinada, soma de coortes ou validação clínica.
AUROC no conjunto pareado, acurácia em textos fictícios e cobertura no recorte
real são medidas distintas. Autoria/instituição e revisão humana continuam
pendentes; Colab/vLLM não foi validado nesta contribuição.
