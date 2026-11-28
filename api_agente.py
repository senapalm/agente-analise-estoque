from typing import Annotated

from fastapi import FastAPI
from pydantic import BaseModel, StringConstraints

from grafo import agente


class PerguntaAgente(BaseModel):
    pergunta: Annotated[
        str, StringConstraints(strip_whitespace=True, min_length=1, max_length=1000)
    ]


class RespostaAgente(BaseModel):
    resposta: str


app = FastAPI(title="Agente de análise de estoque")


@app.post("/consultar", response_model=RespostaAgente)
def consultar(entrada: PerguntaAgente) -> RespostaAgente:
    resultado = agente.invoke({"pergunta": entrada.pergunta})
    return RespostaAgente(resposta=resultado["resposta"])
