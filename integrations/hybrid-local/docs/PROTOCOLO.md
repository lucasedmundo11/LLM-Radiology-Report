# Protocolo experimental

Este documento descreve o **caminho inicial**. O método híbrido e a revisão
do recorte real congelado estão em `AVALIACAO_HIBRIDA.md` e
`AVALIACAO_ARTIGO.md`. O segundo documento é o protocolo vigente para
a revisão humana; não misturar a escala binária inicial com as três classes.

## Pergunta e escopo

LLMs de pesos abertos conseguem reconhecer alterações textuais controladas
em laudos radiológicos melhor que regras estruturais simples?
O experimento não responde se um laudo descreve corretamente a imagem, se o
paciente tem determinada doença ou se um documento atende a exigências legais.

Escolhemos radiologia porque o MIMIC-IV-Note descreve uma organização típica
em indicação, comparação, achados e impressão. Comparação e técnica nem sempre
são obrigatórias. Ausência de CID, prescrição, limitações funcionais ou nome
completo não constitui defeito universal de laudos radiológicos.

## Rubrica

| Dimensão | 0 | 1 | 2 |
|---|---|---|---|
| Completude | Achados ou impressão ausentes | Indicação ausente ou conteúdo parcial | Indicação, achados e impressão substantivos |
| Consistência interna | Contradição explícita entre achados e impressão | Relação ambígua | Sem contradição textual identificada |
| Clareza | Significado indeterminável | Linguagem vaga | Linguagem específica e compreensível |
| Conclusão | Ausente ou contraditória | Parcial ou vaga | Resume os achados explícitos |

`null` significa não avaliável, nunca “aprovado”. Toda nota abaixo de 2 precisa
de uma explicação com evidência literal. Ausência de seção exige citar texto
próximo; esse trecho não prova a ausência sozinho, que depende do contexto.
A verificação de substring impede citações inventadas, mas não assegura
correção da explicação. A rubrica é operacional e **não validada clinicamente**.

A qualidade é a média das dimensões avaliáveis, em [0, 2]. Se nenhuma for
avaliável, a nota é nula. A classificação marca alteração quando a nota é
estritamente menor que 1,5, limiar fixado antes do conjunto de teste.
O baseline abstém-se na consistência; médias entre métodos têm denominadores
diferentes e não devem ser comparadas como escalas clínicas calibradas.

## Conjunto sintético e divisão

24 grupos combinam três achados, dois lados e quatro extensões. Cada grupo
possui um texto original e quatro variantes:

1. Retirada da impressão.
2. Troca de lateralidade apenas na impressão.
3. Negação do achado apenas na impressão.
4. Substituição da impressão por linguagem vaga.

Todos os textos foram criados para testar software; não foram copiados do
MIMIC, não representam pacientes reais e não foram aprovados por radiologistas.
O rótulo 1 identifica **edição controlada**, não “laudo clinicamente ruim”.
O rótulo 0 identifica texto de referência fictício, não padrão-ouro médico.
A técnica é idêntica e o estilo repetitivo: validade externa é muito limitada.

Usa-se SHA-256 com semente 42 por grupo: aproximadamente 30% desenvolvimento
e 70% teste. Os números exatos ficam nos artefatos. Nunca divida variantes do
mesmo original entre desenvolvimento e teste. Em MIMIC, a chave é `subject_id`.
Antes de ajustar o prompt, use só desenvolvimento; não otimize no teste.

Com os 24 grupos e a semente 42, a divisão executada resultou em 3 grupos de
desenvolvimento (15 textos) e 21 de teste (105 textos). Essa diferença da
proporção alvo é relevante: desenvolvimento tão pequeno limita ajustes.

## Modelos

Qwen2.5-0.5B-Instruct e Qwen2.5-1.5B-Instruct têm pesos licenciados em Apache 2.0
nas respectivas model cards. São modelos gerais, não médicos. O pipeline usa
o mesmo prompt, greedy decoding, máximo de 512 tokens de resposta, contexto
de entrada de 2048 tokens e nenhuma API de inferência.

O código executa sequencialmente os modelos e mantém as falhas visíveis.
Não é implementado fine-tuning, RAG, GREEN ou RadGraph; os dois últimos são
referências conceituais para consistência e avaliação baseada em erro.
GREEN exige comparação com referência e não equivale a esta rubrica sem
referência. As fontes de treinamento não são integralmente abertas/verificadas:
“pesos abertos” é uma descrição mais precisa que “IA totalmente aberta”.

## Métricas e validade

- AUROC: separação entre texto original e edições, usando `2 - qualidade`.
- Macro-F1: média do F1 de cada classe; adequado ao desbalanceamento 1:4.
- Ranking pareado: fração de alterações com nota estritamente inferior ao
  original; empate conta como não detecção.
- Médias, Q1, mediana e Q3: distribuição de qualidade e latência.
- Taxa de JSON válido, cobertura de notas e cobertura de pares: visibilidade
  de erros de saída, abstenções e exclusões por contexto.
- Bootstrap de AUROC por grupo, 1000 réplicas: não trate variantes como
  observações independentes. Com templates idênticos, o intervalo pode ser
  degenerado; não demonstra precisão em uma população de pacientes.

Latência é medida em torno de `generate` (ou das regras), não inclui download,
carregamento dos pesos nem tokenização. Registre hardware antes de comparar.
Para AUROC e Macro-F1 são exigidas as duas classes; caso contrário, resultado
nulo. Métricas condicionadas aos casos pontuados podem apresentar viés de
seleção. Um modelo com baixa cobertura não deve parecer superior por excluir
os casos difíceis.

## Extensão com anotação humana — ainda não executada

Depois de acesso legítimo ao MIMIC, selecionar amostra por paciente e tipo de
exame, criar instruções para dois avaliadores habilitados, cegar o método,
anotar dimensões e adequação textual independentemente, adjudicar desacordos.
O caminho atual usa boa/regular/ruim e não avaliável, em CSVs independentes.
O cálculo de concordância bruta e kappa nominal está implementado em
`scripts/score_human_review.py`; concordância ordinal ponderada não foi
implementada. Não usar “qualidade clínica” como nome
do alvo sem definir a referência e a tarefa clínica.

Os dados MIMIC sem rótulos servem apenas a estatísticas exploratórias. Não
atribuir rótulo de bom laudo a todo documento original da base.

## Piloto autorizado realizado

Uma amostra de 200 textos da extração anexada de radiologia foi analisada
localmente por regras estruturais. A extração das primeiras 500 mil notas
não é uma amostra aleatória de toda a base; o reservoir é aleatório apenas
dentro dessa extração. Média de nota 1,665; 75/200 textos acionaram o limiar.
Esses números não estimam qualidade clínica. Conteúdo e identificadores
permanecem privados; a entrega inclui somente estatísticas agregadas.

O gzip radiológico recebido apresentou corrupção na descompressão e um
registro incompleto. Não se ignorou esse problema para produzir resultados.
O sampler rejeita campos faltantes/excedentes e downloads `.crdownload`,
e registra quantos registros elegíveis foram lidos no arquivo alternativo.
