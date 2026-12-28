from azure.identity import DefaultAzureCredential
from azure.search.documents import SearchClient


from embeddings import gerar_embedding

endpoint = "https://lab-ai103-search.search.windows.net"
index_name = "produtos-index"


credential = DefaultAzureCredential()

search_client = SearchClient(
    endpoint=endpoint,
    index_name=index_name,
    credential=credential
)

produtos = [
    {
        "id": "1001",
        "nome": "Freezer vertical",
        "descricao": "Equipamento para conservação de alimentos congelados em cozinhas industriais.",
        "categoria": "Refrigeração",
        "preco": 2999.90
    },
    {
        "id": "1002",
        "nome": "Forno industrial",
        "descricao": "Equipamento para assar pães, pizzas, bolos e massas.",
        "categoria": "Cocção",
        "preco": 3499.90
    },
    {
        "id": "1003",
        "nome": "Refrigerador comercial",
        "descricao": "Equipamento para armazenamento e resfriamento de bebidas.",
        "categoria": "Refrigeração",
        "preco": 4599.90
    },
    {
        "id": "1004",
        "nome": "Fritadeira elétrica",
        "descricao": "Equipamento para preparação de batatas fritas, salgados e alimentos por imersão em óleo.",
        "categoria": "Cocção",
        "preco": 899.90
    },
    {
        "id": "1005",
        "nome": "Freezer horizontal",
        "descricao": "Equipamento de grande capacidade para armazenamento de carnes e alimentos congelados.",
        "categoria": "Refrigeração",
        "preco": 2499.90
    },
    {
        "id": "1006",
        "nome": "Balança digital",
        "descricao": "Equipamento para pesagem de ingredientes e alimentos com precisão.",
        "categoria": "Pesagem",
        "preco": 399.90
    }
]

print("Gerando embeddings dos produtos...")

for produto in produtos:

    texto = (
        f"{produto['nome']}. "
        f"{produto['descricao']}. "
        f"Categoria: {produto['categoria']}."
    )

    produto["content_vector"] = gerar_embedding(texto)

    print(
        f"Produto: {produto['nome']} | "
        f"Dimensões: {len(produto['content_vector'])}"
    )

print("\nEnviando documentos ao Azure AI Search...")

resultados = search_client.upload_documents(
    documents=produtos
)

for resultado in resultados:

    if resultado.succeeded:
        print(f"Documento {resultado.key}: sucesso")
    else:
        print(
            f"Documento {resultado.key}: erro - "
            f"{resultado.error_message}"
        )

print(
    f"\nTotal de documentos enviados: {len(produtos)}"
)

print(
    f"Total de documentos indexados com sucesso: "
    f"{sum(r.succeeded for r in resultados)}"
)
