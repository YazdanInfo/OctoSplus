#!/usr/bin/env python3
"""02 — Assert base tree is layer 182. Check-only, changes nothing.

If this fails, the base is the wrong era (see RESEARCH.md): do NOT just
edit the constant — TLRPC schema itself must be layer 182. Pick the
OctoGram/Telegram-Android commit where TLRPC.LAYER == 182.
"""
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from _common import parse_args

TLRPC = "TMessagesProj/src/main/java/org/telegram/tgnet/TLRPC.java"


def main():
    tree, _apply = parse_args()
    path = tree / TLRPC
    if not path.exists():
        print(f"NOT FOUND: {TLRPC}")
        raise SystemExit(1)
    text = path.read_text(encoding="utf-8", errors="replace")
    m = re.search(r"LAYER\s*=\s*(\d+)", text)
    if not m:
        print("LAYER constant not found in TLRPC.java — inspect base tree.")
        raise SystemExit(1)
    layer = int(m.group(1))
    print(f"Base TLRPC.LAYER = {layer}")
    if layer != 182:
        print("WRONG BASE ERA. Need layer 182 tree; aborting before any patch.")
        raise SystemExit(1)
    print("02 done: layer 182 confirmed.")


if __name__ == "__main__":
    main()
