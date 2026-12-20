import unittest
from contextlib import closing, nullcontext, redirect_stdout
from io import StringIO
from types import SimpleNamespace
from unittest.mock import Mock, patch

from database import load_history, open_database, save_turn
from main import chat


class ChatTests(unittest.TestCase):
    def run_chat(self, commands, events):
        client = Mock()
        client.responses.create.return_value = nullcontext(events)
        with closing(open_database(":memory:")) as connection:
            save_turn(connection, "First question", "First answer")
            with patch("builtins.input", side_effect=commands), redirect_stdout(StringIO()):
                chat(client, "test", connection)
            return load_history(connection), client

    def test_stream_uses_history_and_saves_one_turn(self):
        events = [
            SimpleNamespace(type="response.output_text.delta", delta="Hel"),
            SimpleNamespace(type="response.output_text.delta", delta="lo"),
            SimpleNamespace(type="response.completed"),
        ]
        rows, client = self.run_chat(["Next", "/exit"], events)
        self.assertEqual(client.responses.create.call_args.kwargs["input"], rows[:3])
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


if __name__ == "__main__":
    unittest.main()
