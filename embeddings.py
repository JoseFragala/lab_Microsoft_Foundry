from azure.identity import(
    DefaultAzureCredential,
    get_bearer_token_provider
)

from openai import OpenAI


endpoint = "https://lab3foundryiq.openai.azure.com/openai/v1/"

token_provider = get_bearer_token_provider(
    DefaultAzureCredential(),
    "https://ai.azure.com/.default"
)

client = OpenAI(
    base_url=endpoint,
    api_key=token_provider
)

def gerar_embedding(texto: str) -> list[float]:

    response = client.embeddings.create(
        model="text-embedding-3-small",
        input=texto
    )

    return response.data[0].embedding

if __name__ == "__main__":

    texto = input("Digite um texto: ")

    vetor = gerar_embedding(texto)

    print(f"\nTexto: {texto}")
    print(f"Dimensões: {len(vetor)}")
    print(f"Tipo do vetor: {type(vetor)}")
    print(f"Tipo dos elementos: {type(vetor[0])}")
    print(f"Primeiros 10 valores: {vetor[:10]}")