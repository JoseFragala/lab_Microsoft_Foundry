def check_inventory(product_id: int):
    """Look up a product in the sample inventory by ID."""
    products = {
        1001: {"name": "Upright Freezer", "stock": 15, "price": 2999.90},
        1002: {"name": "Industrial Oven", "stock": 8, "price": 3499.90},
        1003: {"name": "Electric Fryer", "stock": 0, "price": 899.90},
    }
    return products.get(product_id, {"error": "Product not found"})


def check_shipping(cep: str):
    rates = {"14805429": 49.90, "14015000": 89.90, "01001000": 129.90}
    if not isinstance(cep, str):
        raise ValueError("Expected a string CEP")
    cep = cep.replace("-", "")
    if cep not in rates:
        return {"error": "Shipping unavailable for this CEP"}
    return {"cep": cep, "shipping": rates[cep]}


def calculate_total(unit_price: float, quantity: int, shipping: float):
    subtotal = unit_price * quantity
    return {
        "subtotal": round(subtotal, 2),
        "shipping": shipping,
        "total": round(subtotal + shipping, 2),
    }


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


if __name__ == "__main__":
    for product_id in (1001, 1003, 9999):
        print(product_id, check_inventory(product_id))
