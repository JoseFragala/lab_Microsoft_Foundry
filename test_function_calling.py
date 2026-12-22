import json
import unittest
from types import SimpleNamespace
from unittest.mock import Mock

from function_calling import ask


class InventoryTests(unittest.TestCase):
    def test_inventory_round_trip(self):
        client = Mock()
        items = [SimpleNamespace(type="reasoning", encrypted_content="sample")]
        for product_id in (1001, 1003, 9999):
            items.append(SimpleNamespace(
                type="function_call", name="check_inventory", call_id=str(product_id),
                arguments=json.dumps({"product_id": product_id}),
            ))
        client.responses.create.side_effect = [
            SimpleNamespace(output=items),
            SimpleNamespace(output=[], output_text="Done"),
        ]
        self.assertEqual(ask(client, "model", "Check inventory"), "Done")
        request = client.responses.create.call_args.kwargs
        self.assertFalse(request["store"])
        self.assertEqual(request["input"][1:5], items)
        outputs = request["input"][5:]
        self.assertEqual([o["call_id"] for o in outputs], ["1001", "1003", "9999"])
        results = [json.loads(o["output"]) for o in outputs]
        self.assertEqual(results[0]["stock"], 15)
        self.assertEqual(results[1]["stock"], 0)
        self.assertIn("error", results[2])

    def test_direct_answer(self):
        client = Mock()
        client.responses.create.return_value = SimpleNamespace(output=[], output_text="Hi")
        self.assertEqual(ask(client, "model", "Hello"), "Hi")
        client.responses.create.assert_called_once()
