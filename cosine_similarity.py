import math

from embeddings import gerar_embedding


def cosine_similarity(
        vetor_a: list[float],
        vetor_b: list[float]
) -> float:

    if len(vetor_a) != len(vetor_b):
        raise ValueError("Vetores com dimensões diferentes.")

    produto_escalar = sum(
        a * b for a, b in zip(vetor_a, vetor_b)
    )

    magnitude_a = math.sqrt(
            sum(a ** 2 for a in vetor_a)
        )

    magnitude_b = math.sqrt(
        sum(b ** 2 for b in vetor_b)
    )

    if magnitude_a == 0 or magnitude_b == 0:
        raise ValueError("Vetor com magnitude zero.")

    return produto_escalar / (magnitude_a * magnitude_b)


if __name__ == "__main__":
    documentos = [
        "Freezer vertical para conservação de alimentos congelados.",
        "Forno industrial para assar pães e pizzas.",
        "Refrigerador comercial para armazenamento de bebidas.",
        "Java é uma linguagem de programação orientada a objetos.",
        "Fritadeira elétrica para preparação de alimentos."
    ]

    print("Gerando embeddings dos documentos...")

    documentos_vetorizados = []

    for documento in documentos:

        vetor = gerar_embedding(documento)

        documentos_vetorizados.append({
            "texto": documento,
            "vetor": vetor
        })

    while True:

        consulta = input("\nDigite sua pesquisa: ")

        if consulta.lower() == "sair":
            break

        vetor_consulta = gerar_embedding(consulta)

        resultados = []

        for documento in documentos_vetorizados:

            score = cosine_similarity(
                vetor_consulta,
                documento["vetor"]
            )

            resultados.append({
                "texto": documento["texto"],
                "score": score
            })

        resultados.sort(
            key=lambda item: item["score"],
            reverse=True
        )

        print("\nResultados da pesquisa: ")

        for resultado in resultados[:3]:

            print(
                f'{resultado["score"]:.4f} - '
                f'{resultado["texto"]}'
            )
