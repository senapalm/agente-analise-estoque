from typing import Literal, TypedDict

Intencao = Literal["consulta_produto", "pergunta_conceitual", "fora_do_escopo"]
ErroConsulta = Literal[
    "codigo_invalido", "produto_inexistente", "api_indisponivel", "dados_invalidos"
]


class DadosEstoque(TypedDict):
    quantidade: int
    estoque_minimo: int


class EntradaAgente(TypedDict):
    pergunta: str


class EstadoAgente(EntradaAgente, total=False):
    """Dados de uma solicitação, preenchidos conforme o fluxo avança."""

    # O nó de interpretação identifica a intenção e extrai o código, se houver.
    intencao: Intencao
    codigo_produto: str
    resposta_conceitual: str

    # O nó de consulta registra os dados validados ou o estado da falha.
    dados_estoque: DadosEstoque
    erro_consulta: ErroConsulta

    resposta: str
