# Avaliando a qualidade de laudos radiológicos com LLMs de pesos abertos

## Uso neste repositório

Esta contribuição fica isolada em `integrations/hybrid-local/`. Todos os
comandos e caminhos abaixo partem desta pasta, não da raiz do repositório.
Use um ambiente virtual próprio; o pacote `laudos` não substitui `llmrr`.
O [README principal](../../README.md) descreve o motor original do Lucas;
o [desenho integrado](docs/INTEGRACAO_LUCAS.md) explica a relação entre os braços.

```bash
cd integrations/hybrid-local
PYTHONPATH=src python3 -m unittest discover -s tests -v
cd paper
tectonic integrado.tex
```

O pacote público inclui apenas os dados fictícios em `data/synthetic/` e
os dois recortes agregados em `outputs/aggregate/`. Resultados por item,
checkpoints, pesos e artefatos históricos não listados aqui não são distribuídos.
Os notebooks estão sem saídas e não devem ser executados com dados restritos
em serviços externos. Nenhuma nova inferência foi feita nesta integração.

**Projeto de pesquisa, não ferramenta de diagnóstico.** Avalia propriedades do
texto; não verifica a imagem, o prontuário, a prescrição nem a correção clínica.
O artigo é uma versão preliminar: baseline e comparação híbrida Qwen foram
executados; validação humana permanece pendente.
Depois da confirmação de autorização individual, foram processados localmente
uma amostra estrutural de 200 laudos e um recorte híbrido congelado de
18.875 laudos, de 2.098 pacientes. Apenas estatísticas agregadas entram no
artigo; notas e respostas permanecem privadas.
Nenhum dado foi baixado do Drive.

## Entregas

**Artigo do Lucas com adição complementar:** `paper/integrado.pdf` e
`paper/integrado.tex` mantêm o título e reutilizam as seções originais,
incluindo metodologia, resultados e conclusão, sem reescrevê-las.
A contribuição local entra em uma seção de caracterização da qualidade textual
dos dados antes dos testes dos LLMs, com pequenas adições de ligação e aos
resumos. O objetivo é contextualizar estrutura e cobertura dos indicadores,
não transformar o recorte local na entrada ou validação do benchmark.
Os sete LLMs não avaliaram esse recorte. Não se somam amostras nem se confundem
AUROC, cobertura e eficiência computacional. O artigo local anterior permanece
em `paper/main.pdf`. A integração científica/documental está descrita em
`docs/INTEGRACAO_LUCAS.md`; não foi feita nova inferência combinada nem merge
dos motores. O adaptador `scripts/import_lucas_aggregates.py` registra a revisão,
as fontes e seus hashes, sem baixar notas ou predições individuais.
Resultados do Lucas são reportados, não recalculados nesta frente.
Autoria e instituição do artigo integrado ainda precisam de confirmação.
As condições dos pesos e a declaração de uso de IA diferem entre os braços;
não estender as declarações de privacidade da frente local à do colaborador.

**Artigo e avaliação do recorte:** `paper/main.pdf` incorpora as distribuições
dos 18.875 laudos congelados, a comparação sintética e a discussão de limites.
`outputs/aggregate/article-cutoff-20261207-v1/summary.json` é a fonte fixa
das tabelas, separada do painel ao vivo. Foram sorteados 100 pacientes
distintos para revisão cega; as anotações continuam pendentes.
Veja `docs/AVALIACAO_ARTIGO.md` para rubrica, formulários privados,
concordância entre revisores, adjudicação e comparação com referência humana.

**Monitor ao vivo:** `monitor/server.py` oferece painel local, somente leitura,
com progresso, ritmo observado, estimativas e cobertura. Não acessa textos ou
IDs, não modifica o avaliador e não usa recursos de GPU.
Veja `docs/MONITORAMENTO.md`.

**Avaliador melhorado:** `notebooks/avaliador_hibrido_local.ipynb` mostra os
resultados por critérios, o teste separado entre Qwen 7B/1.5B quantizados e o
estado da revisão humana. A execução é `python -m laudos.hybrid_cli`.
Veja `docs/AVALIACAO_HIBRIDA.md`. Os pilotos antigos são preservados; nenhuma
validação profissional foi simulada.
A cópia histórica executada não integra este pacote público; o notebook
distribuído está sem saídas.

No teste separado de **15 textos fictícios**, Qwen 1.5B + regras acertou
**14/15** (um caso não classificável); Qwen 7B + regras acertou **12/15**.
Sem regras, os modelos acertaram 3/15 e 9/15, respectivamente. O ganho não
deve ser atribuído apenas ao LLM, e o modelo maior não foi melhor nessa tarefa.
Os resultados não são acurácia clínica nem estimativa de desempenho em MIMIC.
Dois pilotos locais usam os mesmos dez laudos de dez pacientes distintos.
Formulários cegos foram preparados; ainda não há avaliação por profissionais.

**Agentes LLM experimentais anteriores:** `src/laudos/llm_analysis.py` classifica qualidade
em boa/regular/ruim e reconstrói uma impressão sem ver a impressão médica,
comparando as duas posteriormente. Checkpoint por nota e saídas privadas.
Veja `docs/AGENTES_LLM.md` e `notebooks/agentes_llm_local.ipynb`.
O modelo ainda falha em testes sintéticos; isso não é validação diagnóstica.

**Nova etapa solicitada: análise populacional retomável.** Execute
`src/laudos/population.py` ou abra
`notebooks/analise_populacao_local.ipynb`. Ela extrai 18 categorias de menções
documentadas, salva SQLite/CSV e agrega por paciente. É uma análise por regras,
não LLM, e não mede “saúde média”. Instruções e limitações estão em
`docs/POPULACAO.md`; todos os resultados dessa etapa ficam privados.

- `notebooks/qualidade_laudos_colab.ipynb`: instalação, dados, baseline, Qwen,
  métricas, gráficos e tabela LaTeX. Upload do pacote, sem depender de GitHub.
- `src/laudos/`: pipeline com rubrica, validação JSON, evidências literais,
  execução local e registro de falhas e abstenções.
- `data/synthetic/reports.jsonl`: 120 exemplos inteiramente fictícios, em inglês,
  de 24 grupos originais com quatro alterações controladas.
- `outputs/synthetic/baseline-test/`: caminho histórico dos resultados locais,
  não distribuídos; para novos testes use uma pasta nova em `outputs/local/`.
- A análise estrutural exploratória de 200 textos é histórica; seu artefato
  não integra este pacote público.
- `paper/main.tex`, `references.bib`, `main.pdf`: artigo no modelo oficial SBC.
- `docs/`: protocolo, rubrica, segurança dos dados e roteiro de apresentação.

## Execução sem GPU e sem dependências

Python 3.10 ou superior:

```bash
python -m venv .venv
source .venv/bin/activate
python -m pip install -e .
python -m unittest discover -s tests -v
laudos synthetic
laudos run --model baseline --split test --output outputs/local/baseline-test
```

Cada execução exige um diretório de saída novo. Assim, resultados antigos não
são substituídos por uma configuração diferente.

## Colab

1. Descompacte o pacote e envie `notebooks/qualidade_laudos_colab.ipynb` ao Colab.
2. Ative uma GPU em **Ambiente de execução > Alterar tipo de ambiente de execução**.
3. Execute as células. Na primeira, envie o ZIP original quando solicitado.
4. O notebook usa apenas os exemplos sintéticos e executa os dois Qwen,
   sequencialmente. Começa com **dois grupos de teste (10 textos)** para verificar
   a integração; altere `LIMIT_GROUPS = 0` para o experimento completo.
5. Baixe os resultados e a tabela gerada. Não confunda o ensaio de 10 textos
   com o experimento completo do artigo.

**O Colab é uma plataforma proprietária opcional e não foi validado nesta
integração, assim como o caminho vLLM do projeto original.** As licenças dos
pesos variam e devem ser verificadas separadamente. Há um caminho local em
Python/Jupyter sem serviços de IA comerciais. Não há garantia de GPU gratuita,
tempo de execução ou exatidão dos modelos.

## Comparação de modelos local

Python 3.11 ou 3.12 é recomendado para a compatibilidade das dependências:

```bash
python -m pip install -e '.[llm,analysis]'
laudos run --model Qwen/Qwen2.5-0.5B-Instruct --split test \
  --output outputs/local/qwen-05-test
laudos run --model Qwen/Qwen2.5-1.5B-Instruct --split test \
  --output outputs/local/qwen-15-test
python scripts/plot_results.py outputs/synthetic/baseline-test \
  outputs/local/qwen-05-test outputs/local/qwen-15-test
python scripts/paper_table.py outputs/synthetic/baseline-test \
  outputs/local/qwen-05-test outputs/local/qwen-15-test
```

Não execute os dois modelos simultaneamente numa GPU pequena. Em CPU a
inferência pode ser lenta. Os pesos são baixados do Hugging Face na primeira
execução, mas **os textos não são enviados para APIs**. `trust_remote_code=False`.
Nesse caminho original não há quantização nem treinamento; a comparação isola o tamanho de dois
modelos da mesma família, não o efeito de especialização médica.
O caminho híbrido usa GGUF Q4_K_M e llama.cpp, descritos em
`docs/AVALIACAO_HIBRIDA.md`.

## Reprodutibilidade e leitura dos resultados

`config.json` registra versão das bibliotecas, hardware, hash do arquivo de
entrada, hash do prompt, semente, divisão, configuração e revisão dos pesos.
Para repetir, informe `--revision HASH_REGISTRADO`; arquive o ambiente com
`python -m pip freeze > outputs/local/requirements-executed.txt`.
Greedy decoding reduz variação, mas não garante igualdade bit a bit entre GPUs.

JSON inválido, evidência inventada e textos que excedem o contexto não recebem
uma nota inventada. Seus estados entram na taxa de validade e na cobertura.
As métricas do caminho original usam apenas casos pontuados: examine também
os denominadores, a cobertura por variante e o balanceamento de classes.
O benchmark híbrido informa acertos sobre todos os casos (falhas não são acertos)
e Macro-F1 condicionado aos classificados. Ele permite uma nova tentativa
registrada para saída inválida, sem reparação silenciosa nem truncamento.

## MIMIC: código aberto não significa dados irrestritos

**Arquivos recebidos:** o gzip `radiology.csv.gz` apresentou corrupção de
descompressão e um registro sem `text` depois de 2.114.870 registros completos.
Não foi aceito para amostragem. Usou-se a extração
`radiology_primeiras_500000_notas.csv`, que pôde ser lida integralmente
pelo amostrador. A amostra de 200 textos vem desse subconjunto inicial, não
de toda a base MIMIC. `.crdownload` é rejeitado. Os arquivos `*_detail` têm
atributos auxiliares, não substituem a coluna `text` das notas.

O MIMIC-IV-Note 2.2 exige credenciamento individual, treinamento e DUA.
O acesso de um colega/professor ou um link do Drive **não concede autorização**.
Não envie laudos reais para este chat, GitHub, notebook público ou serviços
externos. O notebook fornecido **não oferece upload de MIMIC para Colab**.
Use ambiente local controlado e pesos previamente baixados; consulte
`docs/DATA_GOVERNANCE.md`.

Depois de cumprir os requisitos, para um CSV obtido legitimamente:

```bash
laudos sample-mimic --input /caminho/autorizado/radiology.csv.gz \
  --output data/private/reports.jsonl --count 100 --authorized
laudos run --input data/private/reports.jsonl --model baseline \
  --output outputs/private/baseline --authorized
laudos run --input data/private/reports.jsonl \
  --model Qwen/Qwen2.5-1.5B-Instruct --offline --authorized \
  --output outputs/private/qwen
```

O marcador `--authorized` é uma declaração do pesquisador, não verifica
credenciamento. `.gitignore` e a exigência de `private/` são proteções auxiliares,
não controles de acesso. Sem anotações humanas, MIMIC recebe `label=null`:
AUROC e Macro-F1 não são calculados. Notas, IDs, evidências e respostas derivadas
continuam restritos, mesmo após anonimização. Nunca publique esses arquivos.

## Artigo e apresentação

O estilo SBC foi obtido do [pacote oficial](https://www.sbc.org.br/wp-content/uploads/2024/07/modelosparapublicaodeartigos.zip).
Em uma distribuição TeX com português instalado:

```bash
cd paper
pdflatex main.tex
bibtex main
pdflatex main.tex
pdflatex main.tex
```

Ou `tectonic main.tex`. O README de `paper/` explica a procedência dos arquivos.
Preencha autores/instituição e revise o texto. Preserve os resultados medidos
e não declare aprovação ética ou revisão clínica que não tenham ocorrido.
`docs/APRESENTACAO.md` contém o roteiro presencial.

## Proveniência e publicação

Esta é uma proposta complementar ao trabalho de Lucas, preservado na raiz
do repositório. O pacote público de origem tem SHA256
`52e9ad13786da17e502019b777444d85551f4c21f5f770a2cee7a905bf4eacd1`.
`PUBLIC_SOURCE_MANIFEST.json` preserva os hashes dos arquivos **na origem**,
antes dos ajustes de documentação e ignore para este layout e da recompilação
do PDF integrado; não é um manifesto dos arquivos finais.

Não publique dados clínicos nem respostas individuais. Revise especialmente
notebooks e saídas: `.gitignore` não remove conteúdo já versionado. Nenhum
token é necessário no código. As licenças MIT da raiz (Lucas Silva) e desta
contribuição são preservadas; SBC, modelos e MIMIC possuem termos próprios.

## Referências

As referências verificadas e citadas no artigo incluem MIMIC-IV-Note,
RadGraph, GREEN, Qwen2.5, PhysioNet e sua política de uso com LLMs.
Veja `paper/references.bib`.
