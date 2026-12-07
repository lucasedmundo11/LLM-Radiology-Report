# 03 — Metodologia

> Decisões do grupo (2026-12-07): incluir Prometheus-7B e mais modelos médicos; **sem anotação humana**; amostragem e dimensionamento definidos por critério estatístico e de hardware (abaixo).
>
> **Ajustes feitos na implementação (2026-12-07):**
> - Elegíveis após filtros (RR, F+I, sem adendo, P5–P95): **1.140.697**.
> - **Omissão** remove o 1º achado *positivo*: frases negativas, de comunicação ou de recomendação são preservadas.
> - **Inserção** escolhe o achado pela *região anatômica* inferida do laudo (cabeça, tórax, abdome, coluna, vascular, MSK, mama).
> - **Prompt v2**, congelado após o smoke test (n=15 laudos):
>   - O v1 fazia os Gemma-4B citarem a impressão no campo `evidence` em 100% dos casos e marcarem tudo como `false`.
>   - O v2 pede uma `analysis` curta **antes** das flags e a `evidence` **depois**, preenchida só se houver flag.
>   - Inclui um aviso neutro ("alguns laudos têm erro, outros não").
>   - Limita o tamanho dos campos de texto no esquema JSON (`maxLength`).
>   - Efeito no smoke test: AUROC do Gemma 0,60→0,74, do Phi 0,70→0,84 e do MedGemma 0,50→0,57.
> - O teste de estabilidade usa `rubric_v2_paraphrase`.
> - Os 15 laudos do smoke test também estão no conjunto final (vazamento pequeno, 5%). Isso fica registrado como limitação.

## Pergunta de pesquisa
LLMs abertos de pequeno porte (3,8–8B, executáveis em notebook/Colab) conseguem **avaliar a qualidade de laudos radiológicos reais, sem laudo de referência**, e detectar erros clinicamente relevantes? O treino médico, ou o treino específico para avaliar com rubrica, melhora esse desempenho em relação ao modelo geral com o **mesmo backbone**?

Hipóteses:
- **H1** — os modelos detectam erros injetados acima do acaso (AUROC > 0,5), e os de 8B chegam perto dos 82,7% que o GPT-4 alcançou em Gertz et al.
- **H2** — o modelo médico supera o geral do mesmo par (Gemma×MedGemma, Phi×MediPhi, Qwen3×HuatuoGPT-Grader).
- **H3** — a detecção varia por tipo de erro: ortografia e lateralidade são mais fáceis; omissão é mais difícil.

## Por que não GREEN / RaTEScore / RadGraph-F1
Essas métricas comparam um laudo *gerado* com um laudo *de referência*. Aqui o objeto é o próprio laudo humano, e não há referência. Por isso a avaliação é **sem referência**, e as categorias de erro dessas métricas e de Gertz servem de **taxonomia**.

## Dimensões de qualidade
| # | Dimensão | Método |
|---|---|---|
| D1 | Completude estrutural (EXAMINATION/INDICATION/TECHNIQUE/COMPARISON/FINDINGS/IMPRESSION) | regex |
| D2 | Nexo causal / consistência FINDINGS↔IMPRESSION (lateralidade, negação, achado sem suporte, omissão) | LLM |
| D3 | A impressão responde à indicação clínica | LLM |
| D4 | Linguagem (ortografia, ambiguidade, excesso de termos de incerteza) | regras + LLM |
| D5 | Impressão acionável (concisa, prioriza o crítico, recomenda quando cabível) | LLM |

Fora de escopo, porque os dados são anonimizados ou o item não existe em laudo de imagem: identificação do paciente, datas, CID e prescrição.

## Dados e amostragem
- **Universo**: as primeiras 2.000.000 de notas de radiologia (limite do readme), com 204.375 pacientes; 1.977.910 são laudos (RR) e 22.090 são adendos (AR).
- **Métricas determinísticas (D1, D4-regras)**: aplicadas a **todas as 2M notas** (carrega em 10 s e usa 4,6 GB de RAM), com descritivas por modalidade (média, mediana, quartis).
- **Elegíveis para o LLM**: laudos RR com FINDINGS **e** IMPRESSION → 1.298.033 (TC 356k · RX tórax 255k · RM 121k · US 88k · outros 477k). Filtros adicionais: tamanho entre P5 e P95, e o adendo é excluído.
- **Amostra do LLM**: **300 laudos originais**, estratificados em **60 por modalidade** (RX tórax, TC, RM, US, outros), sorteados com semente fixa (`seed=42`) e no máximo 1 laudo por paciente.
- **Conjunto perturbado**: cada original gera **1 cópia com 1 erro**, balanceada em **60 por tipo de erro** e 12 por tipo×modalidade. Total: **600 avaliações por modelo**, num desenho pareado em que cada laudo serve de controle da sua versão com erro.

### Justificativa estatística do tamanho (n = 300 + 300)
| Objetivo | Cálculo | Resultado |
|---|---|---|
| Sensibilidade global (p≈0,8) com IC95% ±5 pp | n = z²p(1−p)/E² | 246 → **300 dá ±4,5 pp** |
| Especificidade nos 300 originais | idem | ±4,5 pp |
| Sensibilidade por tipo de erro (n=60) | idem | ±10 pp (exploratório) |
| Diferença pareada entre modelos (McNemar), Δ=10 pp, discordância 20%, poder 80% | Connor (1987) | 155; **239 com Bonferroni para 6 comparações** → 300 é suficiente |
| AUROC ≈ 0,85, 300 vs. 300 | Hanley & McNeil (1982) | IC95% ±0,03 |

Custo: 600 avaliações × 7 modelos ≈ **4,5 h** no M4 Pro (`04-ambiente.md`).

## Pipeline
```
CSV 2M ─► parser de seções ─► métricas determinísticas (2M) ─► descritivas por modalidade
              │
              └─► elegíveis (F+I) ─► amostra estratificada 5×60 = 300
                         ├─► 300 ORIGINAIS
                         └─► 300 PERTURBADOS (1 erro cada; 5 tipos × 60)
                                   │
              7 modelos × rubrica-checklist (JSON, T=0, sem "thinking")
                                   │
     detecção (Se, Esp, AUROC) · pares geral×médico · por tipo/modalidade · estabilidade
```

### Etapa 1 — Pré-processamento e métricas determinísticas
- Parser de seções, normalização de espaços e escolha do `exam_name` principal (ignorando modificadores como "-76 BY SAME PHYSICIAN").
- Por nota: seções presentes, palavras por seção, razão IMPRESSION/FINDINGS, densidade de termos de incerteza, legibilidade, tokens `___`, palavras fora do vocabulário (ortografia).

### Etapa 2 — Injeção controlada de erros (protocolo de Gertz et al., 2024)
São as 5 categorias de Gertz (*Radiology*, 2024), em que o GPT-4 detectou 82,7% dos erros:
1. **Omissão**: remover da IMPRESSION a frase do achado principal.
2. **Inserção**: adicionar à IMPRESSION um achado plausível para a modalidade e ausente em FINDINGS, tirado de uma lista por modalidade.
3. **Ortografia**: erro tipográfico num termo clínico (troca ou transposição de caracteres).
4. **Troca de lado**: left↔right na IMPRESSION; só se aplica a laudos com lateralidade, que são 80,5% dos elegíveis (Sangwaiya et al., 2009).
5. **Outros**: inverter a negação ("no X"↔"X") ou trocar a gravidade/tamanho (small↔large, mild↔severe).

A injeção é feita **por regras determinísticas**, sem LLM. Cada alteração é registrada (tipo, trecho original, trecho novo), e 20 casos por tipo são inspecionados pelo grupo para checar se a perturbação é plausível. Esse é um controle de qualidade da injeção, não uma anotação de qualidade dos laudos.

### Etapa 3 — LLM-como-juiz
- **Rubrica em formato checklist** (sim/não por item) mais notas de 1 a 5 em D2–D5. O checklist é o formato nativo do HuatuoGPT-3-Grader e do Prometheus, e permite comparar todos os modelos no mesmo formato. Itens:
  "a impressão contém achado sem suporte nos achados?", "há contradição de lateralidade?", "falta na impressão algum achado relevante?", "há erro ortográfico em termo clínico?", "há contradição de negação ou gravidade?"
- **Saída**: `{"has_error": bool, "error_types": [...], "evidence": "...", "scores": {D2..D5}}`, validada com pydantic.
- **Decodificação**: temperatura 0, *thinking* desligado (Qwen3) e o mesmo prompt de sistema para todos. O Prometheus e o HuatuoGPT recebem a rubrica no template nativo de cada um.
- **Score contínuo para AUROC**: número de itens marcados, ou a probabilidade de "sim" quando a interface expõe logprobs.

### Etapa 4 — Análise (sem anotação humana)
O critério de validade é a **detecção de erros conhecidos**; não há "nota verdadeira" de qualidade.
1. **Detecção**: sensibilidade, especificidade, F1 e AUROC por modelo, com IC95% (Wilson para proporções e DeLong para AUROC), quebrados por tipo de erro e por modalidade. Também medimos a **localização**: se o trecho que o modelo aponta coincide com o erro injetado.
2. **Geral × médico (H2)**: McNemar pareado nos 3 pares; diferença de AUROC por DeLong; Bonferroni.
3. **Concordância entre modelos**: α de Krippendorff nas notas D2–D5 dos 300 originais e κ de Cohen par a par no `has_error`.
4. **Estabilidade (proxy de confiabilidade)**: rodar de novo 50 laudos com uma paráfrase do prompt (cf. Sorin et al., 2025) e medir κ de teste-reteste.
5. **Validade convergente**: correlação de Spearman entre as notas do LLM (D1/D4) e as métricas determinísticas.
6. **Exploratório: erros reais.** Laudos que receberam adendo (25.735 no detail) muitas vezes corrigem erros. Comparamos as notas do LLM em laudos com e sem adendo, num teste de grupos conhecidos (Mann-Whitney).
7. **Custo**: segundos por laudo (mediana) e memória por modelo.
8. **Referências de piso e teto**: um *baseline* por regras lexicais, sem LLM (`src/llmrr/baseline.py`), dá o piso a ser superado (AUROC 0,61). A auditoria automática das perturbações (`02b_audit_perturbations.py`) dá o teto de detectabilidade por tipo: lateralidade 0,95 e omissão 0,83 — nos demais o erro é visível por construção.
9. **Viés por tamanho**: AUROC por tercil do tamanho do laudo original.

### Limitações já previstas
- Sem padrão-ouro humano: o estudo mede a detecção de erros *sintéticos*, que podem ser mais fáceis que os reais (mitigado pela análise de adendos).
- Quantização Q4 pode degradar o desempenho.
- Modelos *gated* têm pesos abertos, mas não são open source no sentido da OSI.
- Os laudos são de um único hospital (BIDMC) e estão em inglês.
