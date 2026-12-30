#!/usr/bin/env python3
"""03 — DC addresses: every DC -> im-server.splus.ir:443.

TEMPLATE — needs base tree to finalize. In Telegram Android the default
DC table lives in native tgnet (jni/tgnet/ConnectionsManager.cpp and/or
Datacenter.cpp, exact form varies by era: hardcoded IP strings, port 443).
SPlusthon maps ALL DC ids 1-8 to the single host im-server.splus.ir:443;
DC ids are logical only. Also disable Telegram's DNS-config fallback
(MozillaDnsLoadTask / dns config domains) so the client never resolves
Telegram DCs.

This script: (a) reports every hardcoded Telegram DC IP/hostname it finds
in tgnet sources, (b) with --apply replaces known Telegram DC IPs with
the Splus host ONLY where the surrounding code is a plain address string.
Anything it cannot safely rewrite is listed for hand-patching — during
the VPS hour, hand-patch from this report; do not guess.
"""
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from _common import parse_args

SPLUS_HOST = "im-server.splus.ir"
SPLUS_PORT = 443
# Well-known Telegram production DC IPs (era-dependent; report-only list).
TG_DC_IPS = [
    "149.154.175.50", "149.154.167.51", "149.154.175.100",
    "149.154.167.91", "149.154.171.5", "149.154.167.40",
    "149.154.175.53", "149.154.167.92", "91.108.56.130",
    "91.108.56.158", "91.108.56.165", "95.161.76.100",
]
TG_HOSTS = ["telegram.org", "dns.google", "mozilla.cloudflare-dns.com"]


def main():
    tree, apply = parse_args()
    tgnet = tree / "TMessagesProj/jni/tgnet"
    if not tgnet.exists():
        print(f"NOT FOUND: {tgnet} — locate tgnet in base tree first.")
        raise SystemExit(1)
    hits = []
    for path in sorted(tgnet.rglob("*")):
        if path.suffix not in {".cpp", ".h", ".c"}:
            continue
        text = path.read_text(encoding="utf-8", errors="replace")
        for ip in TG_DC_IPS:
            if ip in text:
                hits.append((path.relative_to(tree), ip))
    if not hits:
        print("No known Telegram DC IPs found in tgnet — DC table form "
              "differs in this base; inspect ConnectionsManager.cpp / "
              "Datacenter.cpp by hand and point all DCs to "
              f"{SPLUS_HOST}:{SPLUS_PORT}.")
    for rel, ip in hits:
        print(f"DC IP {ip} in {rel} -> replace with {SPLUS_HOST} "
              f"(port {SPLUS_PORT}), all DC ids same host")
        if apply:
            p = tree / rel
            p.write_text(p.read_text(encoding="utf-8", errors="replace")
                         .replace(f'"{ip}"', f'"{SPLUS_HOST}"'),
                         encoding="utf-8")
    # DNS-config fallback: report, hand-disable (form varies by era).
    for path in sorted(tree.rglob("*Dns*.java")):
        print(f"DNS fallback candidate (disable Telegram config fetch): "
              f"{path.relative_to(tree)}")
    print("03 done (report above = hand-patch list where noted).")


if __name__ == "__main__":
    main()
