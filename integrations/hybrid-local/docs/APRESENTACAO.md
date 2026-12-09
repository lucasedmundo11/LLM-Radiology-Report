# Apresentação integrada com Lucas

A versão integrada acompanha `paper/integrado.pdf`, com metodologia e
resultados atribuídos em `docs/INTEGRACAO_LUCAS.md`. A apresentação PowerPoint
existente é revisada pelo editor nativo, usando o artigo e os agregados
como contexto; nenhum laudo real é enviado ao editor.

A distinção central é entre a detecção controlada do Lucas (300 originais +
300 cópias alteradas; sete modelos; resultados reportados) e a execução
operacional local (recorte congelado de 18.875 notas; Qwen2.5 1.5B + regras).
Os exemplos locais fictícios são uma terceira fonte de evidência, não cópias
de pacientes. AUROC 0,75 individual e 0,81 de ensemble pós-hoc não significam
75%/81% de acurácia clínica. Cobertura local 99,36% não é acurácia.
A revisão de 100 pacientes ainda está pendente. A integração não executou
Huatuo ou ensemble no recorte local nem unificou os motores de inferência.

## Roteiro anterior preservado — somente frente local

1. **Problema (1 min).** Documentos claros e consistentes são importantes, mas
   avaliar o texto não equivale a validar um diagnóstico.
2. **Recorte (1 min).** Radiologia em inglês; estrutura de achados e impressão.
   MIMIC foi usado em pilotos locais autorizados; exemplos apresentados
   publicamente são exclusivamente fictícios.
3. **Pipeline (2 min).** Texto → rubrica → baseline/Qwen → JSON validado →
   evidências → métricas. Modelos locais, sem API de inferência.
4. **Desenho experimental (1 min).** 24 grupos fictícios, quatro alterações,
   divisão por grupo. Separar o baseline de 105 textos do novo teste híbrido
   de 15 textos, com três grupos distintos do desenvolvimento.
5. **Resultados realmente executados (2 min).** Mostrar `metrics.json` e
   gráfico. Dizer quais execuções são completas e quais são ensaios.
   No teste separado, 1.5B + regras acertou 14/15 e 7B + regras 12/15.
   Sem regras, foram 3/15 e 9/15. Discutir o caso não classificável do
   modelo menor e os erros de linguagem vaga do maior.
   No recorte real congelado: 18.875 laudos de 2.098 pacientes,
   99,36% de cobertura de classe e apenas 11,10% de comparação avaliável.
   92,58% dos sinalizados como ruins tiveram completude zero; isso exige
   auditar formatação e conteúdo, não concluir que houve erro médico.
6. **Limitações (1 min).** Templates artificiais, ausência de radiologista,
   potencial contaminação de treino e diferença entre texto e imagem.
7. **Conclusão e IA (1 min).** O pipeline permite estudo reprodutível;
   validade clínica requer dados autorizados e anotação humana. Explicar o
   uso de IA no código e no texto, conforme o artigo.

## Demonstração

Apresentar um exemplo sintético original e a variante com impressão ausente.
Depois mostrar uma troca de lateralidade que o baseline não identifica:
isso deixa clara a motivação da comparação com LLM, sem simular resultado.
Usar `notebooks/avaliador_hibrido_local.ipynb` e os resultados sintéticos
salvos para mostrar como as regras corrigem algumas limitações dos modelos.
Mostrar também as falhas, não apenas os acertos. O Macro-F1 1,000 do híbrido
menor cobre somente os 14 classificados, não os 15 casos.
Os formulários humanos permanecem vazios; nenhuma revisão clínica ocorreu.
Foi preparada amostra de 100 pacientes distintos do recorte para revisão
independente por duas pessoas, seguida de adjudicação. A execução ao vivo
pode avançar, mas os slides e o artigo usam o mesmo recorte congelado.

Não exibir laudos reais nem IDs de pacientes. Uma eventual gravação/YouTube
deve usar somente material sintético e resultados cuja divulgação foi aprovada.
