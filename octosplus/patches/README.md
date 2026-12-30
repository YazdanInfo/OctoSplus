# OctoSplus patches

Written, NOT executed. No tests/compiles in the Muse environment
(Yazdan's instruction). Apply on the trial VPS against the layer-182
base tree, in numeric order, with `apply_patches.py` (dry-run default;
`--apply` to write). Every script is idempotent-ish (checks before
replacing) and fails loudly with the file/pattern it couldn't find —
that failure means the base tree differs from the template and the
patch must be finalized against the real tree, not forced.

| # | File | What | Status |
|---|---|---|---|
| 01 | `01-buildvars.py` | BuildVars APP_ID=1030400, APP_HASH=SPlusthon default (public, cited in file), app name | Template — verify exact lines in base |
| 02 | `02-layer-182.py` | Assert TLRPC.LAYER == 182; abort if base is wrong era | Check-only |
| 03 | `03-dc-addresses.py` | Native DC table → im-server.splus.ir:443 all DCs; kill Telegram DNS-config fallback | Template — needs base tree |
| 04 | `04-rsa-keys.py` | Replace Telegram RSA keys in tgnet handshake with Soroush keys (public, from SPlusthon crypto/rsa.py) | Template — needs base tree |
| 05 | `05-transport.py` | Transport: TCP-obfuscated if step-0 says TCP works; else WSS notes + where WS transport hooks in | Blocked on step-0 answer |
| 06 | `06-branding-fcm-calls.py` | Package io.github.yazdaninfo.octosplus, app name OctoSplus, FCM off, calls UI hidden, OctoGram update checker off, t.me link handling | Template — needs base tree |
| 07 | `Compat.java` + `07-compat-flags.py` | Feature flags (COMPATIBILITY.md verdicts) + wiring points | Compat.java final; wiring template |
| 08 | `08-tolerant-parsing.py` | Unknown TL constructor: skip+log, never crash/disconnect; defensive getConfig | Template — needs base tree |
| 09 | `09-entity-mapping.py` | Rich-text entity fallback mapping, text never lost | Template — needs base tree |
| 10 | `10-login-quirks.py` | signIn socket-close tolerance, getMe-500 ignore, getState verify | Template — needs base tree |
| 11 | `11-fonts.py` | Cool fonts: Vazirmatn/Estedad/Shabnam/Mikhak UI, Rooyin Free pixel (Minecraft-style fa+Latin; Noqte+Monocraft alt), Lalezar titles, JetBrains Mono code; downloads OFL fonts at build time, hooks AndroidUtilities.getTypeface | Template — needs base tree |
| — | `apply_patches.py` | Runs 01–11 in order, dry-run default | Final |

Secrets: none. api_id/api_hash and RSA public keys are the public
SPlusthon defaults (github.com/shayanheidari01/SPlusthon), cited inline.
Signing keystore/passwords never enter this repo.
