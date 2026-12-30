#!/usr/bin/env python3
"""Apply OctoSplus patches to a layer-182 OctoGram/Telegram-Android tree.

Usage (on the VPS, NOT in the Muse environment):
    python3 apply_patches.py /path/to/base-tree          # dry-run
    python3 apply_patches.py /path/to/base-tree --apply  # write changes

Runs patch scripts 01..11 in order. Stops at first failure and prints
which file/pattern was not found, so the template can be finalized
against the real tree instead of guessing.
"""
import subprocess
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
ORDER = [
    "01-buildvars.py",
    "02-layer-182.py",
    "03-dc-addresses.py",
    "04-rsa-keys.py",
    "05-transport.py",
    "06-branding-fcm-calls.py",
    "07-compat-flags.py",
    "08-tolerant-parsing.py",
    "09-entity-mapping.py",
    "10-login-quirks.py",
    "11-fonts.py",
]


def main() -> int:
    if len(sys.argv) < 2:
        print(__doc__)
        return 2
    tree = sys.argv[1]
    apply = "--apply" in sys.argv[2:]
    for name in ORDER:
        script = HERE / name
        if not script.exists():
            print(f"MISSING patch script: {name}")
            return 1
        print(f"\n=== {name} ({'APPLY' if apply else 'dry-run'}) ===")
        cmd = [sys.executable, str(script), tree] + (["--apply"] if apply else [])
        result = subprocess.run(cmd)
        if result.returncode != 0:
            print(f"\nSTOPPED at {name} (exit {result.returncode}). "
                  "Fix the template against the real tree; do not force it.")
            return result.returncode
    print("\nAll patches " + ("applied." if apply else "dry-run OK. Re-run with --apply."))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
