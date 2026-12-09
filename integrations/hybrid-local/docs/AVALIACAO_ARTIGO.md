# Avaliação do recorte congelado para o artigo

## O que já foi realizado

Em 07/12/2026, às 18:08:59 aproximadamente (UTC−3), foi congelada uma cópia
consistente do SQLite em andamento: **18.875 laudos de 2.098 pacientes**.
O corte foi administrativo, para iniciar a redação; não foi escolhido por
alcançar uma métrica de desempenho. A inferência continua em uma base separada.
O recorte é um prefixo consecutivo do arquivo recebido, não amostra aleatória
de todo MIMIC. O número de laudos não equivale ao número de pacientes.

- Resumo agregado: `outputs/aggregate/article-cutoff-20261207-v1/summary.json`.
- Base congelada e manifesto: `outputs/private/article-cutoff-20261207-v1/`.
- Formulários cegos: `outputs/private/article-review-20261207-v1/`.
- Predições privadas para comparação posterior:
  `outputs/private/article-cutoff-20261207-v1/predictions-private.json`.

O manifesto contém hashes de código, pesos, entrada e cópia congelada.
Os arquivos da inferência não foram editados. **Não substituir este recorte
por números vivos do painel durante a redação.** Atualizar o recorte exige
uma nova versão e regeneração de todas as tabelas.

## Desenho da revisão: 100 pacientes, uma nota por paciente

Sorteio uniforme de 100 pacientes distintos dentre os 2.098, com semente 42.
Para cada paciente sorteado, seleção uniforme de uma de suas notas do recorte.
Isso estima concordância textual de forma balanceada por paciente dentro
do recorte, não concordância de uma nota sorteada uniformemente entre as 18.875.
Não há cálculo de poder ou garantia de precisão para subclasses raras.
É uma amostra prática para auditoria exploratória, não validação clínica definitiva.

Dois revisores habilitados para a tarefa, individualmente autorizados para
MIMIC, devem anotar de forma independente. Sem especialistas, registrar
explicitamente o perfil e tratar o exercício como avaliação acadêmica textual;
não chamá-lo de validação clínica. Nunca colocar laudos reais em chat,
GitHub, apresentação pública ou serviços externos.

Os avaliadores recebem somente `review_items.jsonl` e seu próprio CSV de
qualidade. As pastas com predições e o manifesto não devem ser entregues
como material de revisão. Os casos têm identificadores neutros `case-NNN`;
uma pessoa não deve consultar o CSV da outra antes da primeira rodada.

Na tarefa de comparação, recebem `comparison_items.jsonl` e seu CSV específico.
O papel de referência médica versus reconstrução está identificado: portanto
há cegamento das notas automáticas, **não cegamento completo da origem dos textos**.
Não avaliar qualidade do laudo original e fidelidade da reconstrução como
se fossem a mesma tarefa.

## Rubrica humana independente

Usar o conteúdo, não apenas os cabeçalhos reconhecidos pelo parser.
Um laudo com formato não padronizado pode estar completo e claro.
Não exigir CID, prescrição, indicação ou identificadores desidentificados
como condição universal. Não julgar imagens que não foram fornecidas.

| Dimensão | 0 | 1 | 2 | `NA` |
|---|---|---|---|---|
| Completude textual | Conteúdo essencial ausente | Conteúdo essencial parcial | Achados e interpretação substantivos no texto | Informação insuficiente para julgar |
| Consistência | Contradição interna explícita | Relação ambígua | Sem contradição identificada | Não avaliável |
| Clareza | Significado indeterminável | Vago, mas parcialmente compreensível | Específico e compreensível | Não avaliável |
| Conclusão | Ausente ou contraditória | Parcial ou vaga | Resume adequadamente os achados descritos | Não avaliável |

No campo `quality`, usar `ruim` se algum critério é 0; `regular` se todos
são conhecidos, nenhum é 0 e algum é 1; `boa` se todos são 2;
`nao_avaliavel` se há `NA` sem limitação explícita suficiente para `ruim`.
Deixar vazio significa **ainda não anotado**, não “não avaliável”.
Não confundir ausência de um cabeçalho com ausência do conteúdo.

Em `notes`, registrar a justificativa e códigos de auditoria aplicáveis:
`formato_nao_padrao`, `conteudo_ausente`, `contradicao`, `linguagem_vaga`,
`informacao_insuficiente`. As notas/evidências continuam privadas.
Essa auditoria permite verificar se a elevada frequência de sinalizações
estruturais corresponde a limitações reais ou à formatação.

Para `agreement`, usar `concordante`, `parcialmente_concordante`,
`discordante` ou `nao_avaliavel`, conforme equivalência textual e presença
de omissões, qualificadores relevantes ou contradições. Não é pergunta
de “qual diagnóstico está clinicamente correto”.
Em `supported_by_findings`, usar `sim`, `parcial`, `nao` ou `nao_avaliavel`
e justificar em `notes`. Este campo é qualitativo; não entra automaticamente
na métrica de classificação.

## Duas etapas: concordância e referência adjudicada

1. **Antes de discutir casos:** calcular concordância bruta e kappa de Cohen
   entre os dois CSVs. Kappa é nominal e inclui a categoria não avaliável.
   Divulgar a distribuição dos rótulos, a quantidade de pares e os desacordos.
   Se ambos só usam uma categoria, kappa pode ser indefinido.
2. **Depois:** discutir desacordos com adjudicação humana e preencher
   `adjudicated_reference.csv`, inicialmente vazio. Casos consensuais também
   devem ser transcritos pela pessoa responsável. Não gerar consenso por LLM,
   não converter conflito em uma categoria automaticamente e não usar
   predição do modelo para decidir o rótulo de referência.

Comandos na pasta do projeto:

```bash
python scripts/score_human_review.py \
  --reviewer-a outputs/private/article-review-20261207-v1/reviewer_a.csv \
  --reviewer-b outputs/private/article-review-20261207-v1/reviewer_b.csv \
  --output outputs/private/article-review-20261207-v1/interrater-quality.json

python scripts/score_human_review.py \
  --reviewer-a outputs/private/article-review-20261207-v1/comparison_reviewer_a.csv \
  --reviewer-b outputs/private/article-review-20261207-v1/comparison_reviewer_b.csv \
  --field agreement \
  --output outputs/private/article-review-20261207-v1/interrater-comparison.json

python scripts/evaluate_human_reference.py \
  --reference outputs/private/article-review-20261207-v1/adjudicated_reference.csv \
  --predictions outputs/private/article-cutoff-20261207-v1/predictions-private.json \
  --field quality \
  --output outputs/private/article-review-20261207-v1/model-vs-reference-quality.json
```

Repetir o último comando com `--field agreement` e outra saída para a comparação.
Formulários vazios retornam `pending`, sem acurácia ou kappa inventados.
O estado `complete` indica preenchimento, não certificação da qualidade da revisão.

O comparador com referência apresenta matriz de confusão (incluindo abstenção
do modelo), cobertura, proporção de acertos e F1 por classe. Abstenção do
modelo conta como não acerto nos casos avaliáveis pela referência.
Casos não avaliáveis pelos humanos são contabilizados separadamente.
Macro-F1 é a média das classes com suporte na referência ou predição;
classes ausentes não viram um F1 perfeito. Relatar quais classes estão presentes.
Não omitir a cobertura, os denominadores nem o estado de anotação.
Não usar o desempenho desses 100 casos para ajustar o modelo e depois
reportá-los como teste independente. Uma versão ajustada exige novo teste.

## Interpretação para o artigo

Já é possível discutir viabilidade local, custo computacional, abstenções,
proveniência das notas e falhas do parser/comparador. As distribuições
automáticas não são taxas de erros médicos nem prevalência de doença.
Sem a revisão humana, **não reportar sensibilidade, especificidade,
acurácia ou Macro-F1 clínicos em MIMIC**.

Os resultados sintéticos são um teste de software com rótulos artificiais.
Eles permanecem separados da série real e da revisão de 100 pacientes.
Mais notas processadas não resolvem viés de seleção, regras inadequadas
ou ausência de referência humana.
