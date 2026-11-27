from argparse import ArgumentParser


def main() -> None:
    parser = ArgumentParser(description="Agente de análise de estoque")
    parser.add_argument("pergunta", nargs="?", help="Pergunta para o agente")
    argumentos = parser.parse_args()
    if argumentos.pergunta is None:
        print("Ambiente Python do Projeto Agente de IA pronto.")
        return

    from grafo import agente

    resultado = agente.invoke({"pergunta": argumentos.pergunta})
    print(resultado["resposta"])


if __name__ == "__main__":
    main()
