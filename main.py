import os
from contextlib import closing
from urllib.parse import urlsplit

from database import clear_history, load_history, open_database, save_turn


def stream_answer(client, deployment, messages):
    fragments = []
    with client.responses.create(
        model=deployment,
        instructions="You are an expert Azure instructor.",
        input=messages,
        store=False,
        stream=True,
    ) as stream:
        for event in stream:
            if event.type == "response.output_text.delta":
                fragments.append(event.delta)
                print(event.delta, end="", flush=True)
            elif event.type == "response.completed":
                return "".join(fragments)
            elif event.type in {"response.failed", "response.incomplete", "error"}:
                break
    return None


def chat(client, deployment, connection):
    history = load_history(connection)
    print(f"Loaded {len(history)} messages. Type /clear or /exit.")
    while True:
        question = input("You: ").strip()
        if not question:
            continue
        if question.lower() == "/exit":
            return
        if question.lower() == "/clear":
            clear_history(connection)
            history.clear()
            print("Local history cleared.")
            continue

        messages = history + [{"role": "user", "content": question}]
        print("AI: ", end="", flush=True)
        answer = stream_answer(client, deployment, messages)
        print()
        if not answer:
            print("No complete text response. This turn was not saved.")
            continue
        save_turn(connection, question, answer)
        history = messages + [{"role": "assistant", "content": answer}]


def main():
    from azure.identity import DefaultAzureCredential, get_bearer_token_provider
    from openai import OpenAI

    endpoint = os.getenv("FOUNDRY_BASE_URL", "").strip()
    deployment = os.getenv("FOUNDRY_DEPLOYMENT", "").strip()
    url = urlsplit(endpoint)
    if not deployment or url.scheme != "https" or not url.hostname or not (
        url.hostname.endswith((".openai.azure.com", ".services.ai.azure.com"))
        and url.path.rstrip("/") == "/openai/v1"
        and not (url.username or url.password or url.query or url.fragment)
    ):
        raise SystemExit("Check FOUNDRY_BASE_URL and FOUNDRY_DEPLOYMENT in the README.")

    with DefaultAzureCredential() as credential:
        provider = get_bearer_token_provider(credential, "https://ai.azure.com/.default")
        with OpenAI(base_url=endpoint, api_key=provider) as client:
            with closing(open_database()) as connection:
                chat(client, deployment, connection)


if __name__ == "__main__":
    try:
        main()
    except (EOFError, KeyboardInterrupt):
        print()
    except Exception:
        raise SystemExit("Chat stopped. Check sign-in, deployment and local database access.") from None
