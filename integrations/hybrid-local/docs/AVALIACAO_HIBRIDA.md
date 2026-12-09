# Avaliador híbrido e validação independente

## Mudanças aplicadas

O novo caminho é `laudos.hybrid_cli`, separado dos experimentos antigos.
Não modifica as 500 mil notas já processadas pelas regras populacionais nem
reescreve os pilotos anteriores.

1. **Critérios separados:** completude, consistência, clareza e conclusão.
   Cada critério tem nota 0/1/2 ou nula. A saída do modelo é estruturada por
   critério e depois validada.
2. **Regras + LLM:** regras verificam presença de seções e conflitos explícitos
   de lado/negação para conceitos e anatomia comparáveis. O LLM examina o texto
   e ambiguidades. Ambos têm sua origem registrada em `criterion_sources`.
3. **Evidências:** cada nota abaixo de 2 precisa de um trecho literal do laudo.
   Evidência inventada ou esquema inválido é rejeitado. Há no máximo uma
   tentativa adicional, registrada; não se “conserta” silenciosamente a nota.
4. **Modelo maior:** Qwen2.5-7B-Instruct em GGUF Q4_K_M, executado localmente por
   llama.cpp. A comparação usa também Qwen2.5-1.5B na mesma quantização.
5. **Teste separado:** desenvolvimento e teste têm grupos fictícios distintos.
   O teste é congelado por hash, com checkpoints próprios; seus resultados
   não devem ser usados para ajustar o prompt.
6. **Comparação independente:** a reconstrução recebe apenas os achados.
   A comparação não usa o mesmo LLM como juiz: aplica regras lexicais de
   conceito, anatomia, lado e negação. Casos fora do vocabulário são não avaliáveis.
7. **Revisão humana preparada:** dois formulários cegos de qualidade e dois de
   comparação, com cálculo de kappa e sinalização de desacordos. Nenhuma
   anotação humana foi inventada ou considerada concluída.

## Como as classes são calculadas

- **Ruim:** pelo menos um critério tem nota 0, incluindo limitação explícita
  identificada por regra.
- **Regular:** nenhum critério é 0 ou nulo, mas pelo menos um é 1.
- **Boa:** os quatro critérios são 2.
- **Não classificável:** critérios insuficientes/nulos, sem um defeito
  explícito que permita “ruim”. Não é convertido automaticamente em “boa”.

Completude estrutural usa presença de achados e impressão; não garante que
todos os achados clinicamente relevantes foram descritos. Seções opcionais,
CID, prescrição e identificadores removidos não são exigidos.
Duplicações de seções e formatos não reconhecidos limitam as regras.

Uma classe “ruim” derivada de regra pode existir mesmo quando a resposta do
modelo falha. O `quality_status` mantém a falha e os critérios mostram a
origem; isso não é contado como uma saída de LLM válida.

## Comparação com a impressão médica

O modelo gera uma impressão somente de `FINDINGS`. Depois são comparados:
conceitos reconhecidos, qualificadores anatômicos, lado, negação e incerteza.
Conflitos explícitos produzem `discordante`; assinaturas lexicais idênticas
podem produzir `concordante`; conteúdo não coberto produz `nao_avaliavel`.

Isso é **concordância textual limitada**, não equivalência semântica completa.
Um texto pode usar sinônimos fora do vocabulário, omitir detalhes de severidade
ou ter importância clínica diferente sem a regra reconhecer. As regras
também podem errar o escopo da negação. Toda comparação continua marcada
para revisão humana; não representa acurácia diagnóstica.

## Pesos abertos e execução local

Model cards oficiais, ambas Apache 2.0:

- https://huggingface.co/Qwen/Qwen2.5-7B-Instruct-GGUF
- https://huggingface.co/Qwen/Qwen2.5-1.5B-Instruct-GGUF

Revisões baixadas:

- 7B: `bb5d59e06d9551d752d08b292a50eb208b07ab1f`.
- 1.5B: `91cad51170dc346986eccefdc2dd33a9da36ead9`.

Os hashes efetivos dos arquivos GGUF entram na configuração de cada execução.
Os dois arquivos do 7B devem ficar juntos; indique o primeiro split.
A licença MIT do projeto não substitui Apache 2.0 dos pesos.

Instalação opcional do backend:

```bash
python -m pip install -e '.[quantized]'
```

Em macOS, se necessário compilar com Metal:

```bash
CMAKE_ARGS="-DGGML_METAL=ON" python -m pip install -e '.[quantized]'
```

Não usa o backend MPS/float16 do PyTorch que falhou no piloto anterior.
O llama.cpp usa seu próprio backend nativo. Peso maior não é garantia de
melhor desempenho; a decisão é feita a partir dos resultados medidos.
O carregamento é local, sem APIs de inferência ou servidores públicos.

## Piloto real com checkpoints

Usar CSV legítimo em ambiente local controlado:

```bash
PYTHONPATH=src python -u -m laudos.hybrid_cli \
  --input data/private/hybrid-pilot.csv \
  --weights /caminho/local/qwen2.5-7b-instruct-q4_k_m-00001-of-00002.gguf \
  --output outputs/private/hybrid-qwen7-pilot \
  --stop-after 10 --authorized
```

Para CPU use `--gpu-layers 0`. O padrão `-1` solicita offload nativo disponível.
O orçamento é 3072 tokens de entrada e 512 de revisão estruturada.
Não há truncamento silencioso.

Cada nota concluída é confirmada em SQLite. Reexecutar o mesmo comando retoma
do offset; se concluído, só regenera exportações. Alterar entrada, pesos,
código ou configuração exige outra pasta. A escolha de executar toda a base
deve considerar tempo, cobertura e erros observados no piloto.

`evaluations.csv` inclui classe, critérios, origem das notas, impressão
reconstruída, comparação e estados de falha. Esses arquivos são derivados
restritos de MIMIC e não podem ser publicados como dados abertos.

### Pilotos reais executados

Foram selecionados dez pacientes distintos da amostra reservoir de 200 notas,
com uma nota por paciente. Os dois modelos avaliaram o mesmo subconjunto:

| Modelo | Boa | Regular | Ruim | Não classificável | Tempo médio por nota |
| --- | --- | --- | --- | --- | --- |
| Qwen 1.5B + regras | 6 | 0 | 3 | 1 | 3,94 s |
| Qwen 7B + regras | 7 | 0 | 3 | 0 | 13,16 s |

As três sinalizações “ruim” não comprovam erros médicos: ausência de seções
reconhecidas também pode acioná-las. São julgamentos automáticos sem referência
humana. Nos seis casos com seções suficientes para comparar, o comparador
retornou, com 1.5B, um concordante, dois parcialmente concordantes e três não
avaliáveis; com 7B, um concordante e cinco não avaliáveis. Outros quatro casos
não tiveram comparação por ausência/ambiguidade de achados ou impressão.
Nenhum desses resultados mede acurácia diagnóstica.

Os dois pilotos chegaram ao fim do CSV de dez notas. A reexecução confirmou
dez registros preservados, sem nova inferência. As 500 mil notas não foram
avaliadas pelos novos LLMs; a análise populacional anterior continua separada.

## Benchmark e interpretação

`data/synthetic/independent/development.jsonl`: 10 textos, dois grupos.
`data/synthetic/independent/test.jsonl`: 15 textos, três grupos.
Todos são fictícios. Os rótulos refletem alterações controladas, não avaliação
por radiologistas. Casos repetem templates e o tamanho é muito pequeno.

O benchmark compara classes finais e classes do modelo sem regras, informa
cobertura, acertos sobre **todos os casos** (falha não é acerto), Macro-F1
condicionado aos casos classificados, saídas válidas e latência.
Isso não mede sensibilidade/especificidade clínica nem garante validade externa.

### Resultados executados

| Modelo GGUF Q4_K_M | Acertos híbridos / 15 | Cobertura híbrida | Macro-F1 nos classificados | Acertos sem regras / 15 | Tempo médio por texto |
| --- | --- | --- | --- | --- | --- |
| Qwen 1.5B | 14 (93,33%) | 93,33% | 1,000 | 3 (20,00%) | 2,85 s |
| Qwen 7B | 12 (80,00%) | 100,00% | 0,619 | 9 (60,00%) | 14,28 s |

O modelo menor teve uma saída inválida e um caso não classificável; isso
permanece no denominador de 15. O Macro-F1 1,000 cobre apenas os 14 classificados,
não significa ausência de falhas. O maior teve 15 saídas válidas, mas errou as
três alterações de linguagem vaga. Ambos os híbridos acertaram os originais
e as alterações de lado, negação e ausência de impressão.
Os ganhos sobre o modelo isolado mostram a contribuição das regras.
Não há evidência suficiente para escolher um vencedor clínico; este teste
tem apenas três grupos artificiais. Nenhum ajuste foi feito a partir desses
resultados para melhorar o desempenho no mesmo teste.

```bash
python scripts/benchmark_hybrid.py \
  --weights /caminho/local/modelo-q4_k_m.gguf \
  --model-id Qwen2.5-1.5B-Instruct-GGUF \
  --output outputs/synthetic/hybrid-15-heldout
```

Não sobrescreva um experimento antigo com novas regras/prompts. Os hashes
rejeitam mistura de versões. Um teste que foi usado para selecionar regras
deixa de ser um teste independente e precisa ser substituído.

## Revisão humana — pendente

```bash
python scripts/prepare_human_review.py \
  --input data/synthetic/independent/test.jsonl \
  --predictions outputs/synthetic/hybrid-7b-heldout/predictions.json \
  --output outputs/review/synthetic-heldout
python scripts/score_human_review.py \
  --reviewer-a outputs/review/synthetic-heldout/reviewer_a.csv \
  --reviewer-b outputs/review/synthetic-heldout/reviewer_b.csv \
  --output outputs/review/synthetic-heldout/quality-agreement.json
```

Para os formulários de comparação, usar `--field agreement`.
Os avaliadores recebem texto/evidências para sua tarefa, mas não notas do
modelo nem rótulos esperados do experimento. A conclusão gerada é exibida
somente quando necessária para revisão da comparação.
Cada pessoa anota independentemente; desacordos exigem adjudicação humana.
Formulários vazios produzem `pending` e kappa nulo, nunca “validação concluída”.

Para MIMIC, os formulários também precisam ficar privados e ser compartilhados
somente com pessoas individualmente autorizadas. Revisão dos exemplos sintéticos
não substitui revisão clínica de uma amostra real.
Foram preparados dez casos reais em `outputs/private/human-review-real/`,
usando as reconstruções do piloto 7B. Qualidade e comparação têm dois
formulários independentes; ambas continuam com zero anotações pareadas.

## Limites que permanecem

Ainda não há validação por profissionais, comparação com imagens, diagnóstico
independente, certificação jurídica ou estimativa de saúde da população.
Não interpretar desempenho alto em 15 textos artificiais como autorização
para uso clínico ou execução massiva sem auditoria.
