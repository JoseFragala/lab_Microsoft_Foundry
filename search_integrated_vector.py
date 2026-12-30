from azure.identity import DefaultAzureCredential
from azure.search.documents import SearchClient
from azure.search.documents.models import VectorizableTextQuery


endpoint = "https://lab-ai103-search.search.windows.net"
index_name = "lab-rag"

credential = DefaultAzureCredential()

search_client = SearchClient(
    endpoint=endpoint,
    index_name=index_name,
    credential=credential
)

def pesquisar(consulta: str):

    vector_query = VectorizableTextQuery(
        text=consulta,
        k_nearest_neighbors=3,
        fields="text_vector"
    )

    resultados = search_client.search(
            search_text=None,
            vector_queries=[vector_query],
            select=["title", "chunk"],
            top=3
        )

    return list(resultados)

if __name__ == "__main__":

    while True:

        consulta = input("\nDigite sua pesquisa: ").strip()

        if consulta.lower() == "sair":
            break

        if not consulta:
            continue

        resultados = pesquisar(consulta)


        for posicao, resultado in enumerate(
            resultados, start=1
        ):

            print(f"\n--- Resultado {posicao} ---")
            print(f"Documento: {resultado['title']}")
            print(f"Score: {resultado['@search.score']:.4f}")
            print(f"Conteúdo: {resultado['chunk']}")