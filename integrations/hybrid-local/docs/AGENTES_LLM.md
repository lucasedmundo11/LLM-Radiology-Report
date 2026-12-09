# Agentes LLM locais: qualidade e concordância textual

## Escopo

São dois papéis de pesquisa executados com Qwen2.5-1.5B-Instruct local:

1. **Qualidade textual:** boa, regular ou ruim, com base em completude,
   clareza e consistência do texto.
2. **Reconstrução/comparação:** gera uma impressão a partir exclusivamente de
   `FINDINGS`, sem receber `IMPRESSION`; depois compara a reconstrução com a
   impressão médica em uma chamada separada.

Não verifica imagens, prontuário completo, causalidade, tratamento ou
correção clínica. Os achados de entrada já foram descritos pelo médico.
Logo, **não é uma segunda opinião diagnóstica independente**.

## Classes

| Qualidade | Critério operacional do prompt |
|---|---|
| Boa | Achados e impressão substantivos, texto claro, sem contradição explícita |
| Regular | Texto utilizável com omissões menores, ambiguidades ou resumo parcial |
| Ruim | Achados/impressão substantivos ausentes, texto ininteligível ou contradição explícita |

A comparação retorna `concordante`, `parcialmente_concordante`, `discordante`
ou `nao_avaliavel`. Ausência de achados ou impressão, excesso de contexto,
saída vazia/degenerada e limite de geração têm estados próprios. Não são
automaticamente “concordância” ou “boa qualidade”.

O modelo avalia o laudo completo na qualidade. Para reconstrução, recebe
**somente a seção de achados**. Só na comparação posterior recebe a impressão
médica. O próprio Qwen realiza a comparação, podendo introduzir viés de
autoavaliação. Ser “concordante” não prova que qualquer conclusão esteja correta.

## Saídas estruturadas

Qualidade e concordância são classificadas por logits entre tokens de
categorias permitidas. Isso elimina erros de formatação JSON, mas **não
assegura classificação correta**. As pontuações relativas dos tokens são
armazenadas, sem serem chamadas de confiança clínica calibrada.

A reconstrução é texto livre em inglês, com limite de 160 tokens.
Saídas que atingem o limite sem término ou apresentam repetição degenerada
não são comparadas. O código não inventa uma impressão substituta.
Entradas maiores que 2048 tokens são registradas, não truncadas silenciosamente.

## Estado do teste técnico

MPS/float16 produziu repetição degenerada em teste sintético e nas dez notas
iniciais; essa configuração foi desativada. O processamento utiliza CPU/float32
ou CUDA quando disponível. O ensaio MPS não é resultado científico válido.

Em testes sintéticos, CPU produz reconstruções legíveis. Entretanto, o modelo
pequeno **ainda erra critérios importantes**, como qualidade de textos com
troca de lateralidade e comparação de uma impressão vaga. Portanto, esta
implementação é um protótipo experimental, não um avaliador validado.
As cinco variantes usadas no teste de sanidade também foram usadas para
ajustar o prompt; não são um conjunto de teste independente.

Os primeiros dez registros reais pertencem a um único paciente. O piloto
mede integração/tempo, não desempenho populacional. Uma avaliação científica
requer amostra por paciente e anotações humanas independentes.

## Rodar piloto ou execução completa

Na raiz do projeto, em um ambiente com as dependências `.[llm]` instaladas:

```bash
PYTHONPATH=src python -u -m laudos.llm_analysis \
  --input /caminho/autorizado/radiology_primeiras_500000_notas.csv \
  --output outputs/private/radiology-llm-agents-v3 \
  --device cpu --stop-after 10 --authorized
```

Para continuar a mesma execução, **remova `--stop-after 10`** e mantenha os
demais argumentos. A revisão dos pesos é registrada e fixada na retomada.
Mudanças de entrada, prompt, código, dispositivo ou orçamento de tokens
exigem um diretório novo; não se misturam resultados de versões diferentes.

O carregamento dos pesos é **offline**, com `trust_remote_code=False`.
Os pesos devem existir no cache local antes de começar. Não há API de LLM
externa nem envio de laudos para serviços. A declaração `--authorized` não
substitui credenciamento, treinamento e DUA.

## Retomada e arquivos

Em `outputs/private/radiology-llm-agents-v3/`:

- `agents.sqlite`: avaliações, pseudônimos e checkpoint por nota.
- `evaluations.csv`: nota pseudonimizada, classe de qualidade, impressão
  reconstruída, concordância, estados de falha e tempo de processamento.
- `summary.json`: distribuição das classes, cobertura, tempo e configuração.

Cada nota concluída é confirmada em uma transação com seu offset CSV.
Uma interrupção preserva todas as notas confirmadas; no máximo a nota
atualmente em processamento precisa ser refeita.
SQLite utiliza WAL e `synchronous=FULL`; um bloqueio impede escritores
simultâneos. Exportações são atômicas e podem ser regeneradas do banco.

Durante a execução, os CSVs/resumo são atualizados a cada 100 notas; o banco
é atualizado **a cada nota**. Um resumo CSV antigo não indica perda de
checkpoint. O notebook consulta diretamente o SQLite para mostrar progresso.
Falhas de modelo/numerais não são silenciosamente transformadas em sucesso:
interrompem a execução, mantendo os resultados anteriores.

Os resultados, inclusive pseudônimos e impressões reconstruídas, são
derivados restritos de MIMIC. Não publicar no GitHub nem enviar a Colab público.

## Tempo e decisão de ampliar

Dez notas não estimam precisamente o tempo total: tamanho dos laudos, estados
de contexto, aquecimento e hardware variam. Multiplicar o tempo médio observado
por 500 mil serve somente como projeção inicial de processamento contínuo,
sem contar suspensão, pausas ou mudanças de carga.

Antes de comprometer o computador por semanas, considere o resultado do
teste de sanidade e a validação humana. Uma execução grande não corrige os
erros do modelo. A qualidade científica depende do protocolo, não apenas
da quantidade de notas processadas.
