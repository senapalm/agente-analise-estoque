# Evidências dos testes do agente

## Pergunta conceitual

- Pergunta enviada. “Quando o estoque fica baixo?”
- Resultado esperado. Explicar que o estoque fica baixo quando a quantidade é positiva e menor ou igual ao mínimo. O fluxo deve responder sem consultar a API de estoque.
- Resultado pelo webhook. A resposta apresentou a regra correta e informou que quantidade zero significa estoque esgotado.
- Caminho verificado. Webhook de teste do n8n → agente Python → OpenAI → PowerShell.
- Resultado pelo chat. “O estoque fica baixo quando a quantidade é maior que zero e menor ou igual ao mínimo definido. Se a quantidade for zero, o estoque está esgotado.”

## Produto existente

- Pergunta enviada. “Qual o estoque do produto PRD-001?”
- Resultado esperado. Informar 5 unidades, mínimo de 10 e estoque baixo.
- Resultado pelo webhook. `Produto PRD-001: 5 unidade(s), mínimo de 10. Estoque baixo.`
- Evidência da API de estoque. HTTP 200, com 5 unidades e estoque mínimo de 10.
- Resultado pelo chat. “Produto PRD-001: 5 unidade(s), mínimo de 10. Estoque baixo.”

## Produto inexistente

- Pergunta enviada. “Qual o estoque do produto PRD-999?”
- Resultado esperado. Informar que o produto não consta na API.
- Resultado pelo webhook. `O produto PRD-999 não consta na API de estoque.`
- Evidência da API de estoque. HTTP 404 para o código `PRD-999`.
- Resultado pelo chat. “O produto PRD-999 não consta na API de estoque.”

## Como repetir os testes pelo webhook

Para reproduzir os testes pelo webhook, clique
em `Execute workflow` no canvas antes de cada requisição. Envie um
POST para `http://127.0.0.1:5678/webhook-test/agente-estoque` com o
campo JSON `pergunta` preenchido com a pergunta do cenário.

## Como repetir usando o chat

1. Na pasta do projeto, execute `.\iniciar.bat` e mantenha os serviços abertos. Se a janela da API do agente pedir a chave da OpenAI, informe-a ali.
2. Abra o [chat local](http://127.0.0.1:8002) e aguarde o farol ficar verde.
3. Envie as três perguntas deste documento, uma de cada vez.
4. Compare a resposta exibida no chat com o resultado esperado de cada cenário.
