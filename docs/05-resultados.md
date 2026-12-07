# 05 — Resultados finais (07/12/2026, após as correções da análise adversarial)

Prompt **v2**, 7 modelos × 600 avaliações (300 originais + 300 perturbados), Ollama Q4_K_M, T=0, seed 42.
Omissões **renumeradas** (sem a pista "1., 3."; 28 itens reavaliados — ver `06-analise-adversarial.md`).
Gerado por `scripts/04_analysis.py` (padrões: `--run v2 --stability v2_paraphrase --swap swap_v2`); tabelas em `outputs/analysis/` (fora do git).

## Validação da execução
- 600/600 itens por modelo, sem duplicatas, digest único por modelo; parse ≥ 99,5% (Phi 3 falhas, Prometheus 3 sem `[RESULT]`). Logs de erro vazios.
- Sanidade: juiz aleatório simulado AUROC 0,52; oráculo 1,00.
- MedGemma (Se 0,08) e Prometheus (AUROC 0,53) são comportamento dos modelos, não falha de formato (ver 06).
- Custo pela mediana (a suspensão da máquina inflou 2 itens de estabilidade).

## Detecção (H1)
IC do AUROC: DeLong; entre colchetes duplos, bootstrap por laudo (respeita o pareamento).
| Modelo | Se [IC95] | Esp [IC95] | AUROC [DeLong] [[bootstrap]] | Se @ Esp ≥ 0,90 |
|---|---|---|---|---|
| **Ensemble-5** (média de ranks, voto da maioria)* | 0,57 [0,51–0,62] | 0,92 [0,88–0,95] | **0,81 [0,78–0,85] [[0,78–0,84]]** | **0,59** |
| HuatuoGPT-3-Grader-8B | 0,61 [0,56–0,67] | 0,87 [0,83–0,91] | 0,75 [0,72–0,78] [[0,72–0,78]] | 0,29 |
| Phi-3.5-mini | 0,84 [0,79–0,88] | 0,42 [0,36–0,47] | 0,70 [0,66–0,74] [[0,67–0,73]] | 0,16 |
| Gemma3-4B | 0,43 [0,38–0,49] | 0,92 [0,88–0,94] | 0,70 [0,66–0,73] [[0,67–0,73]] | 0,44 |
| MediPhi-Clinical | 0,54 [0,49–0,60] | 0,83 [0,78–0,87] | 0,69 [0,65–0,73] [[0,66–0,72]] | 0,21 |
| Qwen3-8B | 0,41 [0,36–0,47] | 0,97 [0,94–0,98] | 0,69 [0,66–0,72] [[0,66–0,72]] | 0,41 |
| Baseline por regras | 0,62 [0,56–0,67] | 0,57 [0,51–0,63] | 0,61 [0,57–0,65] [[0,58–0,63]] | 0,12 |
| MedGemma-1.5-4B | 0,08 [0,06–0,12] | 0,99 [0,98–1,00] | 0,54 [0,52–0,56] | 0,08 |
| Prometheus-7B-v2 | 0,58 [0,52–0,63] | 0,46 [0,41–0,52] | 0,53 [0,49–0,57] | 0,03 |

\* Membros escolhidos após ver os resultados (os 5 LLMs acima do baseline) → resultado **exploratório**.
**Ponto de operação**: o Huatuo lidera em AUROC, mas seu score tem só 5 níveis; a Esp ≥ 0,90 o limiar salta para Esp 0,96 e a Se cai a 0,29, abaixo de Gemma3 (0,44) e Qwen3 (0,41). O ranking depende do uso pretendido (triagem × alerta de alta precisão).

## Geral × médico (H2) — McNemar exato e DeLong, Bonferroni (k=6)
| Par | acurácia | ΔAUROC (méd − geral) | p DeLong (Bonf.) |
|---|---|---|---|
| Qwen3 → HuatuoGPT-3-Grader | 0,69 → 0,74 (p_McN,Bonf = 0,03) | **+0,06** | 0,002 |
| Gemma3 → MedGemma | 0,67 → 0,54 (p < 0,001) | **−0,16** | < 0,001 |
| Phi-3.5 → MediPhi | 0,63 → 0,69 (p = 0,15) | −0,01 | 1,0 |

**Controle do formato de prompt (troca de templates, 600 itens cada):**
| Comparação | AUROC | Δ | p DeLong |
|---|---|---|---|
| Qwen3 × Huatuo, ambos no prompt genérico v2 | 0,69 → **0,78** | +0,09 | < 0,001 |
| Qwen3 × Huatuo, ambos no template do Huatuo | 0,58 → **0,75** | +0,17 | < 0,001 |
| Huatuo: template nativo → genérico | 0,75 → 0,78 | +0,03 | 0,19 |
| Qwen3: genérico → template do Huatuo | 0,69 → 0,58 | −0,11 | < 0,001 |
→ A vantagem do Huatuo persiste (e aumenta) com o prompt igualado: o ganho vem do **treino como avaliador**, não do formato. Treino médico genérico (MedGemma, MediPhi) não garante juiz melhor. Com o prompt genérico o Huatuo fica mais sensível (Se 0,81; Esp 0,73).

## Por tipo de erro (sensibilidade; teto de detectabilidade entre parênteses)
| Modelo | inserção (1,00) | lateralidade (0,95) | omissão (0,83) | ortografia (1,00) | outros (1,00) |
|---|---|---|---|---|---|
| Huatuo | 0,90 | 0,58 | 0,43 | 0,50 | 0,65 |
| Qwen3 | 0,90 | 0,33 | 0,05 | 0,25 | 0,52 |
| Gemma3 | 0,75 | 0,38 | 0,17 | 0,40 | 0,45 |
| Phi-3.5 | 0,95 | 0,88 | 0,70 | 0,81 | 0,85 |
| MediPhi | 0,88 | 0,60 | 0,28 | 0,23 | 0,72 |
| Ensemble-5 | — | — | 0,23 | — | — |
| Baseline | 0,77 | 0,60 | 0,37 | 0,78 | 0,57 |
Omissão é o erro mais difícil; inserção o mais fácil. O Phi tem Se alta à custa de Esp 0,42. A Se do item correto é bem menor que a Se global: os modelos percebem "algo errado", mas frequentemente classificam o tipo errado.

## Outros achados
- **Viés por tamanho**: AUROC cai do tercil mais curto para o mais longo em todos os LLMs (Huatuo 0,80 → 0,71; Qwen3 0,76 → 0,63; Ensemble 0,87 → 0,78).
- **Modalidade**: sem padrão consistente; RM tende a ser a pior para os genéricos.
- **Estabilidade (paráfrase do prompt, n=50)**: κ 0,59–0,68 em 5 modelos; Prometheus 0,20; MedGemma −0,06.
- **Concordância entre modelos**: κ de has_error 0,4–0,5 entre os bons juízes; α de Krippendorff das notas 1–5 entre −0,01 e 0,08 (0,13 no máximo sem a MedGemma, que dá nota constante) → notas holísticas não são confiáveis; o checklist é.
- **Validade convergente**: |ρ| ≤ 0,15 entre notas do LLM e métricas determinísticas.
- **Custo (mediana s/laudo, execução principal)**: Huatuo 1,55 · Gemma 2,67 · MedGemma 2,88 · Phi 3,34 · MediPhi 3,46 · Qwen3 4,29 · Prometheus 6,66.
- **Robustez**: sem os 15 laudos do smoke test, AUROC varia ≤ 0,004; contar falha de parse como "sem erro" não altera nada.

## Exploratório — laudos com adendo (Huatuo, 250 × 250, pareado por modalidade × tercil de tamanho)
Marcados com erro: 22,4% (com adendo) vs. 17,2% (sem); AUC de grupo 0,53; Mann-Whitney unilateral p = 0,085. Após o pareamento a diferença de tamanho deixou de ser significativa (mediana 1.514 vs 1.300 caracteres; p = 0,29); em regressão logística ajustada por tamanho, OR do adendo = 1,37 (p = 0,17). Sinal na direção esperada, **não significativo** — o juiz não discrimina de forma útil os laudos que viriam a ser corrigidos (erros reais tendem a ser mais sutis que os sintéticos, ou o adendo nem sempre corrige erro).
