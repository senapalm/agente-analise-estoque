from langgraph.graph import END, START, StateGraph

from estado import EstadoAgente
from nos import interpretar_pergunta, montar_resposta


fluxo = StateGraph(EstadoAgente)
fluxo.add_node("interpretar_pergunta", interpretar_pergunta)
fluxo.add_node("montar_resposta", montar_resposta)
fluxo.add_edge(START, "interpretar_pergunta")
fluxo.add_edge("interpretar_pergunta", "montar_resposta")
fluxo.add_edge("montar_resposta", END)

agente = fluxo.compile()
