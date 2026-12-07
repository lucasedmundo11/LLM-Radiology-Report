# 05 — Resultados da execução principal (07/12/2026)

Prompt **v2**, 7 modelos × 600 avaliações (300 originais + 300 perturbados), Ollama Q4_K_M, T=0, seed 42.
Gerado por `scripts/04_analysis.py --run v2 --stability v2_paraphrase`; tabelas completas em `outputs/analysis/` (fora do git).

## Validação da execução
- 600/600 itens por modelo; taxa de parse ≥ 99,5% (Phi 3 falhas, Prometheus 2 sem `[RESULT]`).
- Sanidade: juiz aleatório simulado AUROC 0,52; oráculo 1,00.
- Baixa sensibilidade da MedGemma é comportamento do modelo (JSON correto; a `analysis` chega a notar o problema mas marca `false`; consistência = 5 em 600/600).
- Prometheus no acaso é comportamento do modelo: a distribuição de notas é igual em originais e perturbados (moda 3).
- Suspensão da máquina (bateria em 1%, 09:50) inflou o tempo de parede de 2 itens de estabilidade → custo reportado pela mediana.

## Detecção (H1)
| Modelo | Se [IC95] | Esp [IC95] | AUROC [IC95] | discrim. pareada |
|---|---|---|---|---|
| HuatuoGPT-3-Grader-8B | 0,61 [0,55–0,66] | 0,87 [0,83–0,91] | **0,75 [0,71–0,78]** | 0,76 |
| Gemma3-4B | 0,44 [0,38–0,49] | 0,92 [0,88–0,94] | 0,70 [0,67–0,74] | 0,72 |
| Phi-3.5-mini | 0,83 [0,79–0,87] | 0,42 [0,36–0,47] | 0,70 [0,66–0,74] | 0,70 |
| MediPhi-Clinical | 0,54 [0,49–0,60] | 0,83 [0,78–0,87] | 0,69 [0,65–0,73] | 0,70 |
| Qwen3-8B | 0,41 [0,36–0,47] | 0,97 [0,94–0,98] | 0,69 [0,66–0,72] | 0,69 |
| Baseline por regras | 0,62 [0,56–0,67] | 0,57 [0,51–0,63] | 0,61 [0,57–0,65] | 0,63 |
| MedGemma-1.5-4B | 0,09 [0,06–0,12] | 0,99 [0,98–1,00] | 0,54 [0,52–0,56] | 0,54 |
| Prometheus-7B-v2 | 0,57 [0,51–0,63] | 0,46 [0,41–0,52] | 0,53 [0,48–0,57] | 0,52 |

## Geral × médico (H2) — McNemar exato e DeLong, Bonferroni (k=6)
| Par | acurácia | ΔAUROC (méd − geral) | p DeLong (Bonf.) |
|---|---|---|---|
| Qwen3 → HuatuoGPT-3-Grader | 0,69 → 0,74 (p_McN,Bonf=0,05) | **+0,058** | 0,004 |
| Gemma3 → MedGemma | 0,68 → 0,54 (p<0,001) | **−0,161** | <0,001 |
| Phi-3.5 → MediPhi | 0,63 → 0,69 (p=0,10) | −0,006 | 1,0 |
→ Treino médico genérico não garante juiz melhor; o ganho veio do modelo treinado especificamente para avaliação (Huatuo-Grader).

## Por tipo de erro (sensibilidade; teto de detectabilidade entre parênteses)
| Modelo | inserção (1,00) | lateralidade (0,95) | omissão (0,83) | ortografia (1,00) | outros (1,00) |
|---|---|---|---|---|---|
| Huatuo | 0,90 | 0,58 | 0,40 | 0,50 | 0,65 |
| Qwen3 | 0,90 | 0,33 | 0,05 | 0,25 | 0,52 |
| Gemma3 | 0,75 | 0,38 | 0,20 | 0,40 | 0,45 |
| Phi-3.5 | 0,95 | 0,88 | 0,67 | 0,81 | 0,85 |
| MediPhi | 0,88 | 0,60 | 0,28 | 0,23 | 0,72 |
| Baseline | 0,77 | 0,60 | 0,37 | 0,78 | 0,57 |
Omissão é o erro mais difícil; inserção o mais fácil. O Phi tem Se alta à custa de Esp 0,42 (marca quase tudo). Item correto (typed_sens) é bem menor que a Se global: os modelos detectam "algo errado", mas frequentemente classificam o tipo errado.

## Outros achados
- **Viés por tamanho**: AUROC cai do tercil mais curto para o mais longo em todos os LLMs (Huatuo 0,80 → 0,70; Qwen3 0,76 → 0,63; MediPhi 0,78 → 0,60).
- **Modalidade**: sem padrão consistente; RM tende a ser a pior para os genéricos.
- **Estabilidade (paráfrase do prompt, n=50)**: κ 0,59–0,68 em 5 modelos; Prometheus 0,26; MedGemma −0,06 (quase nunca marca erro, κ instável).
- **Concordância entre modelos**: κ par a par de has_error 0,4–0,5 entre os bons juízes; α de Krippendorff das notas 1–5 ≈ 0 → as notas holísticas não são confiáveis; o checklist é.
- **Validade convergente**: |ρ| ≤ 0,15 entre notas do LLM e métricas determinísticas.
- **Custo (mediana s/laudo)**: Huatuo 1,55 · Gemma 2,67 · MedGemma 2,88 · Phi 3,34 · MediPhi 3,46 · Qwen3 4,29 · Prometheus 6,66.

## Exploratório — laudos com adendo (Huatuo, 100 × 100, pareado por modalidade)
Laudos que depois receberam adendo foram marcados com mais frequência (22% vs. 14%; escore médio 0,30 vs. 0,18), mas a diferença não é significativa (Mann-Whitney unilateral p = 0,072; AUC de grupo 0,54). Só 9% dos laudos com adendo trazem o adendo no próprio texto. Sinal fraco, coerente com a hipótese, mas inconclusivo com n = 100.
