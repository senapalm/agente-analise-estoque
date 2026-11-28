import logging
from typing import TypedDict

import httpx
from openai import OpenAI, OpenAIError
from pydantic import BaseModel

from estado import DadosEstoque, ErroConsulta, EstadoAgente, Intencao
from estoque import CodigoProdutoInvalido, consultar_produto


logger = logging.getLogger(__name__)


class Interpretacao(BaseModel):
    intencao: Intencao
    codigo_produto: str | None
    resposta_conceitual: str | None


class AtualizacaoEstado(TypedDict, total=False):
    intencao: Intencao
    codigo_produto: str
    resposta_conceitual: str
    resposta: str


class AtualizacaoConsulta(TypedDict, total=False):
    dados_estoque: DadosEstoque
    erro_consulta: ErroConsulta


INSTRUCOES = """Você é um assistente de análise de estoque. Responda em português.
Classifique a mensagem como consulta_produto, pergunta_conceitual ou fora_do_escopo.
Para consulta_produto, extraia apenas o código informado, ou use null se estiver ausente.
Para pergunta_conceitual, escreva uma resposta breve em resposta_conceitual.
Regras: quantidade zero é estoque esgotado, quantidade positiva até o mínimo inclusive
é estoque baixo e quantidade acima do mínimo é estoque disponível.
Use null para campos que não se aplicam. Nunca invente quantidades ou códigos.
Pedidos de alteração de estoque estão fora do escopo da ferramenta de leitura.
"""


def interpretar_pergunta(estado: EstadoAgente) -> AtualizacaoEstado:
    if not estado["pergunta"].strip():
        return {"resposta": "Informe sua pergunta sobre estoque."}

    try:
        resultado = OpenAI().responses.parse(
            model="gpt-6.2-sol",
            instructions=INSTRUCOES,
            input=estado["pergunta"],
            text_format=Interpretacao,
            store=False,
        ).output_parsed
    except OpenAIError as erro:
        logger.warning(
            "Falha ao interpretar pergunta com a OpenAI (%s, HTTP %s).",
            type(erro).__name__,
            getattr(erro, "status_code", "indisponível"),
        )
        return {"resposta": "Não consegui interpretar sua pergunta no momento."}

    if resultado is None:
        logger.warning("A OpenAI não retornou uma interpretação estruturada.")
        return {"resposta": "Não consegui interpretar sua pergunta no momento."}

    atualizacao: AtualizacaoEstado = {"intencao": resultado.intencao}
    if resultado.intencao == "consulta_produto" and resultado.codigo_produto:
        codigo = resultado.codigo_produto.strip()
        if codigo:
            atualizacao["codigo_produto"] = codigo
    if resultado.intencao == "pergunta_conceitual" and resultado.resposta_conceitual:
        atualizacao["resposta_conceitual"] = resultado.resposta_conceitual
    return atualizacao


def consultar_estoque(estado: EstadoAgente) -> AtualizacaoConsulta:
    try:
        return {"dados_estoque": consultar_produto(estado["codigo_produto"])}
    except CodigoProdutoInvalido:
        return {"erro_consulta": "codigo_invalido"}
    except httpx.HTTPStatusError as erro:
        if erro.response.status_code == 404:
            return {"erro_consulta": "produto_inexistente"}
        if erro.response.status_code == 422:
            return {"erro_consulta": "codigo_invalido"}
        return {"erro_consulta": "api_indisponivel"}
    except httpx.RequestError:
        return {"erro_consulta": "api_indisponivel"}
    except ValueError:
        return {"erro_consulta": "dados_invalidos"}


def montar_resposta(estado: EstadoAgente) -> AtualizacaoEstado:
    if "resposta" in estado:
        return {"resposta": estado["resposta"]}
    if estado.get("intencao") == "pergunta_conceitual":
        return {"resposta": estado.get("resposta_conceitual") or "Pode reformular a pergunta?"}
    if estado.get("intencao") != "consulta_produto":
        return {"resposta": "Posso ajudar com consultas e conceitos de estoque."}

    codigo = estado.get("codigo_produto")
    if not codigo:
        return {"resposta": "Qual é o código do produto?"}
    if estado.get("erro_consulta") == "codigo_invalido":
        return {"resposta": "Informe um código no formato PRD-XXX, como PRD-001."}
    if estado.get("erro_consulta") == "produto_inexistente":
        return {"resposta": f"O produto {codigo} não consta na API de estoque."}
    if estado.get("erro_consulta") == "dados_invalidos":
        return {"resposta": f"A API retornou dados inválidos para o produto {codigo}."}
    if estado.get("erro_consulta") == "api_indisponivel":
        return {"resposta": "A API de estoque está indisponível. Tente novamente mais tarde."}

    dados = estado.get("dados_estoque")
    if dados is None:
        return {"resposta": f"Não consegui classificar o estoque do produto {codigo}."}

    quantidade = dados["quantidade"]
    minimo = dados["estoque_minimo"]
    if quantidade == 0:
        situacao = "Esgotado"
    elif quantidade <= minimo:
        situacao = "Baixo"
    else:
        situacao = "Disponível"

    return {"resposta": f"Produto {codigo}: {quantidade} unidade(s), mínimo de {minimo}. Estoque {situacao.lower()}."}
