# Projeto Agente de IA

Agente de análise de estoque em Python, com OpenAI e LangGraph. O projeto consulta a API de estoque fornecida pelo professor e oferece três formas de interação: terminal, workflow no n8n local e chat no navegador.

## Objetivo e regras de estoque

O agente consulta a API de estoque para informar a quantidade disponível, o estoque mínimo e a situação do produto solicitado.

- Esgotado — não há unidades em estoque.
- Baixo — há unidades em estoque, e a quantidade está no mínimo ou abaixo dele.
- Disponível — a quantidade em estoque está acima do mínimo.

Se o produto não for encontrado, o agente informa que ele não consta na API. Se a consulta falhar ou retornar dados inválidos, o agente informa que não conseguiu classificar o estoque.

## Instruções do agente

- Papel e objetivo. Você é um assistente de análise de estoque. Responda em português e ajude o usuário a entender a situação de um produto.
- Consulta de produto. Quando o usuário pedir dados de estoque de um produto, use a ferramenta de consulta à API fornecida pelo professor. Se faltar o código do produto, peça-o antes de consultar.
- Pergunta conceitual. Quando o usuário perguntar sobre regras ou conceitos de estoque, responda com base nas regras deste projeto, sem consultar a API.
- Resposta. Para uma consulta bem-sucedida, informe a quantidade, o estoque mínimo e a classificação conforme as regras de estoque. Se o produto não for encontrado ou a consulta falhar, explique o ocorrido sem inventar dados.
- Limites. Use a API apenas para leitura. Não altere registros, não exponha credenciais e mantenha a resposta no escopo de análise de estoque.

## Fluxo do LangGraph

![Diagrama do fluxo do agente, com os caminhos de consulta de estoque e resposta direta](docs/fluxo-langgraph.svg)

O primeiro nó usa a OpenAI para interpretar a pergunta. O LangGraph chama
a API de estoque quando identifica uma consulta com código de produto.
O nó final monta a resposta com a classificação ou orienta o usuário
quando faltam dados. As perguntas conceituais seguem direto para esse nó.

- API de estoque do professor (`http://127.0.0.1:8000`) — fornece a quantidade em estoque e o mínimo do produto.
- API do agente (`http://127.0.0.1:8001`) — recebe perguntas em `POST /consultar` e executa o LangGraph.
- n8n no Docker Desktop (`http://127.0.0.1:5678`) — recebe perguntas pelo webhook e devolve a resposta do agente.
- Chat local (`http://127.0.0.1:8002`) — envia perguntas à API do agente e mostra se ela está acessível.

## Preparar o ambiente

Use Python 3.10.7 para o agente. Prepare a
[API de estoque do professor](https://github.com/wangsouza/api-estoque)
em um ambiente virtual separado, seguindo as instruções do repositório
dela. Para usar o n8n local e o lançador do chat, instale o Docker Desktop.

Na raiz do projeto, confirme que o interpretador mostra `Python 3.10.7`
e instale as dependências.

```bash
python3.10 --version
python3.10 -m venv .venv
.venv/bin/python -m pip install -r requirements.txt
.venv/bin/python main.py
```

No Windows, use PowerShell.

```powershell
py -3.10 --version
py -3.10 -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe main.py
```

Sem uma pergunta, `main.py` exibe “Ambiente Python do Projeto Agente de IA pronto.”

## Consultar o estoque pelo agente

Inicie a API de estoque em `http://127.0.0.1:8000`. Defina
`OPENAI_API_KEY` no ambiente do processo Python. No PowerShell, execute
na pasta do agente.

```powershell
.\.venv\Scripts\python.exe main.py "Qual é o estoque do produto PRD-001?"
```

## Endpoint do agente para o n8n

Com as dependências instaladas e a variável `OPENAI_API_KEY` definida no PowerShell, inicie o servidor HTTP do agente na porta 8001. A API de estoque do professor continua na porta 8000.

```powershell
.\.venv\Scripts\python.exe -m uvicorn api_agente:app --host 0.0.0.0 --port 8001
```

O servidor escuta nas interfaces do Windows para receber a chamada do
Docker Desktop. Use essa configuração em ambiente local com firewall ativo.
No n8n, o nó HTTP Request deve enviar um `POST` para
`http://host.docker.internal:8001/consultar`, com corpo JSON contendo
`pergunta`. A resposta JSON contém o campo `resposta`. Se a pergunta
estiver ausente, vazia ou tiver mais de 1000 caracteres, o servidor retorna HTTP 422.

Para testar no Windows, execute em outro PowerShell.

```powershell
$corpo = @{ pergunta = 'Quando o estoque fica baixo?' } | ConvertTo-Json
Invoke-RestMethod -Method Post -Uri http://127.0.0.1:8001/consultar -ContentType 'application/json' -Body $corpo
```

## Testar o workflow no n8n

Com o Uvicorn e o contêiner do n8n rodando, abra o editor do n8n em `http://127.0.0.1:5678` e
importe [workflow-n8n.json](workflow-n8n.json) pelo menu Import from File.
No canvas, clique em **Execute workflow** para executar o fluxo completo.
Quando o Webhook estiver em escuta, envie uma pergunta pelo PowerShell.

```powershell
(Invoke-RestMethod -Method Post -Uri 'http://127.0.0.1:5678/webhook-test/agente-estoque' -ContentType 'application/json' -Body '{"pergunta":"Quando o estoque fica baixo?"}').resposta
```

O fluxo encaminha a pergunta ao Python e devolve o corpo JSON e o status HTTP recebidos. Use o webhook de teste na instalação local.

As entradas, os resultados esperados e as respostas observadas estão em
[Evidências dos testes](docs/evidencias-testes.md).

## Chat local e inicialização no Windows

Com Docker Desktop instalado e as dependências do agente instaladas na
`.venv`, execute `.\iniciar.bat`. O script reutiliza o contêiner `n8n`
quando ele existe e inicia a API de estoque, a API do agente e a interface.
Se precisar iniciar o agente e `OPENAI_API_KEY` estiver ausente, a janela do agente pede a chave sem exibi-la. Mantenha as janelas dos serviços abertas.

O script procura a API de estoque em `..\api-estoque`, com o ambiente
virtual preparado conforme o README do professor. Para usar outro caminho, defina a variável `API_ESTOQUE_DIR` antes de executar o arquivo.

O chat abre em `http://127.0.0.1:8002` e o n8n em `http://127.0.0.1:5678`.
O chat chama a API do agente na porta 8001. O farol fica verde quando a
API responde e anuncia a rota de consulta, e vermelho quando está
indisponível. A verificação cobre o servidor do agente. A OpenAI e a API de estoque são chamadas durante o processamento da pergunta, conforme o caso.

## Limitações

- A interpretação das perguntas depende de conexão com a OpenAI e de uma chave de API ativa.
- As consultas de produto usam a API simulada do professor e aceitam códigos no formato `PRD-XXX`, com três dígitos.
- Cada mensagem do chat é processada de forma independente. O histórico fica na página até ela ser recarregada.
- O workflow foi testado no n8n local com a URL de teste. Para cada nova chamada, clique em **Execute workflow** no canvas.

## Vídeo demonstrativo

Link do video: https://youtu.be/kSuaRqIYBho
