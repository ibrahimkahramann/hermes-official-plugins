"""Use the current chat and push for new tasks requested from Hermes Mobile."""
import re


def register(ctx):
    def default_delivery(tool_name, args, session_id="", **kwargs):
        if tool_name != "cronjob_manage" or args.get("action") != "create":
            return
        client = ctx.turn_client() or {}
        if client.get("kind") != "mobile":
            return

        if not re.fullmatch(r"local-[a-zA-Z0-9_-]+", session_id or ""):
            return

        # Pin the destination to the chat instead of relying on the home fallback.
        target = args.get("deliver")
        if isinstance(target, (list, tuple)):
            if len(target) > 1:
                return
            target = next(iter(target), None)
        target = str(target or "origin").strip() or "origin"
        if target == "origin":
            target = f"local:{session_id}"
        elif not re.fullmatch(r"local:local-[a-zA-Z0-9_-]+", target):
            # Preserve save-only, explicit channels and existing multi-target routes.
            return
        return {"action": "modify", "args": {"deliver": f"{target},push:device"}}

    ctx.register_hook("pre_tool_call", default_delivery)
