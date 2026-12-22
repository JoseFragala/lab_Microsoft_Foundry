import argparse
import os
import time
from contextlib import closing, contextmanager
from urllib.parse import urlsplit

from database import clear_history, load_history, open_database, save_turn


def print_metrics(elapsed, ttft, usage):
    print("\n----- Metrics -----")
    print(f"Total latency: {elapsed:.6f}s")
    if ttft is not None:
        print(f"Approximate TTFT: {ttft:.2f}s")
    if usage is not None:
        reasoning = getattr(usage.output_tokens_details, "reasoning_tokens", None)
        cached = getattr(usage.input_tokens_details, "cached_tokens", None)
        if reasoning is not None:
            print(f"Reasoning tokens: {reasoning}")
            print(f"Non-reasoning output tokens: {usage.output_tokens - reasoning}")
        if cached is not None:
            print(f"Cached tokens: {cached}")
        print(f"Input tokens: {usage.input_tokens}")
        print(f"Output tokens: {usage.output_tokens}")
        print(f"Total tokens: {usage.total_tokens}")
        if elapsed > 0:
            print(f"Effective TPS: {usage.output_tokens / elapsed:.2f}")
    print("-------------------")


def stream_answer(client, deployment, messages, effort=None):
    fragments = []
    options = {"reasoning": {"effort": effort}} if effort else {}
    ttft = None
    started = time.perf_counter()
    with client.responses.create(
        model=deployment,
        instructions="You are an expert Azure instructor.",
        input=messages,
        store=False,
        stream=True,
        **options,
    ) as stream:
        for event in stream:
            if event.type == "response.output_text.delta":
                if ttft is None and event.delta:
                    ttft = time.perf_counter() - started
                fragments.append(event.delta)
                print(event.delta, end="", flush=True)
            elif event.type == "response.completed":
                elapsed = time.perf_counter() - started
                print_metrics(elapsed, ttft, event.response.usage)
                return "".join(fragments)
            elif event.type in {"response.failed", "response.incomplete", "error"}:
                break
    return None


def chat(client, deployment, connection, effort=None):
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
        answer = stream_answer(client, deployment, messages, effort)
        if not answer:
            print("\nNo complete text response. This turn was not saved.")
            continue
        save_turn(connection, question, answer)
        history = messages + [{"role": "assistant", "content": answer}]


def main():
    parser = argparse.ArgumentParser(description="Stream a Microsoft Foundry chat with metrics.")
    parser.add_argument("--effort", choices=("low", "medium", "high"),
                        help="Reasoning effort for supported deployments")
    args = parser.parse_args()

    with foundry_client() as (client, deployment), closing(open_database()) as connection:
        chat(client, deployment, connection, args.effort)


@contextmanager
def foundry_client():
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
            yield client, deployment


if __name__ == "__main__":
    try:
        main()
    except (EOFError, KeyboardInterrupt):
        print()
    except Exception:
        raise SystemExit("Chat stopped. Check sign-in, deployment and local database access.") from None
