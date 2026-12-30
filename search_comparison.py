from azure.identity import DefaultAzureCredential
from azure.search.documents import SearchClient
from azure.search.documents.models import VectorizedQuery

from embeddings import gerar_embedding


endpoint = "https://lab-ai103-search.search.windows.net"
index_name = "produtos-index"

credential = DefaultAzureCredential()

search_client = SearchClient(
    endpoint=endpoint,
    index_name=index_name,
    credential=credential
)

campos = [
    "id",
    "nome",
    "descricao",
    "categoria",
    "preco"
]

def keyword_search(consulta):

    return list(search_client.search(
        search_text=consulta,
        select=campos,
        top=3
    ))


def vector_search(vetor):

    vector_query = VectorizedQuery(
        vector=vetor,
        k_nearest_neighbors=3,
        fields="content_vector"
    )

    return list(search_client.search(
        search_text=None,
        vector_queries=[vector_query],
        select=campos,
        top=3
    ))

def hybrid_search(consulta, vetor):

    vector_query = VectorizedQuery(
        vector=vetor,
        k_nearest_neighbors=50,
        fields="content_vector"
    )

    return list(search_client.search(
        search_text=consulta,
        vector_queries=[vector_query],
        select=campos,
        top=3
    ))

def semantic_search(consulta, vetor):

    vector_query = VectorizedQuery(
        vector=vetor,
        k_nearest_neighbors=50,
        fields="content_vector"
    )

    return list(search_client.search(
        search_text=consulta,
        vector_queries=[vector_query],
        query_type="semantic",
        semantic_configuration_name="produtos-semantic-config",
        query_caption="extractive",
        select=campos,
        top=3
    ))

def exibir_resultados(titulo, resultados):

    print(f"\n--- {titulo} ---")

    if not resultados:
        print("Nenhum resultado encontrado.")
        return

    for posicao, resultado in enumerate(resultados, start=1):

        print(f"\n{posicao}. {resultado['nome']}")
        print(f"Descrição: {resultado['descricao']}")
        print(f"Search Score: {resultado['@search.score']:.4f}")

        reranker_score = resultado.get(
            "@search.reranker_score"
        )

        if reranker_score is not None:
            print(f"Reranker Score: {reranker_score:.4f}")

        captions = resultado.get("@search.captions")

        if captions:
            print(f"Caption: {captions[0].text}")

while True:

    consulta = input("\nDigite sua pesquisa: ").strip()

    if consulta.lower() == "sair":
        break

    if not consulta:
        continue

    vetor = gerar_embedding(consulta)

    exibir_resultados(
        "KEYWORD SEARCH",
        keyword_search(consulta)
    )

    exibir_resultados(
        "VECTOR SEARCH",
        vector_search(vetor)
    )

    exibir_resultados(
        "HYBRID SEARCH",
        hybrid_search(consulta, vetor)
    )

    exibir_resultados(
        "HYBRID + SEMANTIC RANKING",
        semantic_search(consulta, vetor)
    )