from azure.identity import (
    DefaultAzureCredential,
    get_bearer_token_provider
)

from openai import OpenAI
from pydantic import BaseModel


endpoint = (
    "https://lab3foundryiq.openai.azure.com/openai/v1"
)

token_provider = get_bearer_token_provider(
    DefaultAzureCredential(),
    "https://ai.azure.com/.default"
)

client = OpenAI(
    base_url=endpoint,
    api_key=token_provider
)

class ItemPedido(BaseModel):
    produto: str
    quantidade: int

class Pedido(BaseModel):
    itens: list[ItemPedido]
    cep: str | None

mensagem = input("Mensagem do cliente: ")


response = client.responses.parse(
    model="gpt-5",
    instructions=(
        "Extraia os dados do pedido do cliente. "
        "Não invente informações. "
        "Caso o CEP não seja informado, retorne null."
    ),
    input=mensagem,
    text_format=Pedido,
    store=False,
    reasoning={"effort": "low"}
)


pedido = response.output_parsed

if pedido is None:
    print("Não foi possível extrair o pedido.")
    print(response.status)
else:
    print("\nObjeto Python: ")
    print(pedido)

    print("\n JSON estruturado: ")
    print(pedido.model_dump_json(indent=4))

    print("\n Dados processados pelo backend: ")

    for item in pedido.itens:
        print(f"{item.produto}: {item.quantidade}")

    print(f"CEP: {pedido.cep}")
