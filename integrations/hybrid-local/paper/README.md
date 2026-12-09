# Artigo SBC

`integrado.tex` / `integrado.pdf` são a **versão do artigo do Lucas com uma
adição complementar**, não uma reescrita dos dois trabalhos.
O título original é mantido. Introdução, referencial, metodologia, resultados,
discussão, conclusão e declaração de IA são incluídos diretamente de
`../../../paper/secoes/`, sem editar seus arquivos. As tabelas, figuras e
referências originais também são reutilizadas. `../../../paper/main.tex` e
seu PDF permanecem intocados.

A adição fica em `caracterizacao_complementar.tex`: uma seção sobre a qualidade
textual dos dados, situada antes da metodologia de testes dos LLMs. Ela amplia
a caracterização determinística já presente no artigo original, sem substituir
o benchmark. `resumo_complementar.tex` conserva os dois resumos originais e
acrescenta somente uma frase em cada um. Há ainda um parágrafo de ligação na
introdução, um complemento à conclusão e uma declaração específica da frente
local. Autoria/instituição da proposta continuam a confirmar.

A ordem é conceitual: entender estrutura e cobertura da avaliação antes de
interpretar a capacidade dos modelos. Os sete LLMs não avaliaram o recorte local
de 18.875 notas; ele não selecionou a amostra do benchmark. Não se somam coortes
nem se usa AUROC para validar diretamente as classes reais. Latências de
plataformas distintas não são comparadas como eficiência computacional.
`main.tex` / `main.pdf` preservam a versão anterior, somente da frente local.
Autores e instituição permanecem como placeholders; a revisão humana
de 100 pacientes ainda está pendente. Nenhuma versão tem validação clínica.

`sbc-template.sty` e `sbc.bst` foram extraídos, sem alterações, do pacote:
https://www.sbc.org.br/wp-content/uploads/2024/07/modelosparapublicaodeartigos.zip

A licença MIT do código original não substitui os termos dos arquivos SBC.
O artigo usa UTF-8 (não carrega simultaneamente latin1), português, Times e o
layout oficial. `results_table.tex` é produzido por `scripts/paper_table.py`,
somente a partir dos experimentos sintéticos gravados.

`real_cutoff_table.tex` deriva do recorte de 18.875 notas, não do painel ao vivo.
`lucas_detection_table.tex` e sua figura são artefatos da síntese anterior,
preservados para rastreabilidade; a versão complementar usa diretamente
as tabelas e figuras do artigo original.
Veja `../docs/INTEGRACAO_LUCAS.md` para fontes, limites e reprodução.
Para compilar, execute `tectonic integrado.tex` nesta pasta, mantendo o checkout
completo: o fonte resolve as seções/figuras em `../../../paper/`, a bibliografia
original em `../../../refs/referencias.bib` e as referências locais em
`references.bib`. Não copie somente esta pasta para compilar a versão
complementar; o `main.tex` local é um artigo anterior diferente.
Ao incorporar outro experimento, preserve a revisão anterior e reavalie a
interpretação, falhas e cobertura antes de reescrever resumo e conclusão.
Os intervalos bootstrap não devem ser interpretados como garantia clínica.

As referências são documentos primários/documentação oficial, com links e
identificadores verificados. GREEN e RadGraph são trabalhos relacionados,
não métricas implementadas ou reproduzidas neste projeto.
