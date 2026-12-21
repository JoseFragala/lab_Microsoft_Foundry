def check_inventory(product_id: int):
    """Look up a product in the sample inventory by ID."""
    products = {
        1001: {"name": "Upright Freezer", "stock": 15, "price": 2999.90},
        1002: {"name": "Industrial Oven", "stock": 8, "price": 3499.90},
        1003: {"name": "Electric Fryer", "stock": 0, "price": 899.90},
    }
    return products.get(product_id, {"error": "Product not found"})


if __name__ == "__main__":
    for product_id in (1001, 1003, 9999):
        print(product_id, check_inventory(product_id))
