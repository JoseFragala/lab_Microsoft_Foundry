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


def pesquisar_vetores(
        consulta: str,
        k: int = 3,
        filtro: str | None = None,
        exhaustive: bool = False
):

    vetor_consulta = gerar_embedding(consulta)

    vector_query = VectorizedQuery(
        vector=vetor_consulta,
        k_nearest_neighbors=k,
        fields="content_vector",
        exhaustive=exhaustive
    )

    resultados = search_client.search(
        search_text=None,
        vector_queries=[vector_query],
        filter = filtro,
        select=[
            "id",
            "nome",
            "descricao",
            "categoria",
            "preco"
        ],
        top=k
    )

    return list(resultados)

while True:

    consulta = input("\nDigite sua pesquisa: ")

    if consulta.lower() == "sair":
        break

    resultados = pesquisar_vetores(consulta)

    print("\nResultados encontrados:")

    for resultado in resultados:


        print(f"\nProduto: {resultado['nome']}")
        print(f"Descrição: {resultado['descricao']}")
        print(f"Categoria: {resultado['categoria']}")
        print(f"Preço: R$ {resultado['preco']:.2f}")
        print(f"Score: {resultado['@search.score']:.4f}")

    if not resultados:
        print("Nenhum documento encontrado.")