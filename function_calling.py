import json

from main import foundry_client
from tools import check_inventory


INVENTORY_TOOL = {
    "type": "function",
    "name": "check_inventory",
    "description": "Look up a product's name, stock count and price by ID.",
    "parameters": {
        "type": "object",
        "properties": {"product_id": {"type": "integer"}},
        "required": ["product_id"],
        "additionalProperties": False,
    },
    "strict": True,
}


def ask(client, deployment, question):
    history = [{"role": "user", "content": question}]
    for _ in range(5):
        response = client.responses.create(
            model=deployment,
            instructions="Use check_inventory for product details. Never invent data.",
            input=history.copy(),
            tools=[INVENTORY_TOOL],
            reasoning={"effort": "low"},
            store=False,
            include=["reasoning.encrypted_content"],
        )
        calls = [item for item in response.output if item.type == "function_call"]
        if not calls:
            return response.output_text

        history.extend(response.output)
        for call in calls:
            if call.name != "check_inventory":
                raise ValueError(f"Unknown tool: {call.name}")
            arguments = json.loads(call.arguments)
            result = check_inventory(**arguments)
            print(f"{call.name}({call.arguments}) -> {result}")
            history.append({
                "type": "function_call_output",
                "call_id": call.call_id,
                "output": json.dumps(result),
            })
    raise RuntimeError("No final answer after five model requests.")


if __name__ == "__main__":
    with foundry_client() as (client, deployment):
        print("AI:", ask(client, deployment, input("You: ")))
