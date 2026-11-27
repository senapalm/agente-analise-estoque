import re

import httpx
from pydantic import BaseModel, NonNegativeInt

from estado import DadosEstoque


class CodigoProdutoInvalido(ValueError):
    """O código informado não segue o formato da API de estoque."""


class ProdutoEstoque(BaseModel, strict=True):
    codigo: str
    quantidade_atual: NonNegativeInt
    estoque_minimo: NonNegativeInt


def consultar_produto(
    codigo: str, *, url_base: str = "http://127.0.0.1:8000"
) -> DadosEstoque:
    """Consulta um código PRD-XXX e retorna a quantidade e o mínimo do produto.

    Levanta ValueError para entrada ou resposta inválida e httpx.HTTPError
    quando a requisição falha ou retorna um status HTTP de erro.
    """
    codigo = codigo.strip().upper() if isinstance(codigo, str) else ""
    if re.fullmatch(r"PRD-[0-9]{3}", codigo) is None:
        raise CodigoProdutoInvalido("Informe um código no formato PRD-XXX, como PRD-001.")

    resposta = httpx.get(f"{url_base.rstrip('/')}/produtos/{codigo}", timeout=5.0)
    resposta.raise_for_status()
    produto = ProdutoEstoque.model_validate_json(resposta.content)
    if produto.codigo != codigo:
        raise ValueError("A API retornou um código diferente do solicitado.")

    return {
        "quantidade": produto.quantidade_atual,
        "estoque_minimo": produto.estoque_minimo,
    }
