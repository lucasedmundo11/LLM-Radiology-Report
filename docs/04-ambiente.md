# 04 — Ambiente, hardware e modelos

## Hardware disponível (inspecionado em 2026-12-07)
| Item | Valor |
|---|---|
| Máquina | MacBook Pro, **Apple M4 Pro** (14 CPU: 10P+4E · 20 núcleos GPU · Metal 4) |
| Memória | **48 GB unificada** (CPU e GPU compartilham) |
| Disco | 165 GB livres |
| Runtime | Ollama 0.40 (llama.cpp/Metal) · PyTorch 2.11 com MPS · Python 3.13 · `uv` |
| CUDA | não (vLLM/bitsandbytes **não** rodam localmente → Colab) |

### Benchmark real (qwen3:8b Q4_K_M, Ollama, 12 laudos do MIMIC, rubrica JSON, T=0)
| Métrica | Valor |
|---|---|
| Prompt médio | 575 tokens |
| Saída média | 192 tokens |
| Decodificação | **44,7 tok/s** |
| Tempo por laudo | **5,0 s** (sequencial) · 4,8 s com 4 requisições paralelas → gargalo é a decodificação, **paralelismo não ajuda** |
| JSON válido | 6/6 |
| VRAM usada | 5,1 GB (100% GPU) |

### Dimensionamento
- **Memória**: 48 GB comportam qualquer modelo ≤ 9B em Q8_0 (~9 GB) ou mesmo bf16 (~16 GB); dá para manter 2–3 modelos carregados. Usaremos **Q4_K_M** pela velocidade (≈1,7× mais rápido que Q8) — registrar como limitação; checagem Q4×Q8 num subconjunto de 50 laudos é opcional.
- **Dados**: o CSV de 2M notas carrega em 10 s com 4,6 GB de RAM → métricas determinísticas no conjunto **completo** (2M) sem custo relevante.
- **Tempo de inferência** (600 avaliações por modelo, ver `03-metodologia.md`):

| Modelo | Tamanho | s/laudo (estim.) | 600 avaliações |
|---|---|---|---|
| 4B (Gemma/MedGemma) | ~3 GB | ~3 s | ~30 min |
| 3,8B (Phi/MediPhi) | ~2,4 GB | ~3 s | ~30 min |
| 7–8B (Qwen3, Huatuo, Prometheus) | ~5 GB | ~5 s (medido) | ~50 min |
| **Total 7 modelos** | | | **≈ 4,5 h** (+ ~45 min do teste de estabilidade) |

**Medido na execução principal (prompt v2, 600 avaliações, mediana s/laudo):** HuatuoGPT-3-Grader 1,55 (só 12 tokens de saída) · Gemma3-4B 2,67 · MedGemma 2,88 · Phi-3.5 3,34 · MediPhi 3,46 · Qwen3-8B 4,29 · Prometheus 6,66. Total ≈ 4,1 h de GPU. A máquina suspendeu às 09:50 de 07/12 (bateria em 1%) durante o teste de estabilidade; isso inflou o tempo de parede de 2 itens do Qwen3, motivo pelo qual a tabela de custo usa a **mediana**. Lição: rodar ligado à tomada (`caffeinate -i` não impede a suspensão por bateria crítica).

→ A execução principal cabe numa noite **localmente**. O notebook do Colab reproduz o pipeline (vLLM na GPU) e, por padrão, roda um subconjunto para quem não tiver tempo de GPU.

## Ferramentas (todas abertas)
| Finalidade | Ferramenta |
|---|---|
| Execução local (principal) | Ollama + GGUF do HF Hub (`ollama pull hf.co/<repo>:Q4_K_M`) |
| Execução reprodutível | Google Colab: `vllm` (GPU), `notebooks/pipeline.ipynb` |
| Modelos | Hugging Face Hub (`hf` CLI) |
| Saída estruturada | JSON (`format` do Ollama / guided decoding do vLLM) + `pydantic` |
| Análise | `pandas`, `scipy`, `statsmodels`, `scikit-learn`, `krippendorff`, `textstat`, `matplotlib` |
| Pesquisa bibliográfica | `feynman rank` (OpenAlex/arXiv), API arXiv, Crossref (BibTeX) |
| Download dos dados | `gdown` (IDs do Drive levantados via Playwright) |
| Artigo | LaTeX, modelo SBC |

## Modelos — desenho em **pares controlados** (mesmo backbone, com vs. sem treino médico)
Verificados no HF Hub (arquitetura via `config.json`, licença via model card).

| Família | Geral | Médico | Base comum | Licença |
|---|---|---|---|---|
| Gemma 3 · 4B | `google/gemma-3-4b-it` | `google/medgemma-1.5-4b-it` (treinado com radiologia) | Gemma 3 4B | Gemma / HAI-DEF (*gated*) |
| Phi-3.5 · 3,8B | `microsoft/Phi-3.5-mini-instruct` | `microsoft/MediPhi-Clinical` (documentos clínicos) | Phi-3.5-mini | MIT |
| Qwen3 · 8B | `Qwen/Qwen3-8B` | `FreedomIntelligence/HuatuoGPT-3-Grader-8B` (**avaliador médico com rubrica**) | Qwen3-8B | Apache-2.0 |
| Mistral · 7B | — | `prometheus-eval/prometheus-7b-v2.0` (**avaliador geral com rubrica**) | Mistral-7B | Apache-2.0 |

**Sobre o Prometheus-7B** (pergunta do grupo): ele **não é médico** — foi treinado para dar nota a textos com rubrica (Feedback/Preference Collection). Entra como **juiz especializado geral**, contraposto ao **HuatuoGPT-3-Grader** (juiz especializado médico, mesma ideia de rubrica, treinado com casos médicos). Isso permite separar dois efeitos: *ser treinado para avaliar* × *ser treinado em medicina*.

Outros modelos médicos abertos avaliados e não incluídos no núcleo:
| Modelo | Motivo |
|---|---|
| `m42-health/Llama3-Med42-8B` (vs. Llama-3.1-8B) | bom par opcional; Llama é *gated* e o contexto é de 8k |
| `Intelligent-Internet/II-Medical-8B` (Qwen3-8B) | modelo de raciocínio: respostas longas (≥10× tokens) → lento |
| `EPFLiGHT/Meditron3-8B`, `aaditya/Llama3-OpenBioLLM-8B` | voltados a perguntas e respostas médicas; Meditron3 é *gated* |
| `tokyotech-llm/Medical-Qwen3-Swallow-8B` | foco em japonês |
| `BioMistral/BioMistral-7B` | antigo, segue instruções mal |
| `google/medgemma-2-*`, `medgemma-27b` | lançado em 12/2026 (risco de compatibilidade) ou grande demais |
| `StanfordAIMI/GREEN-RadLlama2-7b` | exige laudo de referência |

Todos os 7 do núcleo têm GGUF no HF (`unsloth/…`, `mradermacher/…`) → rodam no Ollama. Os *gated* (Gemma/MedGemma) exigem aceitar a licença no HF e `HF_TOKEN` (Colab: `userdata`).

## Restrições de uso dos dados
MIMIC-IV-Note está sob DUA do PhysioNet: **proibido** enviar texto a APIs de terceiros e redistribuir. Inferência só local/Colab; `data/` e `outputs/` no `.gitignore`; o repositório publica código, prompts e métricas agregadas.

## Estrutura do repositório
```
docs/            contexto, referencial, metodologia, pesquisas (feynman)
refs/            referencias.bib
data/raw/        CSVs do Drive (não versionado)
src/             parser de seções, métricas, injeção de erros, juiz LLM, análise
prompts/         rubrica e prompts versionados
notebooks/       pipeline.ipynb (Colab)
paper/           LaTeX SBC
outputs/         resultados brutos (não versionado)
```
