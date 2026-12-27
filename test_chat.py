import unittest
from contextlib import closing, nullcontext, redirect_stdout
from io import StringIO
from types import SimpleNamespace
from unittest.mock import Mock, patch

from database import load_history, open_database, save_turn
from agent import run_agent
from main import chat
from streaming import stream_answer


class ChatTests(unittest.TestCase):
    def run_chat(self, commands, events):
        client = Mock()
        client.responses.create.return_value = nullcontext(events)
        with closing(open_database(":memory:")) as connection:
            save_turn(connection, "First question", "First answer")
            with patch("builtins.input", side_effect=commands), redirect_stdout(StringIO()):
                chat(connection, lambda messages: stream_answer(client, "test", messages))
            return load_history(connection), client

    def test_agent_keeps_only_completed_turns_in_history(self):
        client = Mock()
        call = SimpleNamespace(type="function_call", name="check_inventory",
                               arguments='{"product_id": 1001}', call_id="lookup")
        def completed(output, text=""):
            usage = SimpleNamespace(
                input_tokens=100, output_tokens=20,
                input_tokens_details=SimpleNamespace(cached_tokens=40 if output else 0),
                output_tokens_details=SimpleNamespace(reasoning_tokens=3),
            )
            response = SimpleNamespace(status="completed", output=output, output_text=text, usage=usage)
            return SimpleNamespace(type="response.completed", response=response)

        def delta(text):
            return SimpleNamespace(type="response.output_text.delta", delta=text)

        client.responses.create.side_effect = [
            nullcontext([completed([call])]),
            nullcontext([delta("15 "), delta("units"), completed([], "15 units")]),
            nullcontext([delta("Partial")]),
            nullcontext([completed([], "Yes")]),
        ]
        output = StringIO()
        with closing(open_database(":memory:")) as connection:
            commands = ["Stock?", "Failed turn", "Enough for two?", "sair"]
            with patch("builtins.input", side_effect=commands), redirect_stdout(output):
                chat(connection, lambda messages: run_agent(client, "test", messages))
            rows = load_history(connection)
        self.assertEqual(output.getvalue().count("15 units"), 1)
        self.assertIn("Cached tokens: 40", output.getvalue())
        self.assertIn("Estimated cost: US$ 0.000605", output.getvalue())
        self.assertIn("Estimated cost: US$ 0.000325", output.getvalue())
        self.assertIn("Stream ended without", output.getvalue())
        self.assertTrue(all(req.kwargs["stream"] for req in client.responses.create.call_args_list))
        self.assertEqual([row["content"] for row in rows],
                         ["Stock?", "15 units", "Enough for two?", "Yes"])
        self.assertEqual(client.responses.create.call_args.kwargs["input"], rows[:3])

    def test_stream_uses_history_and_saves_one_turn(self):
        events = [
            SimpleNamespace(type="response.output_text.delta", delta="Hel"),
            SimpleNamespace(type="response.output_text.delta", delta="lo"),
            SimpleNamespace(type="response.completed", response=SimpleNamespace(usage=None)),
        ]
        rows, client = self.run_chat(["Next", "/exit"], events)
        self.assertEqual(client.responses.create.call_args.kwargs["input"], rows[:3])
        self.assertNotIn("reasoning", client.responses.create.call_args.kwargs)
        self.assertEqual(len(rows), 4)
        self.assertEqual(rows[-1], {"role": "assistant", "content": "Hello"})

    def test_interrupted_stream_leaves_history_unchanged(self):
        events = [SimpleNamespace(type="response.output_text.delta", delta="Partial")]
        rows, _ = self.run_chat(["Next", "/exit"], events)
        self.assertEqual(len(rows), 2)

    def test_clear_and_blank_input(self):
        rows, client = self.run_chat([" ", "/clear", "/exit"], [])
        self.assertEqual(rows, [])
        client.responses.create.assert_not_called()

    def test_effort_and_stream_metrics(self):
        usage = SimpleNamespace(
            input_tokens=35, output_tokens=255, total_tokens=290,
            input_tokens_details=SimpleNamespace(cached_tokens=0),
            output_tokens_details=SimpleNamespace(reasoning_tokens=64),
        )
        events = [
            SimpleNamespace(type="response.output_text.delta", delta=""),
            SimpleNamespace(type="response.output_text.delta", delta="First"),
            SimpleNamespace(type="response.output_text.delta", delta=" second"),
            SimpleNamespace(type="response.completed", response=SimpleNamespace(usage=usage)),
        ]
        for effort in ("low", "medium", "high"):
            with self.subTest(effort=effort):
                client = Mock()
                client.responses.create.return_value = nullcontext(events)
                output = StringIO()
                with patch("streaming.time.perf_counter", side_effect=[0, 5.62, 7.067145]), redirect_stdout(output):
                    stream_answer(client, "test", [], effort)
                self.assertEqual(client.responses.create.call_args.kwargs["reasoning"], {"effort": effort})
                for line in (
                    "Total latency: 7.067145s", "Approximate TTFT: 5.62s",
                    "Reasoning tokens: 64", "Cached tokens: 0", "Non-reasoning output tokens: 191",
                    "Input tokens: 35", "Output tokens: 255", "Total tokens: 290", "Effective TPS: 36.08",
                ):
                    self.assertIn(line, output.getvalue())


if __name__ == "__main__":
    unittest.main()
