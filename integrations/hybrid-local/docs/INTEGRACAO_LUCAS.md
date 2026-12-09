# Integração científica e documental dos dois trabalhos

## Escopo executado

Integração da metodologia, dos resultados agregados e da discussão, com
artigo SBC integrado. A apresentação Office não faz parte desta contribuição.
Não foi feito merge dos motores de inferência,
download de laudos do repositório, treinamento de pesos nem execução de um
novo experimento combinado. O adaptador `scripts/import_lucas_aggregates.py`
importa somente fatos e tabelas públicas, com revisão e hashes verificáveis.
A inferência local existente não foi modificada.

Fonte do colaborador: https://github.com/lucasedmundo11/LLM-Radiology-Report

Revisão consultada: `8b73e0cc18195738cb67566924a81a04e6383cd1`.
Licença declarada no GitHub: MIT. Não foi incorporado código de terceiros
ao motor de inferência. A redação integrada é uma síntese, com atribuição ao
trabalho de Lucas Edmundo Mello Silva.

## Como as partes se complementam

### Estratégia editorial atual: preservar o artigo original e acrescentar contexto

O artigo do Lucas é a base, não metade de um texto reescrito. A versão
`paper/integrado.tex` inclui diretamente as seções originais do checkout,
preservando título, introdução, referencial, metodologia, resultados, discussão,
conclusão, tabelas, figuras e declaração de IA. Os resumos conservam o texto
original com uma frase adicional em cada língua. Há apenas parágrafos de
ligação na introdução/conclusão, a declaração específica local e uma nova seção
`paper/caracterizacao_complementar.tex` antes da metodologia original.
Autoria e instituição da versão proposta continuam como placeholders.

A justificativa da adição é **entender a qualidade textual dos dados antes de
interpretar o desempenho dos avaliadores**. O original já contém métricas
determinísticas de estrutura/linguagem; a adição amplia essa leitura com
rubrica por nota, cobertura, abstenções e limites do comparador lexical.
Não refaz nem substitui a caracterização original ou o benchmark.

| Papel no artigo | Questão | Evidência e papel |
|---|---|---|
| Adição anterior aos testes: qualidade textual dos dados | Quais propriedades e lacunas de avaliação aparecem nos documentos reais? | Híbrido Qwen 1.5B + regras em 18.875 notas de 2.098 pacientes; critérios, classes, cobertura e falhas. Revisão humana de 100 pacientes preparada, sem anotações. O teste fictício local é evidência técnica separada. |
| Núcleo original preservado: capacidade dos LLMs | Como os avaliadores respondem a alterações conhecidas? | Sete LLMs em 300 originais + 300 cópias alteradas pareadas, com resultados reportados na revisão fixa. Não é o mesmo conjunto da adição. |

O benchmark **não valida diretamente os indicadores reais**.
Os sete LLMs não avaliaram o recorte de 18.875 notas, e a adição não foi uma
etapa de seleção dos documentos ou modelos daquele experimento.
Não houve fluxo experimental sequencial comum; a ordem é da argumentação
científica. O teste fictício é evidência separada sobre o próprio híbrido.
Desempenho discriminativo (AUROC, sensibilidade/especificidade) não é eficiência
computacional; tempos em hardwares/configurações diferentes não formam um
benchmark de eficiência.

Para rastrear a origem, os registros históricos abaixo mantêm os rótulos
**A = benchmark do Lucas** e **B = execução local**. Eles não representam a
ordem do artigo complementar, que insere a caracterização local antes dos testes.
Os motores e a persistência permanecem independentes: SQLite por nota no
módulo local, JSONL por item no projeto original.

## Três significados diferentes de dados

1. **Fictício:** texto criado sem paciente real; as variantes iniciais locais
   pertencem a essa categoria.
2. **Real com alteração artificial:** cópia privada de um original MIMIC
   em que se introduziu um erro; é o conjunto pareado do Lucas.
3. **Real sem alteração:** notas originais processadas na aplicação local.
   Não recebem rótulo de correto apenas por serem originais.

No braço A, cada original tem uma única cópia alterada. São 600 itens,
mas 300 laudos-base/pacientes, não 600 pacientes.
As alterações do Lucas incluem omissão, inserção, ortografia, lateralidade
e outros (negação ou gravidade). Não são exatamente as quatro variantes
dos testes fictícios locais.

O corpus inicial do Lucas contém dois milhões de notas para métricas
determinísticas; isso não significa dois milhões de avaliações LLM.
O arquivo local de 500 mil também não foi integralmente avaliado por LLM
no recorte congelado. Não somar dois milhões, 500 mil, 600 ou 18.875.
A sobreposição entre extratos/pacientes não foi verificada.

## Resultados integrados sem mistura de denominadores

### A — Reportados pelo colaborador, em 600 itens pareados

Sete modelos: Gemma3-4B, MedGemma-1.5-4B, Phi-3.5-mini,
MediPhi-Clinical, Qwen3-8B, HuatuoGPT-3-Grader-8B e Prometheus-7B-v2.
Ollama local, quantização Q4_K_M, temperatura zero e semente 42.

- Huatuo: AUROC 0,75; sensibilidade 0,61; especificidade 0,87.
- Baseline de regras do Lucas: AUROC 0,61.
- Ensemble de cinco modelos: AUROC 0,81, **pós-hoc e exploratório**.
- Phi: sensibilidade 0,84, mas especificidade 0,42.
- Em especificidade pelo menos 0,90, Huatuo tem sensibilidade 0,29,
  enquanto Gemma3 tem 0,44 e Qwen3 tem 0,41.
- Omissões são difíceis; Huatuo detecta 0,43 e Qwen3 0,05 nessa categoria.
- O controle de prompt mantém vantagem de Huatuo sobre Qwen3 naquele
  conjunto; isso é evidência localizada, não prova causal geral de que
  treinamento médico ou para rubrica sempre melhora o modelo.
- O estudo de adendos pareado (250 por grupo) não confirmou discriminação:
  p = 0,085; OR ajustado 1,37, p = 0,17. Adendo não é padrão-ouro de erro.

Esses resultados foram conferidos nas tabelas e documentação do commit
consultado. As predições individuais e os dados de execução não estão
versionados; não foi possível recalcular AUROC, ICs ou testes pareados.
O manifesto distingue explicitamente resultado **reportado** de resultado
recalculado. O ensemble não constitui confirmação independente.

### B — Executados localmente e preservados em snapshot

No teste fictício separado de 15 casos: Qwen2.5 1.5B + regras acertou
14/15 (uma abstenção), e 7B + regras 12/15. Sem regras: 3/15 e 9/15.
Não comparar essas proporções de acerto com a AUROC do braço A.

No recorte real de 18.875 notas e 2.098 pacientes: 12.326 boa, 6.429 ruim,
zero regular e 120 não classificáveis. Cobertura de classe 99,36%;
comparação lexical avaliável 11,10%. Dos sinalizados como ruins,
92,58% tiveram completude zero. Os números são os do snapshot
de 07/12/2026, não os do painel em andamento.

Não houve aplicação de Huatuo ou do ensemble a esse recorte.
Migrar o modelo seria um **novo experimento**, com nova pasta e novo teste,
não uma simples troca dentro do checkpoint existente.

## Pontos de verificação e limites da integração

- Tabela numérica principal: `paper/tabelas/p_deteccao.tex`.
  Foi priorizada para importação porque é a tabela do artigo. Há pequenas
  diferenças nos limites arredondados de alguns ICs entre ela e
  `docs/05-resultados.md`; o artigo integrado usa estimativas pontuais,
  sem fingir harmonização ou recálculo de intervalos.
- A soma das modalidades listadas em `tab1_descritivas.tex` difere do
  total declarado; essa decomposição não foi transcrita para o artigo
  integrado. Os responsáveis devem conferir a origem antes de publicá-la.
- O pareamento original/cópia exige preservar o laudo-base no bootstrap.
  O colaborador reporta análise por cluster; os intervalos não foram
  recalculados aqui.
- Os exemplos de smoke test que informaram o prompt do Lucas foram
  considerados na análise de sensibilidade reportada. Não chamar todo o
  conjunto de teste prospectivo intocado.
- Concordância entre LLMs ou estabilidade por paráfrase não é concordância
  com especialistas nem validação clínica.
- Licenças dos pesos variam. Gemma/MedGemma têm condições de acesso e uso;
  não declarar que todos os recursos são integralmente open source.
- A declaração de IA do Lucas informa Claude Code e exibição de trechos
  curtos de laudos durante depuração. A versão integrada preserva essa
  ressalva por atribuição, sem reproduzir os trechos ou presumir conformidade
  com a DUA. A frente local desta conversa manteve laudos e respostas
  individuais fora do chat. Governança deve ser revisada pelos responsáveis.

## Reprodução dos artefatos agregados

Execute a partir de `integrations/hybrid-local/`. Os caminhos
`paper/tabelas/` e `docs/05-resultados.md` citados como fontes acima pertencem
ao projeto do Lucas na raiz, não a este módulo.
O [README do módulo](../README.md) contém as instruções de isolamento,
testes e a proveniência do pacote público.

```bash
python scripts/import_lucas_aggregates.py \
  --output outputs/aggregate/integracao-lucas-20261209
python scripts/render_integrated_paper.py \
  --lucas outputs/aggregate/integracao-lucas-20261209/lucas-reported-results.json \
  --local outputs/aggregate/article-cutoff-20261207-v1/summary.json \
  --table paper/lucas_detection_table.tex \
  --figure outputs/aggregate/integracao-lucas-20261209/lucas-detection.png
cd paper
tectonic integrado.tex
```

O importador exige uma pasta nova. Para reproduzir outra importação,
use outro nome de diretório, sem sobrescrever o manifesto arquivado.
O artigo anterior `paper/main.tex` e seu PDF permanecem preservados;
a versão integrada é `paper/integrado.tex` e `paper/integrado.pdf`.
A revisão humana de 100 pacientes permanece pendente.
