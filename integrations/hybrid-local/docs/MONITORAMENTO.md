# Painel local de acompanhamento

Na pasta do projeto:

```bash
python monitor/server.py \
  --database outputs/private/hybrid-qwen15-full500k-v1/agents.sqlite \
  --total 500000 --port 8765
```

Abra `http://127.0.0.1:8765`. O painel atualiza a cada 15 segundos; não requer
pacotes, CDNs ou APIs externas. Usa apenas a biblioteca padrão do Python.
O servidor aceita somente conexões de loopback e requisições da mesma origem.

O SQLite é aberto com `mode=ro` e `query_only`. Apenas sequência, classes,
estados e tempos são consultados. Texto, impressões, evidências, identificadores
e chave privada não são lidos nem enviados ao navegador. Não há endpoints de
controle da execução ou acesso aos arquivos privados. As consultas são
incrementais; os laudos já contados não são relidos a cada atualização.
Não altere os arquivos de inferência enquanto o experimento está em andamento.

O ritmo e a projeção observados precisam de pelo menos 30 segundos e usam
uma janela recente de aproximadamente cinco minutos, iniciada pelo monitor.
A referência de computação ativa usa a média de inferência salva, excluindo
pausas, carregamento e exportações. Nenhuma estimativa é prazo garantido.
“Sem novos checkpoints” não confirma parada: exportações ou um laudo demorado
também podem causar intervalos sem progresso.

Cobertura da comparação = concordante, parcialmente concordante ou discordante
divididos por todos os laudos salvos. Não avaliáveis e ausência de comparação
permanecem no denominador. Isso não mede acurácia diagnóstica.
Falhas de leitura mantêm os últimos números visíveis, com aviso de desatualização.

Parar ou reiniciar o painel não interrompe o avaliador. A memória do gráfico
e do ritmo recente reinicia; os checkpoints da avaliação continuam no SQLite.
