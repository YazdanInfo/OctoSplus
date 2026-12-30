#!/usr/bin/env python3
"""06 — Branding/package, FCM off, calls hidden, update checker off.

TEMPLATE — needs base tree. Targets (era-dependent exact forms):
- applicationId it.octogram.android -> io.github.yazdaninfo.octosplus
  (build.gradle files + AndroidManifest package attrs; do NOT rename
  Java packages org.telegram.* — huge churn, zero benefit)
- App name strings OctoGram/Telegram -> OctoSplus (strings.xml app_name;
  leave in-message text alone)
- FCM: standalone flavor already avoids Play; additionally no-op
  account.registerDevice token registration and remove Firebase
  messaging service entry if present. Notifications = persistent
  connection + foreground service.
- Calls: hide call buttons/entry points (Compat.CALLS=false wiring in
  patch 07); do not delete tgcalls native lib in v1 (build risk),
  just make it unreachable.
- OctoGram update checker: remove/disable its update server calls;
  OctoSplus updates are manual APK installs in v1.
- t.me / telegram.me links: route through Compat link handling
  (resolve username on Splus or plain options), never open Telegram.
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from _common import parse_args

OLD_PACKAGE = "it.octogram.android"
NEW_PACKAGE = "io.github.yazdaninfo.octosplus"


def main():
    tree, apply = parse_args()
    changed = 0
    for pattern in ("**/build.gradle", "**/AndroidManifest.xml"):
        for path in sorted(tree.glob(pattern)):
            if "build/" in str(path):
                continue
            text = path.read_text(encoding="utf-8", errors="replace")
            if OLD_PACKAGE in text:
                print(f"{path.relative_to(tree)}: {OLD_PACKAGE} -> {NEW_PACKAGE}"
                      + ("" if apply else " [dry-run]"))
                changed += 1
                if apply:
                    path.write_text(text.replace(OLD_PACKAGE, NEW_PACKAGE),
                                    encoding="utf-8")
    if changed == 0:
        print(f"No {OLD_PACKAGE} found — package form differs in base; "
              "grep applicationId by hand.")
    print("Hand-patch list (see docstring): app_name strings, FCM "
          "registerDevice no-op, calls entry points (patch 07 flags), "
          "OctoGram update checker off, t.me link routing.")
    print("06 done.")


if __name__ == "__main__":
    main()
