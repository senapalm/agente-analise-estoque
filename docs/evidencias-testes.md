# Evidências dos testes do agente

| Entrada | Resultado esperado | Resultado observado | Caminho verificado |
| --- | --- | --- | --- |
| Quando o estoque fica baixo? | Explicar que o estoque fica baixo quando a quantidade é positiva e menor ou igual ao mínimo. | A resposta apresentou a regra correta e informou que quantidade zero significa estoque esgotado. | Webhook de teste do n8n → agente Python → OpenAI → PowerShell. |
| Qual o estoque do produto PRD-001? | Informar 5 unidades, mínimo de 10 e estoque baixo. | `Produto PRD-001: 5 unidade(s), mínimo de 10. Estoque baixo.` | Teste pelo webhook do n8n confirmado no PowerShell. A API do professor confirmou quantidade 5 e mínimo 10 com HTTP 200. |
| Qual o estoque do produto PRD-999? | Informar que o produto não consta na API. | `O produto PRD-999 não consta na API de estoque.` | Teste pelo webhook do n8n confirmado no PowerShell. A API do professor confirmou a ausência com HTTP 404. |

Para reproduzir os testes pelo webhook, clique
em **Execute workflow** no canvas antes de cada requisição. Envie um
POST para `http://127.0.0.1:5678/webhook-test/agente-estoque` com o
campo JSON `pergunta` preenchido com a entrada da tabela.
