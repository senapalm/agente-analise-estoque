# Projeto Agente de IA

Agente de análise de estoque em Python, com LLM e LangGraph. O projeto usará a API de estoque fornecida pelo professor e uma automação complementar no n8n.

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
