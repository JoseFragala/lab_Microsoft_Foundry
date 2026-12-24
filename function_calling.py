"""Single-question teaching example without chat history or SQLite."""

from agent import run_agent
from foundry import foundry_client


def ask(client, deployment, question):
    return run_agent(client, deployment, [{"role": "user", "content": question}])


if __name__ == "__main__":
    with foundry_client() as (client, deployment):
        print("AI:", ask(client, deployment, input("You: ")))
