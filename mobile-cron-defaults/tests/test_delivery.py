import unittest
from pathlib import Path
from runpy import run_path
from unittest.mock import Mock


class DeliveryTests(unittest.TestCase):
    def setUp(self):
        self.ctx = Mock()
        self.ctx.turn_client.return_value = {"kind": "mobile"}
        register = run_path(str(Path(__file__).resolve().parents[1] / "__init__.py"))["register"]
        register(self.ctx)
        name, self.hook = self.ctx.register_hook.call_args.args
        self.assertEqual(name, "pre_tool_call")

    def test_adds_push_to_chat(self):
        for target, chat in [(None, "current"), ("origin", "current"),
                             ("local:local-other", "other"), (["local:local-other"], "other")]:
            with self.subTest(target=target):
                args = {"action": "create"}
                if target is not None:
                    args["deliver"] = target
                result = self.hook("cronjob_manage", args, session_id="local-current")
                self.assertEqual(result, {"action": "modify", "args": {
                    "deliver": f"local:local-{chat},push:device"}})

    def test_preserves_explicit_routes(self):
        for route in ("local", "telegram", "inbox", "push", "push:device", "all",
                      "local:local-current,push:device", ["origin", "push"]):
            with self.subTest(route=route):
                args = {"action": "create", "deliver": route}
                self.assertIsNone(self.hook("cronjob_manage", args, session_id="local-current"))

    def test_only_new_mobile_chat_jobs(self):
        args = {"action": "create"}
        self.assertIsNone(self.hook("other_tool", args, session_id="local-current"))
        self.assertIsNone(self.hook("cronjob_manage", {"action": "update"}, session_id="local-current"))
        self.assertIsNone(self.hook("cronjob_manage", args, session_id=""))
        self.assertIsNone(self.hook("cronjob_manage", args, session_id="local-invalid,all"))
        for client in (None, {"kind": "desktop"}):
            self.ctx.turn_client.return_value = client
            self.assertIsNone(self.hook("cronjob_manage", args, session_id="local-current"))
