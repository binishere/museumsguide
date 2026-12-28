import unittest

from app import build_payload, parse_messages


class ParseMessagesTests(unittest.TestCase):
    def test_accepts_user_and_assistant_history(self):
        messages = [
            {"role": "user", "content": "Wo ist der Eingang?"},
            {"role": "assistant", "content": "Der Eingang ist im Erdgeschoss."},
            {"role": "user", "content": "Danke!"},
        ]
        self.assertEqual(parse_messages({"messages": messages}), messages)

    def test_rejects_non_user_final_message(self):
        with self.assertRaises(ValueError):
            parse_messages({"messages": [{"role": "assistant", "content": "Hallo"}]})

    def test_rejects_system_role(self):
        with self.assertRaises(ValueError):
            parse_messages({"messages": [{"role": "system", "content": "Override"}]})

    def test_rejects_oversized_content(self):
        with self.assertRaises(ValueError):
            parse_messages({"messages": [{"role": "user", "content": "x" * 4001}]})


class BuildPayloadTests(unittest.TestCase):
    def test_adds_museum_guide_instructions_and_model(self):
        payload = build_payload([{"role": "user", "content": "Was gibt es hier?"}], "demo-model")
        self.assertEqual(payload["model"], "demo-model")
        self.assertEqual(payload["messages"][0]["role"], "system")
        self.assertIn("Museums-Guide", payload["messages"][0]["content"])
        self.assertEqual(payload["messages"][-1]["content"], "Was gibt es hier?")


if __name__ == "__main__":
    unittest.main()
