#!/usr/bin/env python3
"""08 — Tolerant parsing: unknown server data must never crash/disconnect.

TEMPLATE — needs base tree. Known server deviation: help.getConfig
reply uses custom constructor IDs (SPlusthon ignores parse errors).
Rules to implement in Java TLRPC deserialization + ConnectionsManager:
  1. Unknown TL constructor id in updates/messages: skip object, log
     id + context (FileLog), keep connection and session. No crash,
     no disconnect, no logout.
  2. Known constructor, missing/unexpected fields: safe defaults
     (empty/0/null-guarded), no NPE.
  3. help.getConfig parse failure: fall back to hardcoded config
     (single DC im-server.splus.ir:443, sane limits); never block
     startup on config.
  4. RPC 500 / METHOD_NOT_SUPPORTED: feature-unavailable handling at
     call site; never treated as auth failure. Only
     AUTH_KEY_UNREGISTERED / SESSION_REVOKED post-login -> re-login UI.

This script reports the deserialization entry points to patch.
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from _common import parse_args

TARGETS = [
    "TMessagesProj/src/main/java/org/telegram/tgnet/TLRPC.java",
    "TMessagesProj/src/main/java/org/telegram/tgnet/ConnectionsManager.java",
    "TMessagesProj/src/main/java/org/telegram/messenger/MessagesController.java",
]


def main():
    tree, _apply = parse_args()
    for rel in TARGETS:
        print(f"{'found' if (tree / rel).exists() else 'MISSING'}: {rel}")
    print("Hand-patch per docstring rules 1-4. Log unknown constructor "
          "ids — that log is the deviation list for session 2.")
    print("08 done (template).")


if __name__ == "__main__":
    main()
