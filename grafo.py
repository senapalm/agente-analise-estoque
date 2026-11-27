from typing import Callable, Literal

from langgraph.graph import END, START, StateGraph

from estado import EstadoAgente
from nos import interpretar_pergunta, montar_resposta


def escolher_proximo_no(
    estado: EstadoAgente,
) -> Literal["consultar_estoque", "montar_resposta"]:
    if (
        "resposta" not in estado
        and estado.get("intencao") == "consulta_produto"
        and estado.get("codigo_produto")
    ):
        return "consultar_estoque"
    return "montar_resposta"


def consulta_indisponivel(estado: EstadoAgente) -> dict[str, str]:
    return {"erro_consulta": "api_indisponivel"}


def criar_agente(consulta: Callable[[EstadoAgente], dict] = consulta_indisponivel):
    fluxo = StateGraph(EstadoAgente)
    fluxo.add_node("interpretar_pergunta", interpretar_pergunta)
    fluxo.add_node("consultar_estoque", consulta)
    fluxo.add_node("montar_resposta", montar_resposta)
    fluxo.add_edge(START, "interpretar_pergunta")
    fluxo.add_conditional_edges("interpretar_pergunta", escolher_proximo_no)
    fluxo.add_edge("consultar_estoque", "montar_resposta")
    fluxo.add_edge("montar_resposta", END)
    return fluxo.compile()


agente = criar_agente()
