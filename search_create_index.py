from azure.identity import DefaultAzureCredential

from azure.search.documents.indexes import SearchIndexClient

from azure.search.documents.indexes.models import (
    SearchIndex,
    SimpleField,
    SearchableField,
    SearchField,
    SearchFieldDataType,
    VectorSearch,
    VectorSearchProfile,
    HnswAlgorithmConfiguration,
    HnswParameters,
    VectorSearchAlgorithmMetric
)

endpoint = "https://lab-ai103-search.search.windows.net"


index_name = "produtos-index"

credential = DefaultAzureCredential()

index_client = SearchIndexClient(
    endpoint=endpoint,
    credential=credential
)

fields = [
    SimpleField(
        name="id",
        type=SearchFieldDataType.String,
        key=True,
        filterable=True
    ),

    SearchableField(
        name="nome",
        type=SearchFieldDataType.String,
        analyzer_name="pt-BR.microsoft"
    ),

    SearchableField(
        name="descricao",
        type=SearchFieldDataType.String,
        analyzer_name="pt-BR.microsoft"
    ),

    SimpleField(
        name="categoria",
        type=SearchFieldDataType.String,
        filterable=True,
        facetable=True
    ),

    SimpleField(
        name="preco",
        type=SearchFieldDataType.Double,
        filterable=True,
        sortable=True
    ),

    SearchField(
        name="content_vector",
        type=SearchFieldDataType.Collection(
            SearchFieldDataType.Single
        ),
        searchable=True,
        vector_search_dimensions=1536,
        vector_search_profile_name="produtos-vector-profile"
    )
]

vector_search = VectorSearch(
    algorithms=[
        HnswAlgorithmConfiguration(
            name="produtos-hnsw",
            parameters=HnswParameters(
                metric=VectorSearchAlgorithmMetric.COSINE
            )
        )
    ],

    profiles=[
        VectorSearchProfile(
            name="produtos-vector-profile",
            algorithm_configuration_name="produtos-hnsw"
        )
    ]
)

index = SearchIndex(
    name=index_name,
    fields=fields,
    vector_search=vector_search
)

resultado = index_client.create_or_update_index(index)

print(f"Indice criado ou atualizado: {resultado.name}")

print("\nCampos configurados: ")

for field in resultado.fields:
    print(f"{field.name}: {field.type}")
