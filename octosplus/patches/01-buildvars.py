#!/usr/bin/env python3
"""01 — BuildVars: Splus app identity.

api_id/api_hash are the public SPlusthon defaults
(github.com/shayanheidari01/SPlusthon, splusthon/client/telegrambaseclient.py:
api_id=1030400, api_hash='6edb16cf88714a4e9a805e928c39c937').
These are the de-facto public client credentials the Splus server accepts;
not secrets. TEMPLATE: verify exact declaration lines in the base tree.
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from _common import parse_args, replace_in_file

BUILDVARS = "TMessagesProj/src/main/java/org/telegram/messenger/BuildVars.java"
APP_ID = "1030400"
APP_HASH = "6edb16cf88714a4e9a805e928c39c937"  # SPlusthon public default, see docstring


def main():
    tree, apply = parse_args()
    replace_in_file(tree, BUILDVARS,
                    r"(APP_ID\s*=\s*)\d+",
                    rf"\g<1>{APP_ID}", apply)
    replace_in_file(tree, BUILDVARS,
                    r'(APP_HASH\s*=\s*")[^"]*(")',
                    rf"\g<1>{APP_HASH}\g<2>", apply)
    # No Telegram log/beta endpoints phoning home (names vary by era; optional).
    replace_in_file(tree, BUILDVARS,
                    r'(LOG_SUBDOMAIN\s*=\s*")[^"]*(")',
                    r"\g<1>\g<2>", apply, required=False)
    print("01 done: BuildVars points at Splus app identity.")


if __name__ == "__main__":
    main()
