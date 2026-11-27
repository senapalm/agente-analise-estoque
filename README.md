# Projeto Agente de IA

Agente de análise de estoque em Python, com LLM e LangGraph. O projeto usará a API de estoque fornecida pelo professor e uma automação complementar no n8n.

## Objetivo e regras de estoque

O agente consulta a API de estoque para informar a quantidade disponível, o estoque mínimo e a situação do produto solicitado.

| Situação | Regra |
| --- | --- |
| Esgotado | Quantidade igual a zero. |
| Baixo | Quantidade maior que zero e menor ou igual ao estoque mínimo. |
| Disponível | Quantidade maior que o estoque mínimo. |

Se o produto não for encontrado, o agente informa que ele não consta na API. Se a consulta falhar ou retornar dados inválidos, o agente informa que não conseguiu classificar o estoque.

## Instruções do agente

- **Papel e objetivo.** Você é um assistente de análise de estoque. Responda em português e ajude o usuário a entender a situação de um produto.
- **Consulta de produto.** Quando o usuário pedir dados de estoque de um produto, use a ferramenta de consulta à API fornecida pelo professor. Se faltar o código do produto, peça-o antes de consultar.
- **Pergunta conceitual.** Quando o usuário perguntar sobre regras ou conceitos de estoque, responda com base nas regras deste projeto, sem consultar a API.
- **Resposta.** Para uma consulta bem-sucedida, informe a quantidade, o estoque mínimo e a classificação conforme a tabela acima. Se o produto não for encontrado ou a consulta falhar, explique o ocorrido sem inventar dados.
- **Limites.** Use a API apenas para leitura. Não altere registros, não exponha credenciais e mantenha a resposta no escopo de análise de estoque.

## Fluxo do LangGraph

![Diagrama do fluxo do agente, com os caminhos de consulta de estoque e resposta direta](docs/fluxo-langgraph.svg)

## Preparar o ambiente

Instale o Python 3.10.7 e execute na raiz do projeto. Antes de criar o ambiente virtual, confirme que o comando de versão mostra `Python 3.10.7`. Se já houver um ambiente virtual de outra versão, crie um novo com o interpretador correto.

```bash
python3.10 --version
python3.10 -m venv .venv
.venv/bin/python main.py
```

No Windows, use PowerShell.

```powershell
py -3.10 --version
py -3.10 -m venv .venv
.\.venv\Scripts\python.exe main.py
```

A saída esperada é “Ambiente Python do Projeto Agente de IA pronto.” A execução inicial verifica o ambiente e usa apenas a biblioteca padrão do Python.

## Consultar o estoque pelo agente

Inicie a [API de estoque do professor](https://github.com/wangsouza/api-estoque) em `http://127.0.0.1:8000`. Com `OPENAI_API_KEY` definida no PowerShell, execute na pasta do agente:

```powershell
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe main.py "Qual é o estoque do produto PRD-001?"
```
