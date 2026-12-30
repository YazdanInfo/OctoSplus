#!/usr/bin/env python3
"""10 — Login-quirk tolerance (documented in SPlusthon client/auth.py).

TEMPLATE — needs base tree. Quirks:
  1. Server may close socket during/after auth.signIn; response lost
     while login actually succeeded. Fix: on signIn connection drop,
     reconnect and verify with updates.getState; if authorized,
     proceed to main UI instead of showing login error.
  2. getMe (users.getUsers self) returns 500 before login and can
     poison the connection. Fix: never call getMe pre-login; auth
     state from updates.getState; ignore getMe 500s generally.
  3. Auth key not "registered" until after login: don't treat
     pre-login AUTH_KEY_UNREGISTERED as fatal.
  4. 2FA: standard SRP (account.getPassword + auth.checkPassword) —
     stock flow should work; keep password UI.
  5. Phone/code flow stock; code may arrive via official app.
Patch points: LoginActivity / IntroActivity flow, UserConfig /
MessagesController auth handling (era-dependent).
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from _common import parse_args

CANDIDATES = ["LoginActivity", "IntroActivity", "UserConfig",
              "MessagesController", "ConnectionsManager"]


def main():
    tree, _apply = parse_args()
    for name in CANDIDATES:
        hits = [p for p in sorted(tree.rglob(f"{name}.java"))
                if "build/" not in str(p)]
        for p in hits:
            print(f"login patch candidate: {p.relative_to(tree)}")
        if not hits:
            print(f"not found by name: {name}.java")
    print("10 done (template): implement quirks 1-3 before first login test.")
