#!/usr/bin/env python3
"""04 — RSA keys: Telegram keys out, Soroush keys in.

Keys: patches/splus-rsa-keys.pem (20 public keys copied from public
SPlusthon repo, splusthon/crypto/rsa.py, "from Soroush JS client").
Fingerprint = last 8 bytes of SHA1(serialized n + serialized e),
same scheme as Telegram.

TEMPLATE — needs base tree. Native tgnet stores server keys in the
handshake code (jni/tgnet/Handshake.cpp and/or ConnectionsManager.cpp,
era-dependent form: PEM strings or modulus/exponent byte arrays).
This script locates candidate files containing 'BEGIN RSA PUBLIC KEY'
or known Telegram key material and reports them; the actual swap is a
hand-patch during the VPS hour using splus-rsa-keys.pem, because the
storage form must match the base era exactly. Do not leave any
Telegram key in the table: handshake must only offer Soroush keys.
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from _common import parse_args

HERE = Path(__file__).resolve().parent


def main():
    tree, _apply = parse_args()
    keys_file = HERE / "splus-rsa-keys.pem"
    if not keys_file.exists():
        print("MISSING splus-rsa-keys.pem next to this script.")
        raise SystemExit(1)
    n = keys_file.read_text().count("BEGIN RSA PUBLIC KEY")
    print(f"Soroush public keys ready: {n}")
    tgnet = tree / "TMessagesProj/jni/tgnet"
    if not tgnet.exists():
        print(f"NOT FOUND: {tgnet}")
        raise SystemExit(1)
    found = []
    for path in sorted(tgnet.rglob("*")):
        if path.suffix not in {".cpp", ".h", ".c"}:
            continue
        text = path.read_text(encoding="utf-8", errors="replace")
        if "RSA PUBLIC KEY" in text or "serverPublicKey" in text \
                or "public_keys" in text or "fingerprint" in text.lower():
            found.append(path.relative_to(tree))
    print("Candidate key-table files (hand-patch these):")
    for rel in found:
        print(f"  {rel}")
    if not found:
        print("  none found by markers — grep tgnet for 'rsa'/'key' by hand.")
    print("04 done: replace Telegram key table with splus-rsa-keys.pem keys, "
          "same storage form as base era.")


if __name__ == "__main__":
    main()
