import json
import unittest
from contextlib import nullcontext
from types import SimpleNamespace
from unittest.mock import Mock

from function_calling import ask


def completed_stream(output, output_text=""):
    response = SimpleNamespace(status="completed", output=output, output_text=output_text)
    return nullcontext([SimpleNamespace(type="response.completed", response=response)])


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
            completed_stream(items),
            completed_stream([], output_text="Done"),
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
        client.responses.create.return_value = completed_stream([], output_text="Hi")
        self.assertEqual(ask(client, "model", "Hello"), "Hi")
        client.responses.create.assert_called_once()

    def test_shipping_and_total(self):
        client = Mock()
        shipping = SimpleNamespace(
            type="function_call", name="check_shipping", call_id="shipping",
            arguments=json.dumps({"cep": "01001-000"}),
        )
        total = SimpleNamespace(
            type="function_call", name="calculate_total", call_id="total",
            arguments=json.dumps({"unit_price": 2999.90, "quantity": 2, "shipping": 129.90}),
        )
        client.responses.create.side_effect = [
            completed_stream([shipping]),
            completed_stream([total]),
            completed_stream([], output_text="Done"),
        ]
        self.assertEqual(ask(client, "model", "Quote with shipping"), "Done")
        history = client.responses.create.call_args.kwargs["input"]
        self.assertEqual(json.loads(history[2]["output"]), {"cep": "01001000", "shipping": 129.90})
        self.assertEqual(json.loads(history[4]["output"]), {
            "subtotal": 5999.80, "shipping": 129.90, "total": 6129.70,
        })

    def test_tool_errors_are_returned_to_model(self):
        client = Mock()
        calls = [
            SimpleNamespace(type="function_call", name=name, arguments=args, call_id=str(i))
            for i, (name, args) in enumerate([
                ("unknown", "{}"), ("check_inventory", "{"), ("check_shipping", '{"cep": 123}'),
            ])
        ]
        client.responses.create.side_effect = [
            completed_stream(calls),
            completed_stream([], output_text="Retry"),
        ]
        self.assertEqual(ask(client, "model", "Quote"), "Retry")
        outputs = client.responses.create.call_args.kwargs["input"][-3:]
        self.assertEqual([item["call_id"] for item in outputs], ["0", "1", "2"])
        self.assertEqual([json.loads(item["output"])["error"] for item in outputs],
                         ["Unauthorized tool", "Invalid arguments", "Invalid arguments"])

    def test_incomplete_response_stops_loop(self):
        client = Mock()
        client.responses.create.return_value = nullcontext([SimpleNamespace(type="response.incomplete")])
        with self.assertRaisesRegex(RuntimeError, "incomplete"):
            ask(client, "model", "Quote")
        client.responses.create.assert_called_once()

    def test_iteration_limit(self):
        client = Mock()
        call = SimpleNamespace(type="function_call", name="check_inventory",
                               arguments='{"product_id": 1001}', call_id="inventory")
        client.responses.create.return_value = completed_stream([call])
        with self.assertRaisesRegex(RuntimeError, "10 model requests"):
            ask(client, "model", "Quote")
        self.assertEqual(client.responses.create.call_count, 10)
