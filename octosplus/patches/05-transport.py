#!/usr/bin/env python3
"""05 — Transport. BLOCKED on step-0 answer (TCP vs WSS-only).

Known (RESEARCH.md): web client + SPlusthon use
  wss://im-server.splus.ir:443/apiws
  Origin: https://web.splus.ir, subprotocol: binary,
  obfuscated2+abridged MTProto inside WS binary frames, 30s heartbeat.
Unknown: whether im-server.splus.ir accepts plain TCP-obfuscated
MTProto (what native tgnet speaks) on 443 or another port.

Path A — TCP works (config patch only):
  - patches/03 DC table is sufficient; tgnet ConnectionSocket.cpp
    unchanged (obfuscated transport, port 443).
  - Verify SNI/Host expectations: if server requires TLS SNI or HTTP
    Host routing on 443, plain TCP may still fail — step-0 test must
    cover exactly this.

Path B — WSS only (biggest work item):
  - Add WebSocket client transport under tgnet's byte pipe:
    TLS (BoringSSL already in Telegram tree — verify in base) +
    HTTP Upgrade GET /apiws with Origin https://web.splus.ir and
    Sec-WebSocket-Protocol: binary + WS framing (client frames masked,
    binary opcode, ping/pong heartbeat ~30s, max message 16 MiB).
  - Hook point: jni/tgnet/ConnectionSocket.cpp — replace/augment the
    socket layer so obfuscated2+abridged stream bytes ride WS frames
    unchanged. Everything above transport (auth key, TL, updates)
    stays stock.
  - Reconnect must redo WS upgrade before MTProto resumes; login-quirk
    tolerance (patch 10) assumes reconnects are cheap and frequent.
  - This is weeks-scale native work, NOT a VPS-hour item. The VPS hour
    then only proves the tree compiles; transport lands in later
    sessions with the build log + device logs as feedback.

This script only records the decision; it changes nothing until
step-0 is answered. Set TRANSPORT below once known.
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from _common import parse_args

TRANSPORT = None  # "tcp" or "wss" after step-0 test; None = unknown


def main():
    _tree, _apply = parse_args()
    if TRANSPORT is None:
        print("05 BLOCKED: step-0 TCP-vs-WSS answer unknown. "
              "Build can still compile; it just may not connect. "
              "See docstring for both paths.")
        return  # not fatal for a compile-proof build
    print(f"05 transport decision: {TRANSPORT}")


if __name__ == "__main__":
    main()
