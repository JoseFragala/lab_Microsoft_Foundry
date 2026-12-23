import json

from main import foundry_client
from tools import calculate_total, check_inventory, check_shipping


def tool_schema(function, description, **parameters):
    return {
        "type": "function",
        "name": function.__name__,
        "description": description,
        "parameters": {
            "type": "object",
            "properties": {key: {"type": kind} for key, kind in parameters.items()},
            "required": list(parameters),
            "additionalProperties": False,
        },
        "strict": True,
    }


FUNCTIONS = {
    function.__name__: function
    for function in (check_inventory, check_shipping, calculate_total)
}
TOOLS = [
    tool_schema(check_inventory, "Look up name, stock and unit price by ID.", product_id="integer"),
    tool_schema(check_shipping, "Look up shipping by Brazilian postal code (CEP).", cep="string"),
    tool_schema(
        calculate_total, "Calculate the order subtotal and total including shipping.",
        unit_price="number", quantity="integer", shipping="number",
    ),
]


def ask(client, deployment, question):
    history = [{"role": "user", "content": question}]
    for _ in range(5):
        response = client.responses.create(
            model=deployment,
            instructions=(
                "Use check_inventory for product details and check_shipping for freight. "
                "Use calculate_total with their results for order totals. Never invent data."
            ),
            input=history.copy(),
            tools=TOOLS,
            reasoning={"effort": "low"},
            store=False,
            include=["reasoning.encrypted_content"],
        )
        calls = [item for item in response.output if item.type == "function_call"]
        if not calls:
            return response.output_text

        history.extend(response.output)
        for call in calls:
            if call.name not in FUNCTIONS:
                raise ValueError(f"Unknown tool: {call.name}")
            arguments = json.loads(call.arguments)
            result = FUNCTIONS[call.name](**arguments)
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
