import json

from main import foundry_client
from tools import FUNCTIONS, TOOLS

MAX_ITERATIONS = 10


def execute_tool(call):
    if call.name not in FUNCTIONS:
        return {"error": "Unauthorized tool"}
    try:
        arguments = json.loads(call.arguments)
        return FUNCTIONS[call.name](**arguments)
    except (ValueError, TypeError):
        return {"error": "Invalid arguments"}


def ask(client, deployment, question):
    history = [{"role": "user", "content": question}]
    for iteration in range(MAX_ITERATIONS):
        print(f"--- Iteration {iteration + 1} ---")
        response = client.responses.create(
            model=deployment,
            instructions=(
                "Use check_inventory for product details and check_shipping for freight. "
                "Check availability before calculating a purchase. "
                "Use calculate_total with their results for order totals. Never invent data."
            ),
            input=history.copy(),
            tools=TOOLS,
            reasoning={"effort": "low"},
            store=False,
            include=["reasoning.encrypted_content"],
        )
        if response.status != "completed":
            raise RuntimeError(f"Response not completed: {response.status}")
        calls = [item for item in response.output if item.type == "function_call"]
        if not calls:
            return response.output_text

        history.extend(response.output)
        for call in calls:
            result = execute_tool(call)
            print(f"{call.name}({call.arguments}) -> {result}")
            history.append({
                "type": "function_call_output",
                "call_id": call.call_id,
                "output": json.dumps(result, ensure_ascii=False),
            })
    raise RuntimeError(f"No final answer after {MAX_ITERATIONS} model requests.")


if __name__ == "__main__":
    with foundry_client() as (client, deployment):
        print("AI:", ask(client, deployment, input("You: ")))
