import json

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


def stream_response(client, deployment, history):
    started = False
    with client.responses.create(
        model=deployment,
        instructions=(
            "You are a sales assistant. Use check_inventory for product details and check_shipping for freight. "
            "Check availability before calculating a purchase. "
            "Use calculate_total with their results for order totals. Never invent data."
        ),
        input=history.copy(),
        tools=TOOLS,
        reasoning={"effort": "low"},
        store=False,
        include=["reasoning.encrypted_content"],
        stream=True,
    ) as stream:
        try:
            for event in stream:
                if event.type == "response.output_text.delta" and event.delta:
                    if not started:
                        print("AI: ", end="")
                        started = True
                    print(event.delta, end="", flush=True)
                elif event.type == "response.completed":
                    if not started and event.response.output_text:
                        print("AI:", event.response.output_text)
                    return event.response
                elif event.type in {"response.failed", "response.incomplete", "error"}:
                    raise RuntimeError(f"Generation failed: {event.type}")
        finally:
            if started:
                print()
    raise RuntimeError("Stream ended without a completed response.")


def run_agent(client, deployment, messages) -> str:
    """Keep tool calls and reasoning local to this turn."""
    history = messages.copy()
    for iteration in range(MAX_ITERATIONS):
        print(f"--- Iteration {iteration + 1} ---")
        response = stream_response(client, deployment, history)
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
