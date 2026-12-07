# 06 — Análise adversarial dos resultados (07/12/2026)

Objetivo: procurar inconsistências e ameaças à validade antes de escrever o artigo. Cada ponto foi testado nos dados quando possível (script de verificação no scratchpad; números abaixo).

## A. Verificados e robustos (entram no artigo como análise de sensibilidade)
| Ameaça | Teste | Resultado |
|---|---|---|
| Itens original/perturbado do mesmo laudo não são independentes (DeLong assume independência) | bootstrap por laudo (cluster, 400 reamostragens) | IC praticamente iguais (Huatuo 0,72–0,78 vs DeLong 0,71–0,78) → conclusões mantidas |
| Vazamento: 15 laudos do smoke test guiaram o ajuste do prompt v2 | AUROC sem esses 15 laudos | variação ≤ 0,004 em todos os modelos |
| Falhas de parse excluídas (análise por caso completo) | contar falha como "sem erro" (ITT) | Phi e Prometheus inalterados (5 itens no total) |
| Falha da MedGemma por template de chat | `ollama show --template` | template idêntico ao do Gemma3 (que funciona) → falha é do modelo |
| Mapeamento da lista de booleanos do Huatuo para os itens | Se do item correto por tipo | coerente (inserção 0,88; omissão 0,37 ≈ Se global) |

## B. Problemas encontrados
1. **Artefato na omissão — lacuna na numeração.** 47% (28/60) das impressões com omissão ficam com numeração "1., 3." (originais: 0,3%). É uma pista superficial. Os modelos **não** a exploram (Se com/sem lacuna: Huatuo 0,43/0,38; Phi 0,64/0,69; Qwen 0,04/0,06), mas é uma falha de validade evitável. *Correção*: renumerar após remover o item e rerodar os 60 itens de omissão × 7 modelos (~25 min).
2. **H2 confundida com o formato de prompt.** O Huatuo usa o template nativo (resposta curta, sem raciocínio) e o Qwen3 o prompt v2 genérico; parte do +0,06 pode ser do formato, não do treino. O mesmo vale para o Prometheus (escala holística 1–5). *Correção*: rodar Huatuo com o prompt v2 genérico e Qwen3 com o template do Huatuo (~50 min).
3. **O ranking depende do ponto de operação.** Huatuo tem o melhor AUROC, mas a Esp ≥ 0,90 a Se cai para 0,30 (score inteiro, sem desempate), enquanto Gemma3 = 0,45 e Qwen3 = 0,41. *Correção*: reportar Se a Esp fixa e discutir (sem custo).
4. **Exploratório de adendos confundido por tamanho.** Laudos com adendo são mais longos (mediana 1.514 vs 1.047 caracteres; p = 0,02). Estratificando por tamanho, a diferença some nos longos (0,21 vs 0,21) e aparece nos curtos (0,24 vs 0,09). *Correção*: parear também por tercil de tamanho e aumentar para 250 por grupo (~15 min com o Huatuo).
5. **Krippendorff rotulado errado.** A legenda diz "modelos genéricos", mas inclui MediPhi e a MedGemma (nota constante 5). Sem a MedGemma, α da consistência = 0,13 (ainda ≈ ausência de concordância). *Correção*: corrigir rótulo e reportar com/sem avaliador constante.

## C. Oportunidades de melhoria (sem nova inferência)
- **Ensemble**: média de ranks dos 5 LLMs funcionais → AUROC 0,81 (Huatuo + Phi: 0,78), acima de qualquer modelo isolado. Resultado prático relevante.
- **Bootstrap por laudo** como IC principal ou suplementar.
- **Especificidade é limite inferior**: os originais podem conter erros reais. 88 dos 300 originais foram marcados por ≥ 1 dos 4 juízes coerentes e 7 por ≥ 3 — candidatos a erros reais, para inspeção qualitativa.

## D. Limitações a declarar (não corrigíveis no prazo)
- Erros sintéticos e checklist alinhado à taxonomia dos erros injetados (o juiz "sabe o que procurar") → desempenho em erros reais tende a ser menor.
- Baseline por regras escrito conhecendo os injetores (otimista); mesmo assim fica abaixo dos LLMs.
- Uma quantização (Q4_K_M), T = 0, uma semente; vLLM (Colab) pode diferir numericamente do Ollama.
- Inglês, um único hospital (BIDMC); sem padrão-ouro humano.
- **Notebook do Colab e backend vLLM ainda não executados** — precisa de um teste real no Colab.

## E. Status das correções (executadas em 07/12, `scripts/run_robustez.sh`)
| Problema | Correção | Resultado |
|---|---|---|
| B1 lacuna na numeração | injetor renumera; 28 itens reavaliados × 7 modelos (+3 de estabilidade) | resolvido; Se de omissão mudou nos dois sentidos (Gemma 0,20→0,17; Huatuo 0,40→0,43; Phi 0,67→0,70) → pista não era explorada; conclusões iguais |
| B2 H2 × formato de prompt | troca de templates Qwen3 ↔ Huatuo (600 itens cada) | resolvido; Huatuo > Qwen3 com o prompt igualado (+0,09 genérico; +0,17 template Huatuo) → efeito é do treino como avaliador |
| B3 ponto de operação | `rob_sens_esp90` | reportado; ranking muda a Esp ≥ 0,90 |
| B4 adendos × tamanho | pareamento modalidade × tercil, 250/grupo, + logística ajustada | diferença de tamanho não significativa (p = 0,29); efeito do adendo não significativo (p = 0,085; OR ajustado 1,37, p = 0,17) |
| B5 rótulo Krippendorff | `krippendorff_table` lista avaliadores e exclui constantes | corrigido; α ≤ 0,13 |
| C ensemble / bootstrap / sensibilidade | `add_ensemble`, `cluster_bootstrap_auc`, `sensitivity_checks` | Ensemble AUROC 0,81 [0,78–0,85] (exploratório); bootstrap ≈ DeLong; smoke/ITT sem efeito |

Pendente: teste real do notebook no Colab (backend vLLM) — depende do usuário.
