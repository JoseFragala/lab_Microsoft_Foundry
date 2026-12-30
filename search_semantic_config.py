from azure.identity import DefaultAzureCredential
from azure.search.documents.indexes import SearchIndexClient

from azure.search.documents.indexes.models import (
    SemanticConfiguration,
    SemanticField,
    SemanticPrioritizedFields,
    SemanticSearch
)

endpoint = "https://lab-ai103-search.search.windows.net"
index_name = "produtos-index"

credential = DefaultAzureCredential()

index_client = SearchIndexClient(
    endpoint=endpoint,
    credential=credential
)

index = index_client.get_index(index_name)


semantic_config = SemanticConfiguration(
    name="produtos-semantic-config",

    prioritized_fields=SemanticPrioritizedFields(
        title_field=SemanticField(
            field_name="nome"
        ),


        content_fields=[
            SemanticField(
                field_name="descricao"
            )
        ]
    )
)

index.semantic_search = SemanticSearch(
    configurations=[semantic_config],
    default_configuration_name="produtos-semantic-config"
)


resultado = index_client.create_or_update_index(index)


print(f"Indice atualizado: {resultado.name}")
print("Configuração semântica adicionada com sucesso! ")