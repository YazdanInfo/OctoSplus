# OctoSplus — VPS 1-hour build checklist (files only, nothing run here)

## Before renting (PREP)
- [ ] Base tree tarball: OctoGram commit with `TLRPC.LAYER == 182`, shallow, ready to upload
- [x] Patches written in `patches/` (01–10 + Compat.java + splus-rsa-keys.pem,
      strategy in COMPATIBILITY.md). Apply order = numeric, via
      `patches/apply_patches.py <tree>` dry-run first, then `--apply`.
      Templates that need the base tree fail loudly with file/pattern —
      finalize those by hand from their reports, never force.
      Compat flags (07) must land before first login test so no
      unsupported method (Stars/premium/calls/…) is ever sent.
- [ ] Signing keystore + signing.properties (passwords stay with Yazdan)
- [ ] Dummy google-services.json, local.properties (MAPS_API_KEY dummy, sign.file=...)
- [ ] Exact gradle task confirmed by grepping base build.gradle (standalone flavor, arm64-v8a only)
- [ ] JDK/Android SDK/NDK versions pinned from base build.gradle; install script written
- [ ] Step-0 result known: TCP MTProto accepted? If WSS-only, native WS transport patch included

## On the clock
- [ ] 0–10m: run install script, unpack base + patches/,
      `apply_patches.py <tree>` dry-run, fix template misses by hand
      (DC table 03, RSA table 04, wiring 06–10), then `--apply`
- [ ] 10–15m: configs in place, build started in tmux, log to file
      (first session: arm64-v8a only, standalone, debug or
      minify-off release — compile-proof first, stable release after
      it logs in; if step-0 says WSS-only, this hour still only
      proves compilation, transport lands in later sessions)
- [ ] 15–50m: watch; only trivial fixes
- [ ] 50–60m: download APK + full build log; apksigner verify if available

## VPS spec
- >=4 vCPU, >=8 GB RAM (16 safer), >=60 GB disk, Ubuntu 22.04/24.04, no card
