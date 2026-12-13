#!/usr/bin/env python3
"""Muse Ranch signal-bell helper (GitHub public flag repo).

The bell is a flag file in a public GitHub repo, one per account:
  signal/coordinator.txt, signal/worker-a.txt, ...
Content is only a marker such as "task:20260101-001:<nonce>".
Task content stays in the private Telegram group.

Commands:
  ring --owner <github-owner> --repo muse-ranch-signal --channel worker-a --message task:<id>
  read --owner <github-owner> --repo muse-ranch-signal --channel worker-a

Ringing writes the flag file under ~/workspace/muse-ranch-signal/ and pushes it
with the GitHub connector's push-files command.
"""

from __future__ import annotations

import argparse
import json
import secrets
import subprocess
import time
import urllib.request
from pathlib import Path

FLAG_ROOT = Path.home() / "workspace" / "muse-ranch-signal"


def flag_path(channel: str) -> Path:
    return FLAG_ROOT / "signal" / f"{channel}.txt"


def ring(owner: str, repo: str, channel: str, message: str) -> str:
    value = f"{message}:{int(time.time())}:{secrets.token_hex(4)}"
    path = flag_path(channel)
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(value + "\n", encoding="utf-8")
    manifest = FLAG_ROOT / ".paths"
    manifest.write_bytes(f"signal/{channel}.txt".encode() + b"\0")
    subprocess.run(
        [
            "/opt/hatch/bin/github", "push-files",
            "--owner", owner,
            "--repo", repo,
            "--branch", "main",
            "--message", f"signal {channel} {message}",
            "--source-dir", str(FLAG_ROOT),
            "--paths-file", str(manifest),
        ],
        check=True,
    )
    return value


def read(owner: str, repo: str, channel: str) -> str:
    # Raw URL with a cache-busting query: the API endpoint rate-limits
    # unauthenticated reads, and the plain raw URL caches for 300s.
    url = f"https://raw.githubusercontent.com/{owner}/{repo}/main/signal/{channel}.txt?x={int(time.time())}"
    request = urllib.request.Request(url)
    try:
        with urllib.request.urlopen(request, timeout=15) as response:
            return response.read().decode("utf-8").strip()
    except urllib.error.HTTPError as exc:
        if exc.code == 404:
            return ""
        raise


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    sub = parser.add_subparsers(dest="command", required=True)
    for name in ("ring", "read"):
        cmd = sub.add_parser(name)
        cmd.add_argument("--owner", required=True)
        cmd.add_argument("--repo", default="muse-ranch-signal")
        cmd.add_argument("--channel", required=True)
        if name == "ring":
            cmd.add_argument("--message", required=True)
    args = parser.parse_args()

    if args.command == "ring":
        print(json.dumps({"value": ring(args.owner, args.repo, args.channel, args.message)}))
    else:
        print(json.dumps({"value": read(args.owner, args.repo, args.channel)}))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
