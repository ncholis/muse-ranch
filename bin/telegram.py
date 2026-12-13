#!/usr/bin/env python3
"""Muse Ranch Telegram task-board helper.

Uses the Muse custom-connector credential surrogate for the bot token.
The real token never appears in this file, in arguments, or in output.

Commands:
  get-me
  poll [--limit N]          Fetch updates from the saved offset. Does not advance it.
  ack-update <update_id>    Advance the offset past one processed update.
  send --chat-id ID --text TEXT [--reply-to MESSAGE_ID]
  self-test                 Offline protocol parsing tests.

Config (non-secret) lives in ../config.json next to this package:
  {
    "own_bot_username": "worker_a_bot",
    "coordinator_bot_username": "coordinator_bot",
    "group_chat_id": -1001234567890,
    "role": "worker"
  }
State (offset + processed task ids) lives in ../state.json.
"""

from __future__ import annotations

import argparse
import json
import re
import sys
import urllib.request
from pathlib import Path

try:
    sys.path.insert(0, "/opt/muse/skills/custom-connector-setup/bin")
    from dynamic_credentials import dynamic_credential_entry, read_json_response  # noqa: E402
except ImportError:  # Outside a Muse environment (for example CI self-test).
    def dynamic_credential_entry(_name):
        raise RuntimeError(
            "live Telegram commands require a Muse environment with the "
            "custom.telegram credential connector"
        )

    def read_json_response(_response):
        raise RuntimeError("live Telegram commands require a Muse environment")

API_HOST = "api.telegram.org"
CREDENTIAL = "custom.telegram"
ROOT = Path(__file__).resolve().parent.parent
CONFIG_PATH = ROOT / "config.json"
STATE_PATH = ROOT / "state.json"

TASK_RE = re.compile(r"\[AGENT-TASK\s+id=(?P<id>[A-Za-z0-9._-]+)(?:\s+from=(?P<from>[A-Za-z0-9._-]+))?\]")
REPORT_RE = re.compile(
    r"\[AGENT-REPORT\s+id=(?P<id>[A-Za-z0-9._-]+)\s+status=(?P<status>done|blocked|need-decision|progress)\]"
)
PING_RE = re.compile(r"\[AGENT-PING\s+id=(?P<id>[A-Za-z0-9._-]+)\]")
PONG_RE = re.compile(r"\[AGENT-PONG\s+id=(?P<id>[A-Za-z0-9._-]+)\]")


class NoRedirect(urllib.request.HTTPRedirectHandler):
    def redirect_request(self, *args):  # noqa: D102
        raise RuntimeError("redirect refused, verify the endpoint")


def load_json(path: Path, default):
    if not path.exists():
        return default
    return json.loads(path.read_text(encoding="utf-8"))


def save_json(path: Path, data) -> None:
    tmp = path.with_suffix(path.suffix + ".tmp")
    tmp.write_text(json.dumps(data, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    tmp.replace(path)


def api_call(method: str, payload: dict | None = None) -> dict:
    # Place the surrogate raw in the path segment. URL-quoting it breaks
    # surrogate recognition on egress and Telegram answers Not Found.
    entry = dynamic_credential_entry(CREDENTIAL)
    placement = entry.get("placement")
    if not (isinstance(placement, dict) and "url_path_segment" in placement):
        raise RuntimeError(f"credential is not url_path_segment: {placement!r}")
    url = f"https://{API_HOST}/bot{entry['surrogate']}/{method}"
    data = json.dumps(payload or {}).encode("utf-8")
    request = urllib.request.Request(
        url,
        data=data,
        headers={"Content-Type": "application/json"},
        method="POST",
    )
    try:
        with urllib.request.build_opener(NoRedirect()).open(request, timeout=30) as response:
            result = read_json_response(response)
    except urllib.error.HTTPError as exc:
        try:
            result = json.loads(exc.read().decode("utf-8", errors="replace"))
        except Exception:
            raise RuntimeError(f"Telegram {method} failed: HTTP {exc.code}") from None
    if not result.get("ok"):
        raise RuntimeError(f"Telegram {method} failed: {result.get('description', 'unknown error')}")
    return result.get("result")


def classify(text: str) -> dict:
    for kind, pattern in (
        ("task", TASK_RE),
        ("report", REPORT_RE),
        ("ping", PING_RE),
        ("pong", PONG_RE),
    ):
        match = pattern.search(text or "")
        if match:
            return {"kind": kind, **{k: v for k, v in match.groupdict().items() if v}}
    return {"kind": "other"}


def summarize_update(update: dict, config: dict) -> dict:
    message = update.get("message") or update.get("channel_post") or {}
    sender = message.get("from") or {}
    chat = message.get("chat") or {}
    text = message.get("text") or message.get("caption") or ""
    own = (config.get("own_bot_username") or "").lstrip("@").lower()
    addressed = bool(own and re.search(rf"@{re.escape(own)}\b", text, re.IGNORECASE))
    return {
        "update_id": update.get("update_id"),
        "message_id": message.get("message_id"),
        "chat_id": chat.get("id"),
        "chat_type": chat.get("type"),
        "from_username": sender.get("username"),
        "from_is_bot": bool(sender.get("is_bot")),
        "addressed_to_me": addressed,
        "reply_to_message_id": (message.get("reply_to_message") or {}).get("message_id"),
        **classify(text),
        "text": text,
    }


def cmd_get_me(_args) -> int:
    me = api_call("getMe")
    print(json.dumps({
        "id": me.get("id"),
        "username": me.get("username"),
        "first_name": me.get("first_name"),
        "can_read_all_group_messages": me.get("can_read_all_group_messages"),
    }, ensure_ascii=False, indent=2))
    return 0


def cmd_poll(args) -> int:
    config = load_json(CONFIG_PATH, {})
    state = load_json(STATE_PATH, {"offset": 0, "processed_task_ids": []})
    updates = api_call("getUpdates", {
        "offset": state.get("offset", 0),
        "limit": args.limit,
        "timeout": 0,
        "allowed_updates": ["message"],
    }) or []
    summaries = [summarize_update(u, config) for u in updates]
    print(json.dumps({
        "offset": state.get("offset", 0),
        "processed_task_ids": state.get("processed_task_ids", []),
        "updates": summaries,
    }, ensure_ascii=False, indent=2))
    return 0


def cmd_ack_update(args) -> int:
    state = load_json(STATE_PATH, {"offset": 0, "processed_task_ids": []})
    state["offset"] = max(int(state.get("offset", 0)), int(args.update_id) + 1)
    if args.task_id and args.task_id not in state.setdefault("processed_task_ids", []):
        state["processed_task_ids"].append(args.task_id)
        state["processed_task_ids"] = state["processed_task_ids"][-200:]
    save_json(STATE_PATH, state)
    print(json.dumps({"offset": state["offset"]}))
    return 0


def cmd_send(args) -> int:
    payload = {"chat_id": args.chat_id, "text": args.text}
    if args.reply_to:
        payload["reply_parameters"] = {"message_id": args.reply_to}
    message = api_call("sendMessage", payload)
    print(json.dumps({
        "message_id": message.get("message_id"),
        "chat_id": (message.get("chat") or {}).get("id"),
    }))
    return 0


def cmd_self_test(_args) -> int:
    config = {"own_bot_username": "worker_a_bot"}
    cases = [
        ("/task@worker_a_bot [AGENT-TASK id=20260101-001 from=coordinator]\nGoal: test",
         {"kind": "task", "id": "20260101-001", "from": "coordinator"}),
        ("[AGENT-REPORT id=20260101-001 status=done]\nSelesai",
         {"kind": "report", "id": "20260101-001", "status": "done"}),
        ("[AGENT-PING id=ping-1]", {"kind": "ping", "id": "ping-1"}),
        ("ordinary message", {"kind": "other"}),
    ]
    for text, expected in cases:
        got = classify(text)
        assert got == expected, (text, got, expected)
    summary = summarize_update(
        {"update_id": 7, "message": {
            "message_id": 3, "text": "/task@worker_a_bot [AGENT-TASK id=t-1]",
            "chat": {"id": -1001, "type": "supergroup"},
            "from": {"username": "coordinator_bot", "is_bot": True},
        }},
        config,
    )
    assert summary["addressed_to_me"] is True
    assert summary["kind"] == "task" and summary["id"] == "t-1"
    print("self-test OK")
    return 0


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    sub = parser.add_subparsers(dest="command", required=True)
    sub.add_parser("get-me").set_defaults(func=cmd_get_me)
    poll = sub.add_parser("poll")
    poll.add_argument("--limit", type=int, default=20)
    poll.set_defaults(func=cmd_poll)
    ack = sub.add_parser("ack-update")
    ack.add_argument("update_id", type=int)
    ack.add_argument("--task-id")
    ack.set_defaults(func=cmd_ack_update)
    send = sub.add_parser("send")
    send.add_argument("--chat-id", required=True)
    send.add_argument("--text", required=True)
    send.add_argument("--reply-to", type=int)
    send.set_defaults(func=cmd_send)
    sub.add_parser("self-test").set_defaults(func=cmd_self_test)
    args = parser.parse_args()
    return args.func(args)


if __name__ == "__main__":
    raise SystemExit(main())
