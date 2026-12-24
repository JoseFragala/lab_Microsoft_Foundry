from contextlib import closing

from agent import run_agent
from database import clear_history, load_history, open_database, save_turn
from foundry import foundry_client


def chat(connection, answer_turn):
    history = load_history(connection)
    print(f"Loaded {len(history)} messages. Type /clear or /exit.")
    while True:
        question = input("You: ").strip()
        if not question:
            continue
        if question.lower() in ("/exit", "sair"):
            return
        if question.lower() in ("/clear", "limpar"):
            clear_history(connection)
            history.clear()
            print("Local history cleared.")
            continue

        messages = history + [{"role": "user", "content": question}]
        try:
            answer = answer_turn(messages)
        except Exception as error:
            print(f"Request failed: {error}")
            continue
        if not answer:
            print("No complete text response. This turn was not saved.")
            continue
        save_turn(connection, question, answer)
        history = messages + [{"role": "assistant", "content": answer}]


def main():
    def answer_turn(messages):
        answer = run_agent(client, deployment, messages)
        print(f"AI: {answer}")
        return answer

    with foundry_client() as (client, deployment), closing(open_database()) as connection:
        chat(connection, answer_turn)


if __name__ == "__main__":
    try:
        main()
    except (EOFError, KeyboardInterrupt):
        print()
    except Exception:
        raise SystemExit("Chat stopped. Check sign-in, deployment and local database access.") from None
