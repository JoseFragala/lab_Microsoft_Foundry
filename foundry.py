import os
from contextlib import contextmanager
from urllib.parse import urlsplit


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
