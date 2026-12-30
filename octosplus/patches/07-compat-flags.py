#!/usr/bin/env python3
"""07 — Install Compat.java + wiring points for feature flags.

Compat.java is final (verdicts from COMPATIBILITY.md). Wiring is a
TEMPLATE: exact UI files differ by base era. This script copies
Compat.java into the tree (with --apply) and reports candidate wiring
files found by name, so entry points can be gated by hand:
  - premium checks      -> Compat.isPremium()
  - stars/gifts UI      -> if (!Compat.STARS) hide
  - wallet entry        -> if (!Compat.GRAM_TON_WALLET) hide
  - call buttons        -> if (!Compat.CALLS) hide
  - stories ring/composer -> if (!Compat.STORIES) hide
  - business settings   -> if (!Compat.BUSINESS) hide
  - boost/giveaway UI   -> if (!Compat.BOOSTS_GIVEAWAYS) hide
  - secret chat entry   -> if (!Compat.SECRET_CHATS) hide
Gate = do not render the entry point; also guard the send/call site.
"""
import shutil
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from _common import parse_args

HERE = Path(__file__).resolve().parent
DEST = "TMessagesProj/src/main/java/org/telegram/messenger/Compat.java"
CANDIDATES = [
    "PremiumPreviewFragment", "Stars", "Gift", "Wallet", "VoIP",
    "Stories", "Business", "Boost", "Giveaway", "SecretChat",
    "Nearby", "Passport", "Transcribe",
]


def main():
    tree, apply = parse_args()
    src = HERE / "Compat.java"
    if not src.exists():
        print("MISSING Compat.java next to this script.")
        raise SystemExit(1)
    print(f"Compat.java -> {DEST}" + ("" if apply else " [dry-run]"))
    if apply:
        dest = tree / DEST
        dest.parent.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(src, dest)
    print("Candidate wiring files in base tree:")
    hits = 0
    for name in CANDIDATES:
        for path in sorted(tree.rglob(f"*{name}*.java")):
            if "build/" in str(path):
                continue
            print(f"  {path.relative_to(tree)}")
            hits += 1
    if hits == 0:
        print("  none by name — grep UI code for premium/stars/call entry points.")
    print("07 done: gate entry points per docstring; flags default to "
          "COMPATIBILITY.md verdicts.")


if __name__ == "__main__":
    main()
