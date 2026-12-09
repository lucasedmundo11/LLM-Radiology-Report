# Extração populacional local e retomável

Esta etapa tem um objetivo diferente da avaliação da qualidade do laudo:
**extrair menções documentadas e calcular frequências por paciente**.
Não atribui nota de saúde, não estabelece diagnóstico e não estima prevalência
clínica. Não substitui revisão especializada.

## Método efetivamente executado

A execução completa terminou com **500.000 notas e 51.030 pacientes**.
Entre as notas, 356.801 tiveram alguma correspondência com o vocabulário,
116.138 foram percorridas sem correspondência e 27.061 não tinham seções
reconhecidas e permaneceram não avaliadas. Pelo menos uma nota avaliável
estava disponível para 50.814 pacientes. Esses números são cobertura do
método, não distribuição de saúde.

O comando foi repetido após a conclusão: as exportações foram regeneradas,
sem repetir a extração. O banco e os CSVs foram conferidos por contagens e
integridade SQLite. Há uma cópia do notebook com agregados executados em
`outputs/private/radiology-population-v2/analysis-executed.ipynb`.

Regras locais reconhecem 18 categorias lexicais em `FINDINGS` e `IMPRESSION`,
ignorando indicação/história clínica como fonte de achados atuais:
effusion, pneumothorax, atelectasis, pulmonary_opacity, consolidation,
pulmonary_edema, cardiomegaly, pneumonia, pulmonary_nodule, emphysema,
fracture, hemorrhage, infarct, mass, lymphadenopathy, ascites, hydronephrosis
e obstruction.

Essas categorias são **candidatos textuais**. `effusion` inclui derrames sem
localização determinada; `mass`, `fracture`, `infarct` e outras categorias
não determinam localização nem etiologia. Uma opacidade não é automaticamente
pneumonia. O método não procura todos os diagnósticos possíveis.

Cada ocorrência recebe uma classificação heurística:

| Estado | Interpretação operacional |
|---|---|
| `affirmed` | Menção sem pistas reconhecidas de negação, história ou incerteza |
| `negated` | Pistas textuais de negação próximas |
| `uncertain` | Possibilidade, suspeita ou impossibilidade de excluir |
| `historical` | Pistas de história, cronicidade ou resolução |
| `ambiguous` | Condicional ou formulação não resolvida pelas regras |

`affirmed` não significa diagnóstico confirmado. Negação e temporalidade usam
janelas finitas e podem ser classificadas incorretamente. O método não foi
validado por radiologistas; inclusive palavras “chronic” ou “old” podem se
referir a achados ainda presentes. Os estados não representam evolução clínica.
Não há inferência LLM nesta execução completa.

## Arquivos gerados — todos privados

Em `outputs/private/radiology-population-v2/`:

- `results.sqlite`: resultados e checkpoint, fonte de verdade da execução.
- `notes.csv`: um registro por nota, com pseudônimos, estado de extração e
  ocorrências com evidências textuais literais.
- `findings.csv`: uma linha por combinação nota/categoria/estado, sem duplicar
  uma menção repetida entre achados e impressão.
- `patients.csv`: uma linha por paciente, número de notas e listas de categorias
  por estado. Marca categorias afirmadas e negadas em notas diferentes, sem
  tentar resolver se representam evolução, erro ou exames diferentes.
- `population_frequencies.csv`: contagens por categoria/estado, número de
  pacientes e fração com menção afirmada entre todos os pacientes processados.
- `summary.json`: totais, cobertura de seções, frequências, hashes e limitações.

Os identificadores são HMAC-SHA256 com chave aleatória por execução, guardada
no SQLite privado. Não são IDs originais e **não tornam os dados irrestritos**.
Evidências, pseudônimos, CSVs e banco continuam derivados MIMIC sujeitos ao DUA.
Não envie esses arquivos ao GitHub, Colab público ou serviços externos.

## Denominadores e ausência de menções

Uma pessoa é contada uma vez por categoria/estado, mesmo com vários exames.
A frequência usa todos os pacientes do subconjunto; também é informado o
denominador dos pacientes com pelo menos uma nota de seções avaliáveis.
Um paciente pode estar em vários estados da mesma categoria ao longo das
notas; as frequências dos estados não devem ser somadas como classes exclusivas.

`unassessed_sections` indica falta de cabeçalhos reconhecidos; nesses casos
nada é inferido. `no_vocabulary_match` indica que a nota foi percorrida mas
não houve correspondência com as 18 categorias. **Nenhum desses estados
significa pessoa saudável**.

A extração inicial de 500 mil notas pode selecionar períodos, pacientes ou
tipos de exame de forma não representativa. As frequências descrevem somente
esse subconjunto e sua documentação, não a saúde da população geral.

## Executar ou retomar

Na raiz do projeto, com Python 3.10+ (sem pacotes adicionais):

```bash
PYTHONPATH=src python3 -u -m laudos.population \
  --input /caminho/autorizado/radiology_primeiras_500000_notas.csv \
  --output outputs/private/radiology-population-v2 \
  --batch-size 1000 --authorized
```

O **mesmo comando** retoma a execução. Não mude entrada, código do extrator
ou diretório de saída. Se mudar a regra ou o arquivo, use um novo diretório:
misturar resultados de configurações diferentes é rejeitado por hashes.
Downloads `.crdownload` e arquivos comprimidos não são aceitos nesta etapa:
o checkpoint exige CSV UTF-8 não comprimido e íntegro.

Em cada transação são gravados resultados e offset do próximo registro
lógico CSV. Campos com múltiplas linhas são suportados. A leitura retorna
ao offset persistido, não precisa reprocessar os registros anteriores.
A verificação SHA-256 lê a entrada na retomada para detectar mudanças.

O commit acontece a cada 1000 notas. Em caso de interrupção, no máximo o lote
incompleto precisa ser reprocessado; os lotes confirmados são preservados.
SQLite usa WAL e `synchronous=FULL`. Há bloqueio para impedir dois escritores
no mesmo diretório. Arquivos CSV são exportados por substituição atômica,
e o resumo é gravado por último. Se uma exportação for interrompida, execute
o mesmo comando: ela é regenerada do banco, sem repetir a extração concluída.

`--stop-after 10000` permite uma pausa controlada após 10 mil registros totais.
Depois remova o argumento e rode o mesmo comando para continuar.
O resumo marca explicitamente `completed=false` enquanto não chega ao fim.

Não apagar `results.sqlite`, seus arquivos `-wal`/`-shm` durante uma execução,
nem a chave no banco. O arquivo `writer.lock` pode permanecer após o processo
terminar: o bloqueio é do sistema operacional e é liberado automaticamente.

## Notebook local

`notebooks/analise_populacao_local.ipynb` mostra o progresso do banco e as
frequências agregadas. Não exibe notas, evidências ou IDs. A célula de extração
fica desativada por padrão, evitando executar duas instâncias acidentalmente.
Este notebook é para ambiente local controlado, não para upload de dados MIMIC
ao Colab. O notebook anterior de qualidade textual permanece separado.

## Relação com o trabalho acadêmico

O artigo SBC existente trata de qualidade textual. Esta análise populacional
não valida a qualidade e não deve ser apresentada como se fosse a mesma
tarefa. Para adotar o novo objetivo no artigo, revise pergunta de pesquisa,
metodologia, referências e limitações. Um estudo LLM desta extração exigiria
um protocolo próprio, comparação com anotações humanas e inferência local.
