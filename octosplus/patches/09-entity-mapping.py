#!/usr/bin/env python3
"""09 — Rich-text entity mapping: text is sacred, formatting degrades.

TEMPLATE — needs base tree. Mapping table: COMPATIBILITY.md §3.
Implementation points (era-dependent names):
  - MessageObject / ChatMessageCell entity rendering: unknown entity
    type -> strip entity, keep underlying text.
  - Custom emoji: document resolves -> render; else alt text plain.
  - Message effect / paid media / gift / Stars service message:
    plain message / locked placeholder / plain service text.
  - Expandable blockquote -> regular blockquote.
  - Composer (ChatActivityEnterView): only 182 entities offered
    (bold/italic/underline/strike/code/pre/blockquote/spoiler/link/
    mention/hashtag); custom-emoji + effect pickers gated by Compat.
Never drop message text because an entity is unsupported.
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from _common import parse_args

CANDIDATES = ["MessageObject", "ChatMessageCell", "ChatActivityEnterView",
              "MediaDataController", "Emoji"]


def main():
    tree, _apply = parse_args()
    for name in CANDIDATES:
        hits = [p for p in sorted(tree.rglob(f"{name}.java"))
                if "build/" not in str(p)]
        for p in hits:
            print(f"entity patch candidate: {p.relative_to(tree)}")
        if not hits:
            print(f"not found by name: {name}.java (grep entity rendering)")
    print("09 done (template): implement COMPATIBILITY.md §3 mapping.")
