from azure.identity import DefaultAzureCredential

from azure.search.documents.indexes import (
    SearchIndexClient
)

endpoint = "https://lab-ai103-search.search.windows.net"

credendial = DefaultAzureCredential()

index_client = SearchIndexClient(
    endpoint=endpoint,
    credential=credendial
)


print("Consultando índices disponíveis..." )

indices = list(index_client.list_index_names())

print ("Conexão realizada com sucesso!")

print (f"Quantidade de índices: {len(indices)}")

for indice in indices:
    print(indice)