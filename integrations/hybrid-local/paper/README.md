# Artigo SBC

`integrado.tex` / `integrado.pdf` são a **versão integrada com Lucas**:
primeiro a caracterização da qualidade textual dos dados pelo avaliador híbrido
local (resultados executados e congelados); depois o desempenho dos instrumentos
em testes controlados (teste fictício do híbrido e benchmark do colaborador,
reportado em revisão fixa). A justificativa é que indicadores automáticos
precisam de evidências sobre capacidades e limites de quem os produz.
Essa ordem científica não descreve uma execução sequencial comum: os sete
LLMs não avaliaram o recorte de 18.875 notas, e o benchmark não valida
diretamente seus indicadores. Desempenho discriminativo não é eficiência
computacional; latências de plataformas diferentes não são comparadas.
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
`lucas_detection_table.tex` deriva do manifesto de agregados do colaborador.
Veja `../docs/INTEGRACAO_LUCAS.md` para fontes, limites e reprodução.
Para compilar a versão integrada, execute `tectonic integrado.tex` nesta pasta,
mantendo a figura no caminho relativo indicado pelo fonte.
Ao incorporar outro experimento, preserve a revisão anterior e reavalie a
interpretação, falhas e cobertura antes de reescrever resumo e conclusão.
Os intervalos bootstrap não devem ser interpretados como garantia clínica.

As referências são documentos primários/documentação oficial, com links e
identificadores verificados. GREEN e RadGraph são trabalhos relacionados,
não métricas implementadas ou reproduzidas neste projeto.
