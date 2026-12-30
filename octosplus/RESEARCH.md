# OctoSplus research — OctoGram-style Android client for Soroush Plus

Date: 2026-12-30. Method: reading public repos/docs only (SPlusthon cloned and
read as text, OctoGram/Soroush public pages). Nothing was built, compiled, or
tested in this environment, per Yazdan's instruction. No account login, no
credentials extracted. Builds happen on Yazdan's trial VPS.

## TL;DR verdict

- Soroush Plus **is MTProto**: essentially a Telegram server clone speaking
  **TL layer 182** (Telegram's June-2024 schema, "Stars Revenue" era), with
  its own RSA keys, its own DC host, and — for the web path — **WebSocket
  transport** instead of raw TCP.
- Retargeting **current** OctoGram (Telegram ~12.x, layer ~220+) is the wrong
  base: ~55 layers of schema drift. The stable base is a Telegram-Android /
  OctoGram-era fork whose TLRPC matches **layer 182** (Telegram Android
  ~10.14–11.0 era, mid-2024), then patch: DC host, RSA keys, api_id,
  transport, layer constant, branding/package.
- The single hardest unknown: **does the Splus server accept plain
  TCP-obfuscated MTProto (what Telegram Android's native tgnet speaks), or
  only WSS `/apiws` (what the web client and SPlusthon speak)?** If TCP works,
  OctoSplus is a config patch. If only WSS, native tgnet needs a WebSocket
  transport added in C++ — the biggest single work item.
- "Most stable fastest" = layer-182-matched fork + minimal patches + feature
  freeze (no calls/FCM/premium UI at first). Building a fresh client on a
  SPlusthon-derived core gives a toy, not OctoGram.

---

## 1. SPlusthon protocol findings

Repo: github.com/shayanheidari01/SPlusthon (v1.1.4, PyPI `splusthon`), a
Telethon fork. Also relevant: NSplusthon (maintained fork, v1.8.1),
spluslib (userbot lib, LiveKit calls), pysoroush, suromesh (Go port).

### Transport / DC routing
- Default connection class is `ConnectionWebSocket`
  (`splusthon/client/telegrambaseclient.py`): connects to
  **`wss://im-server.splus.ir:443/apiws`** with header
  `Origin: https://web.splus.ir`, subprotocol `binary`, 30 s heartbeat,
  16 MiB max message. Inside the WS binary frames runs the standard MTProto
  **obfuscated2 + abridged** byte stream (same framing as Telegram TCP
  obfuscated, just carried over WS).
- `DEFAULT_DC_ID = 3`, host `im-server.splus.ir`, port 443. **All DC ids
  1–8 are mapped to the same host** in `_get_dc()` — there is effectively one
  endpoint; DC ids are logical only. CDN/unknown DCs fall back to
  `help.getConfig` dc_options.
- The library also keeps Telethon's TCP connection classes, but WebSocket is
  the default and the documented-working path. Whether the server accepts
  raw TCP MTProto on im-server.splus.ir:443 (or another port) is **not
  documented** — this is the key experiment for OctoSplus (see §5, step 0).

### TL schema / layer
- `LAYER = 182` (`splusthon/tl/alltlobjects.py`).
- Schema files: `splusthon_generator/data/api.tl` (1,637 lines, header
  `// LAYER 182`, 366 functions) and `mtproto.tl` (116 lines).
- The schema is, as far as inspection shows, **Telegram's layer-182 schema
  verbatim** — zero occurrences of "soroush"/"splus" in api.tl, constructor
  IDs match Telegram's (e.g. `inputPeerUser#dde8a54c`, `initConnection#c1cd5ea9`,
  `invokeWithLayer#da9b0d0d`). Soroush-specific features, if any, are not in
  the schema; `splusthon/tl/custom/types.py` only has placeholder stubs.
- Caveat from the code: the server's `help.getConfig` reply uses **custom
  constructor IDs / different field layouts** and SPlusthon ignores parse
  errors on it. So the server is *mostly* layer-182 Telegram, with at least
  the config object deviating. Expect a handful of such deviations to find
  by testing, not by reading.

### RSA / auth key
- `splusthon/crypto/rsa.py` embeds the Soroush server RSA public keys
  (comment: "from Soroush JS client", i.e. taken from the web client).
  Fingerprint = last 8 bytes of SHA1 of the key, same as Telegram.
  These keys must replace Telegram's in tgnet's handshake code.
- Auth-key creation is standard MTProto DH (authenticator.py unchanged in
  spirit from Telethon).

### api_id / api_hash
- Baked-in defaults: `api_id = 1030400` and a default api_hash in
  `telegrambaseclient.py` (value intentionally not copied here; it's in the
  public repo). So the server accepts this app identity; no registration
  portal needed. For OctoSplus, reuse the same api_id (it's the de-facto
  public client id) — put it in `BuildVars.APP_ID/APP_HASH`.

### Auth flow
- Standard Telegram: `auth.sendCode` → `auth.signIn` (phone + code),
  2FA via `account.getPassword` + `auth.checkPassword` (SRP, `password.py`),
  bot login via `auth.importBotAuthorization` with a Bot API token.
- Server quirks documented in `client/auth.py` comments:
  - Server may **close the WebSocket during/after signIn**; response can be
    lost while login actually succeeded → verify with `updates.getState`.
  - `getMe` (users.getUsers self) returns **500** before login and can
    poison the connection; check auth via getState instead.
  - Auth key is not "registered" until after login.
- These quirks will hit any client; OctoSplus login flow needs the same
  tolerance (retry/reconnect around signIn, don't hard-fail on getMe 500).

### Other server limitations (from pysoroush docs)
- Over WebSocket, some features are server-restricted: file upload
  (photos/documents), clearing history, exporting invite links reportedly
  fail. If true for all transports, media upload in OctoSplus may be
  limited by the server, not the client. Needs live verification with
  Yazdan's own account later (not done here).

### Calls
- api.tl contains standard `phone.*` / group-call constructors, but
  spluslib implements voice/conference via **LiveKit**, suggesting Splus
  calls are not Telegram's tgcalls/WebRTC stack. Treat calls as out of
  scope for v1; hide/disable call UI.

---

## 2. Soroush Plus official clients

- **Android**: package `mobi.mmdt.ottplus` (older builds `mobi.mmdt.ott`),
  developer Setak Houshmand Sharif. Removed from Google Play (2022);
  distributed via Cafe Bazaar, Myket, and direct APK from splus.ir /
  soroushplus.com. ~61 MB, updated regularly (Bazaar listing updated
  2026-12-19). Proprietary; we did not download/decompile it (and shouldn't
  need to — SPlusthon + web client already reveal the protocol).
- **Web**: `web.splus.ir` (also PWA). This is the client SPlusthon mimics:
  WSS to `im-server.splus.ir/apiws`, Origin `https://web.splus.ir`, RSA keys
  taken from its JS. So the web client is a GramJS-style MTProto client.
- **Bot API**: separate HTTPS API at `api.splus.ir` (what the toolbox bot
  uses) — not relevant to OctoSplus except bot-token login exists.
- Unknown: whether the official Android app uses the same WSS endpoint or
  native TCP MTProto to im-server (or other hosts). Public sources don't
  say. This is exactly the §5 step-0 experiment.

---

## 3. OctoGram retargeting: what changes where

OctoGram = Telegram Android fork (GPL-2.0), package `it.octogram.android`,
modules `TMessagesProj`, `TMessagesProj_App`, `TMessagesProj_AppStandalone`,
etc. README build needs: own api_id, google-services.json, `local.properties`
(MAPS_API_KEY, sign.file → signing.properties with keystore path/passwords),
ccache in `Tools/`.

### Patch points in the Telegram-Android codebase
| What | Where | Change |
|---|---|---|
| api_id/hash | `TMessagesProj/src/main/java/org/telegram/messenger/BuildVars.java` (`APP_ID`, `APP_HASH`) | Splus default id 1030400 + hash from SPlusthon repo |
| TL layer | `TLRPC.LAYER` in `org/telegram/tgnet/TLRPC.java`, passed via `ConnectionsManager.java` → `native_init(...)` | Must be **182**, and TLRPC itself must be the layer-182 schema |
| DC addresses | Native: `TMessagesProj/jni/tgnet/ConnectionsManager.cpp` / `Datacenter.cpp` (hardcoded Telegram DC IPs, DNS fallback, `tgnet.dat` config) | All DCs → `im-server.splus.ir:443`; kill Telegram DNS-config fallback (MozillaDnsLoadTask etc.) |
| RSA keys | Native tgnet handshake (`Handshake.cpp` / ConnectionsManager key table) | Replace Telegram keys with Soroush keys from SPlusthon `crypto/rsa.py` |
| Transport | Native `ConnectionSocket.cpp` (TCP obfuscated/abridged/intermediate) | If server is WSS-only: add WebSocket client transport (TLS + WS framing + Origin header + binary subprotocol) under the existing obfuscated stream. Biggest item. |
| initConnection | Native `wrapInLayer()` builds `invokeWithLayer(initConnection(...))` | Works as-is once layer/api_id set; lang_pack must be empty (official-only) |
| Push | FCM (`google-services.json`, `account.registerDevice`) | Splus almost certainly has no FCM token path for third-party clients → rely on persistent connection + foreground service like standalone Telegram builds; disable FCM registration |
| Calls | tgcalls native | Disable/hide (LiveKit on Splus side) |
| Premium/Stars/business UI | Throughout UI | Server is layer 182; newer UI calls methods that don't exist → crashes/500s. Another reason to use the 182-era base. |
| Branding | applicationId, app name, icons, update checker (OctoGram's own update server), t.me links | Rename to OctoSplus, own package (e.g. `io.github.yazdaninfo.octosplus`), remove OctoGram update checks |
| Maps, Play services | MAPS_API_KEY, location | Dummy key / disable; standalone flavor avoids Play dependency |

### Feasibility / hardest parts, ranked
1. **Transport question (TCP vs WSS-only)** — binary outcome, decide first.
   TCP: days of patching. WSS: add WS+TLS transport to native tgnet
   (doable: the obfuscated stream just needs a byte pipe; TLS via BoringSSL
   already in tree? verify; WS framing is small) — weeks, and the main
   stability risk.
2. **Schema deviations** — getConfig custom constructors prove the server
   isn't 100% stock. Each deviation = a crash/parse failure to patch in
   TLRPC or tolerate. Unknown count; budget real device testing time.
3. **Login quirks** — WS close during signIn, getMe 500. Known, patchable.
4. **Media upload restrictions** (if server-side) — may cap v1 features.
5. **Push** — no FCM; persistent-connection notifications only (battery
   trade-off, same as Telegram standalone/FOSS builds).
6. **Calls** — out of scope v1 (LiveKit ≠ tgcalls).

### Base-version choice (the stability decision)
- Current OctoGram (TG 12.x): layer ~220+, UI calls 40+ layers of methods
  the Splus server doesn't have. Advertising layer 182 while parsing with
  new TLRPC breaks wherever constructors changed. **Not stable.**
- **Recommended**: fork from the OctoGram/Telegram-Android commit whose
  `TLRPC.LAYER == 182` (Telegram Android ~10.14–11.0, ~June 2024; OctoGram
  2.x era). Then OctoGram's UI features of that era + exact schema match.
  Accept older UI; stability > features, per Yazdan's goal.
- Verify the exact commit by grepping `LAYER = 182` in TLRPC.java history
  before the VPS session (reading, can be done anytime).

---

## 4. Alternative paths compared

| Path | What you get | Time to stable | Verdict |
|---|---|---|---|
| **A. Layer-182 OctoGram/TG fork + patches** | Real OctoGram UI/features, native speed | Fastest to a real client | **Recommended** |
| B. Current OctoGram + layer downgrade | New UI, schema war | Slow, fragile | No |
| C. Fresh Android app on SPlusthon-derived core (port Telethon logic to Kotlin/Java, or embed Python) | Bare chat list + messages; every OctoGram feature rebuilt by hand | Months to feature parity | No — only if A proves impossible (e.g. server rejects non-web clients entirely) |
| D. WebView wrapper of web.splus.ir | Official web UI in an app shell | Hours | Fallback only; not OctoGram, no offline/native feel |

Note: SPlusthon's value to path A is as **protocol documentation** (keys,
endpoint, quirks, schema), not as code to embed.

---

## 5. VPS build session plan (1-hour trial — prepare everything before)

Reality check: a cold OctoGram/Telegram-Android release build (native tgnet,
ffmpeg, etc.) on a small VPS can exceed 1 hour by itself. The 1-hour box is
for **compiling a pre-patched tree**, not for figuring things out. Everything
below marked PREP happens before the clock starts (reading/writing only).

### PREP (before renting)
1. **Step 0 experiment design** (needs Yazdan's go + his own account, later):
   determine TCP vs WSS. Cheapest test: from any shell, try a plain TCP
   MTProto handshake to im-server.splus.ir:443 with a Telethon-style
   ConnectionTcpObfuscated vs the WS path, using SPlusthon with
   `connection=` overridden. (Not run here per instructions.) Result decides
   whether the native WS transport patch is needed.
2. Pick base commit: OctoGram history, `TLRPC.LAYER == 182`. Clone mirror
   locally / have tarball ready to upload (repo is large; don't waste trial
   minutes cloning — pre-make a shallow tarball of the exact tree).
3. Write all patches as files beforehand: BuildVars api_id/hash, DC host,
   RSA keys, layer, package/branding, FCM/update-checker removal, login
   quirk tolerances. Keep as a single `octosplus.patch` + apply script.
4. Keystore: generate signing keystore + `signing.properties` beforehand,
   keep passwords with Yazdan (not in repo/files shared). Same key for every
   release or updates won't install over.
5. Dummy `google-services.json` + `local.properties` (MAPS_API_KEY dummy,
   sign.file path) prepared.
6. Build script prepared: install JDK 17 + Android SDK/NDK versions matching
   the base commit's `build.gradle` (check compileSdk/NDK pins in PREP),
   accept licenses, set `org.gradle.jvmargs`, ccache on.
7. Decide flavor/ABI: **standalone, arm64-v8a only** for v1 (smallest,
   fastest compile; most phones). Task name pattern:
   `./gradlew :TMessagesProj_AppStandalone:assembleAfatStandaloneRelease`
   — exact task/flavor names must be confirmed from the base commit's
   build.gradle in PREP (flavor names differ across versions; list with
   `./gradlew tasks` would burn trial time — grep build.gradle instead).
   Restrict ABIs via `-P` property or `abiFilters` patch to arm64-v8a to cut
   native compile time roughly 4×.
8. Upload plan: tarball + patch + scripts in one archive; know the scp/rsync
   command; know where the APK lands
   (`TMessagesProj_AppStandalone/build/outputs/apk/...`) and the download
   command. Release build = R8/minify, slower; for the **first** trial hour,
   consider `assemble...Debug` (or release with minify off via patch) just to
   prove it compiles and logs in — "stable release" comes after it works.

### ON THE CLOCK (60 min)
- 0–10 min: install JDK/SDK/NDK (pre-written script), unpack tree, apply patch.
- 10–15 min: write local.properties/signing, start build in `tmux`/`screen`
  with output to log file (survives disconnect).
- 15–50 min: build runs; watch log; fix only trivial errors (missing SDK
  component, license) — anything structural means stop, take the log home,
  patch offline, rent another hour later.
- 50–60 min: download APK + full build log (log is gold for offline fixes),
  verify APK size/signature on the box (`apksigner verify` if available).

### Spec for the trial VPS
- ≥4 vCPU, ≥8 GB RAM (16 GB safer for Gradle+R8), ≥60 GB disk, Ubuntu 22.04/24.04.
- If only 2 vCPU/4 GB: debug build, arm64 only, expect to use the full hour
  and possibly not finish — download the Gradle/native caches too if possible
  so the next session resumes warm.

### After first APK
- Install on Yazdan's phone, login with his number (code arrives in official
  app/SMS), test: chat list, send/receive text, photo download, photo
  upload (server restriction?), groups/channels, notifications with app
  backgrounded. Log every crash → patch list for session 2.
- Only then: release signing, minify on, versioning, update channel.

---

## Open questions for Yazdan
1. Step-0 TCP-vs-WSS test: okay to run later (needs network + no account for
   handshake-only test; full login test needs his number/code)?
2. Base: OctoGram 2.x-era (layer 182) acceptable, knowing UI is ~2 years
   older than current OctoGram?
3. v1 scope: chats/media/groups/channels, no calls, no FCM push — okay?
4. Package name / app name final: OctoSplus, `io.github.yazdaninfo.octosplus`?

## Sources
- SPlusthon repo (read locally): README, `splusthon/client/telegrambaseclient.py`,
  `splusthon/client/auth.py`, `splusthon/network/connection/websocket.py`,
  `splusthon/crypto/rsa.py`, `splusthon_generator/data/api.tl`, `splusthon/tl/alltlobjects.py`
- PyPI: splusthon 1.1.4, NSplusthon 1.8.1, spluslib, pysoroush (server
  WebSocket limitations note)
- OctoGram: github.com/OctoGramApp/OctoGram README (compilation guide,
  modules, signing/local.properties requirements)
- Soroush Plus: Wikipedia, Cafe Bazaar listing (`mobi.mmdt.ottplus`),
  soroushplus.com FAQ
- Telegram layer history: core.telegram.org (layer 182 = Stars Revenue,
  June 2024; current documented layer 225+, desktop/TDLib ~237–238)

## Step 0 transport test — RESULT (2026-12-30, Yazdan's trial VPS)

Tested live with SPlusthon 1.1.4, no account login, handshake + help.getConfig:
- WSS wss://im-server.splus.ir:443/apiws — CONNECTED, getConfig OK.
- Plain TCP (obfuscated/abridged/intermediate) to im-server.splus.ir:443 —
  server closes immediately (443 is TLS/WSS only).
- **TCP-obfuscated to im-server.splus.ir:8443 — CONNECTED, getConfig OK.**
  This is what Telegram Android's native tgnet speaks. OctoSplus is a
  config patch, no WebSocket transport needed in C++.
- TCP abridged/intermediate on 8443 — closed. Obfuscated only.
- help.getConfig dc_options: DC ids 1,2,4,6,8 on 185.60.137.28/29
  (one 185.60.139.28) port 8443. Use these as the native DC table.
- Note: SPlusthon connect with receive_updates=False hits a library bug
  (missing InvokeWithoutUpdatesRequest in schema); updates-on works.
Scripts: research/step0_transport_test.py, research/step0b_test.py

## Live probe round 2 (2026-12-30, trial VPS, no login)

Full detail: research/PROBE-RESULTS.md. Headlines:
- help.getConfig full constants captured (message/caption 4096, chat 20,
  megagroup 10000, forward 40, edit/revoke unlimited, lang_pack_version 55,
  suggested_lang_code 'en', me_url_prefix https://splus.ir/,
  dc_txt_domain_name '' = no DNS fallback).
- Per-DC: 185.60.137.29 serves normal requests; .28 / 185.60.139.28 are
  media-only and answer RPCError 422 NORMAL_REQUEST_RECEIVED_ON_FILE_SERVER.
  Keep media_only flags in the native DC table.
- help.getAppConfig repeatably 500 INTERNAL_SERVER_ERROR unauthenticated:
  client must fall back to defaults, never block/retry-loop on it.
- Pre-login whitelist: getConfig, getNearestDc (IR, nearest 2),
  getCountriesList, langpack (en/fa/ar only; fa pack v55 ~5579 strings).
  Everything else: AUTH_KEY_UNREGISTERED, standard behavior.
- initConnection accepts any device/app/lang strings incl. 'OctoSplus'.
- 5/5 repeat connect+getConfig ~1.13s, no rate limit; WSS config identical
  to TCP; server clock offset 0.0s.
- Layer negotiation: server accepts declared layers 181-220 and answers
  getConfig in 182-parseable form; layer 158 gets an older Config
  constructor (0x330b4067). Layer-dependent serialization is real —
  OctoSplus must declare exactly layer 182, matching its schema.
