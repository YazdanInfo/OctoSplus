# OctoSplus compatibility strategy

Yazdan's rule: handle incompatibilities (rich formatting, Stars, Gram/TON,
everything else), "make sure to make everything work somehow".
No tests/compiles in the Muse environment — code/files only; builds and
live checks happen on the trial VPS and Yazdan's phone.

## The one-sentence strategy

**Match the server, don't fight it:** base = layer-182-era OctoGram /
Telegram Android (TLRPC.LAYER == 182, ~10.14–11.0 era), so the client
speaks exactly the schema the Splus server speaks; everything newer than
182 doesn't exist in the base and therefore can't crash; everything in
the base that Splus doesn't support is feature-flagged off with its UI
entry points hidden; anything unexpected from the server is skipped and
logged, never fatal. "Works somehow" = works, degraded gracefully, or
hidden cleanly — never a crash, never a dead button, never a logout loop.

## Why most named incompatibilities vanish by base choice

Splus server = TL layer 182 (June 2024, Telegram "Stars Revenue" era).
Current OctoGram is layer ~220+. By forking the 182-era tree:

| Feature | In layer-182 base? | Verdict |
|---|---|---|
| Telegram Stars (buy/send/gifts, Stars balance) | Schema constructors exist at 182 (Stars launched ~layer 179–182), but Splus almost certainly doesn't implement payments/Stars server-side | **Hidden** — flag off, hide balance/gift/buy UI; if a Stars message arrives, render as plain service text |
| Gram / TON wallet, Fragment, collectible usernames/numbers | Wallet is a separate bot/mini-app, not core client; TON UI in base is minimal | **Hidden** — no wallet entry points; t.me/fragment links open as plain links or are rewritten (see Links) |
| Rich formatting newer than 182 (expandable blockquote is 182-era; later: rich text in captions expansions, paid-media previews, etc.) | Mostly absent | **Absent** — nothing to break; incoming newer entities handled by entity mapping below |
| Boosts / channel levels / giveaways | Present in 182 era | **Hidden/degraded** — hide boost/giveaway entry points; existing boost state, if server sends it, renders read-only or is ignored |
| Premium (stickers, emoji status, profile effects, message effects, business features) | Present in 182 era | **Degraded** — treat every account as non-premium: hide upsell, premium-only pickers disabled with explanation, premium content received renders in fallback form (below) |
| Business (quick replies, greeting/away, chatbots, business links) | Present in 182 era | **Hidden** — settings entries removed; server won't have the data |
| Stories | Present | **Degraded/hidden until verified** — hide story ring/composer in v1; enable only if live check shows Splus supports stories |
| Reactions, custom emoji reactions | Present | **Works/degraded** — standard reactions on; custom-emoji reactions map to nearest standard or are dropped from picker |
| Polls, quizzes | Present (older poll schema) | **Works** — 182 poll schema matches server era |
| Stickers / animated / video stickers, custom emoji packs | Present | **Works** for packs the server serves; custom emoji in text: render if document resolves, else fallback glyph/text (below) |
| Spoiler, blockquote, code, pre, mention, hashtag, cashtag, bot command, email, phone, text-url, underline, strikethrough | All in 182 entity set | **Works** |
| Message effects / paid reactions / Star reactions | 182-adjacent | **Hidden** in composer; received ones render as plain message |
| Calls (voice/video, group calls) | tgcalls in base; Splus calls appear LiveKit-based | **Hidden v1** — call buttons removed/disabled, incoming-call UI suppressed; revisit only with LiveKit work |
| FCM push | Present | **Off** — no FCM token path for third-party Splus clients; persistent connection + foreground service (standalone-build style), battery trade-off stated in settings |
| Payments (bots, invoices, Telegram Payments) | Present | **Hidden/degraded** — invoice messages render as text with "payments not supported on Splus" note; no checkout UI |
| Mini apps / web apps / games | Present | **Degraded** — bot web-view buttons open in external browser or show unsupported note; never crash. (Splus bots may differ; verify live) |
| Secret chats (E2E) | Present in base | **Hidden until verified** — Splus support unknown; hide "start secret chat" in v1 rather than fake E2E. Never silently downgrade a secret chat to cloud |
| Multi-account | Present | **Works** — client-side only |
| Folders, archive, pinned, scheduled, drafts, topics/forum | Present | **Works** where server supports; forum topics degraded if server lacks them (hide create-topic) |
| Translate, transcription (premium) | Present | **Degraded** — hide premium-gated entries; OctoGram's own translator (external engines) can stay if it doesn't call Telegram servers |
| Nearby people / location / live location | Present | **Degraded** — location send works as geo point; nearby-people hidden (server + privacy); maps use dummy key / external maps app |
| Passport, login widgets, 2FA | Present | 2FA **works** (SRP documented in SPlusthon); Passport/login-widget **hidden** |
| Proxy / MTProxy settings | Present | **Degraded** — MTProxy is for Telegram DCs; hide or keep only SOCKS5 for the Splus endpoint. Never route Splus traffic to Telegram DCs |

## The three compat mechanisms

### 1. Feature flags + hidden entry points (client → server direction)
`Compat.java` (see patches/07) holds one boolean per feature above,
defaulting to the verdict table. Rules:
- Flag off ⇒ UI entry point **not rendered** (not greyed-out dead buttons),
  and the code path that would call the unsupported method is unreachable.
- No method is ever sent "to see if it works" in release builds; probing
  unsupported methods risks 500s that poison the connection (documented
  getMe-500 quirk). Enabling a feature later = flip flag after a live
  check on Yazdan's account, one feature at a time.
- Premium checks: force `isPremium() == false` everywhere via Compat, so
  no premium upsell, no premium-only send paths.

### 2. Tolerant parsing (server → client direction)
The server is *mostly* stock layer 182 with known deviations
(`help.getConfig` custom constructors). Rules:
- **Unknown TL constructor** in an update/message: skip that object,
  log constructor id + context to the in-app log, keep connection.
  Never disconnect, never crash, never wipe session. (Native tgnet
  already tolerates some of this; Java TLRPC deserialization is where
  unknown ids must be caught — patch template in patches/08.)
- **Known constructor, unexpected fields/values:** default safely
  (empty string, 0, no photo) instead of NPE.
- **RPC errors:** 500 / METHOD_NOT_SUPPORTED / FLOOD_WAIT handled as
  "feature unavailable" toast or silent ignore per call site, never as
  logout. Only AUTH_KEY_UNREGISTERED / SESSION_REVOKED after a
  successful login may trigger re-login UI.
- **Login quirks** (documented in SPlusthon): socket may close during
  signIn while login succeeded → reconnect and verify with
  `updates.getState` before showing an error; `getMe` 500 pre-login is
  ignored, auth state comes from getState.
- **getConfig deviation:** parse defensively; if it fails, fall back to
  hardcoded config (single DC im-server.splus.ir:443, sane limits)
  instead of blocking startup.

### 3. Entity / rich-text mapping (content direction)
Text is sacred: **never lose the message text** because of formatting.
Map every incoming entity to the layer-182 set or its closest fallback:

| Incoming | Render as |
|---|---|
| bold/italic/underline/strike/code/pre/blockquote/spoiler/link/mention/hashtag | Native (all in 182) |
| Custom emoji (document id resolves) | Native custom emoji |
| Custom emoji (document missing/unresolvable) | Its fallback alt text/emoji, plain |
| Premium message effect / animated effect | Plain message, effect dropped |
| Paid media / Stars-locked media | Placeholder tile: "locked media (not supported on Splus)", no purchase UI |
| Gift / Stars service message | Plain service text describing it |
| Newer entity type unknown to 182 | Strip entity, keep underlying text |
| Expandable blockquote from newer client | Regular blockquote |
| Quote/reply with newer fields | Reply header with sender + text snippet; missing fields omitted |

Outgoing: composer only offers 182 entities (bold/italic/underline/
strike/code/pre/blockquote/spoiler/link/mention/hashtag). Custom-emoji
and effect pickers hidden unless live check proves server support.

## Media
- Download: works if server serves files (verify live); unknown document
  types → generic file tile with name/size, download still offered.
- Upload: pysoroush docs say upload may be server-restricted over
  WebSocket. If restricted: composer shows honest error, text still
  sends; never queue-and-spin forever. Revisit after transport answer
  (TCP may not have the restriction).
- Voice/video messages, round videos: render if received; record UI
  stays, send follows upload verdict.
- Stickers/GIFs: server packs if served; no Telegram sticker-store
  calls (sticker sets fetched only via Splus server, never t.me).

## Links & deep links
- `t.me/...`, `telegram.me/...` links in messages: do not open Telegram;
  try to resolve username on Splus, else show plain-text/link options.
- Splus links (`splus.ir/...` style, exact format TBD live): open in-app.
- OctoGram/Telegram update checks, `telegram.org` help links, premium
  bot links: removed or rewritten to OctoSplus about page.

## What "everything works somehow" does NOT promise
- No faking: no fake premium, no fake Stars balance, no pretending a
  secret chat is E2E, no payments checkout that can't settle.
- Server-side absences (calls via LiveKit, possible upload limits,
  possible no-stories) can't be client-patched into existence; those
  stay hidden/degraded until/unless the server path is proven.

## Order of implementation
1. Retarget patches (patches/01–06): identity, DC, keys, transport,
   branding, FCM/calls/update-checker off.
2. Compat flags + hidden entry points (patches/07) — before first login
   test, so no unsupported method is ever sent.
3. Tolerant parsing + entity mapping (patches/08–09).
4. Login-quirk tolerance (patches/10).
5. Live check on Yazdan's phone → flip flags one by one for anything
   the server actually supports (stories, reactions set, upload, …).

## Bot API docs as formatting ground truth (2026-12-30)

Official Soroush Plus Bot API docs: https://soroushplus.com/en/p/documents
Formatting section confirms supported entities: bold, italic, underline,
strikethrough, spoiler, code, pre (with language), blockquote,
expandable blockquote, inline URL, custom_emoji and date_time entities
(MarkdownV2 + HTML parse modes). Nesting rules match Telegram's.
Use this list as the entity whitelist for OctoSplus rich-text mapping:
anything outside it converts down to plain text, text preserved.

## Splus feature-history updates (2026-12-30, see research/SPLUS-UPDATES.md)

Full-history research changed these verdicts:
- **Stories**: server support well evidenced (Pro story perks, 8.3
  repost-to-story). Still flag-gated, expect flip-on at first live check.
- **Premium = Splus Pro** (launched 2025-08: badge, no ads, 1 GB upload,
  more stories, 4 accounts, gift Pro in 8.3). Do NOT force
  isPremium()=false blindly — mirror server state (badge/limits/accounts),
  hide only purchase/upsell/gift checkout.
- **Reactions**: Bot API reaction updates + pysoroush react → expect works.
- **Calls**: LiveKit confirmed (spluslib join_group_call slug → url/token);
  8.3 group-call whiteboard/permissions/link-reset. Hidden v1, v2 = LiveKit SDK.
- **Ads**: sponsored placements real (3→13 in 1404) → render sponsored
  messages tolerantly, never crash; OctoSplus adds no ads of its own.
- **Upload limits**: marketing numbers conflict (50 MB–2 GB); read limit
  from getConfig/account state only, never hardcode.
- **Bots**: official note — bots personal-use only, cannot be added to
  groups/channels; hide add-bot-to-group flows.
- **Neghasht cross-posting** (2026-11), Vitrin/Postchin/Cinema/TV, wallet/
  bill/intra-channel payments, Tamas Plus landline, schools/services:
  server/web features, hidden v1, content arrives as normal messages.
- **Layer**: no 2025–2026 library reports a schema change; still 182.

## On-device replacements (2026-12-30, see research/ON-DEVICE.md)

Server-missing features that move on-device instead of staying hidden:
- **Voice transcription**: hidden → **local**. sherpa-onnx + Shenava
  Rizeh int4 fa+en pack (~48 MB, download-on-demand, GPL-3.0 model
  license to verify vs GPL-2.0 base; Apache-2.0 fallback Dolphin base
  ~105 MB). Button in voice bubble, transcript cached locally, audio
  never uploaded.
- **Translation**: degraded → **local**. ML Kit fa (~30 MB/lang,
  Play-services caveat) or Bergamot fa↔en (MPL-2.0, more integration).
  Online engines opt-in only.
- **Instant View**: absent → **local reader mode** (client fetch +
  Readability-style extraction), degraded honestly.
- **Link preview**: **local fetch** on compose/tap, never auto-fetch.
- **OCR/photo text** (v2): PP-OCRv5 Arabic-family ONNX (~12 MB) —
  ML Kit OCR has no Arabic script, cannot do Persian.
- **Summary**: extractive local only; generative small-LLM summary
  not promised (size/speed/Persian quality).
- **Impossible locally, stay hidden**: people nearby, boosts,
  gifts/Stars, emoji status shown to others, verification,
  monetization, similar-channel recommendations.
