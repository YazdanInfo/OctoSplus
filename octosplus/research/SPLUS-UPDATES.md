# Soroush Plus updates — full feature history → OctoSplus code mapping

Date: 2026-12-30. Public sources only, no logins, nothing built/tested here.
Question (Yazdan): what has Splus added over all time, and how does each
feature connect into OctoSplus code (layer-182 OctoGram base, see
RESEARCH.md / COMPATIBILITY.md)?

Legend for code mapping:
- **Base** = layer-182 base already has it; just works once retargeted.
- **Flag** = Compat flag flip after live verification.
- **Patch** = small/medium patch in existing base code.
- **New** = new work not in base (UI and/or protocol reverse-engineering).
- **Hidden** = deliberately not offered in OctoSplus v1; degrade cleanly.

## Timeline of what they added

### Foundations (2015–2019)
- Soroush messenger, then **Soroush Plus** relaunch (~2019, Setak Houshmand
  Sharif): channels, groups, cloud storage, bots, pinning, multi-account,
  global search, movie/music playback. Bazaar listing still describes this
  core set; app updated 2026-12-19, 61 MB, package `mobi.mmdt.ottplus`.
- **Vitrin (ویترین) showcase**: curated channels/bots, cinema (movies/series),
  live TV/radio, services. A content tab, not MTProto chat.
- **Voice/video calls**, free-ish (traffic counted 1/3).

### 2020–2022 (versions 3.11–4.7)
- **Wallet + bill payment** (3.11.5, Mar 2020): wallet, billing payment
  service, live-broadcast visibility/rate control, voicemail sharing,
  bot as channel member/owner, photo editing before send.
- **Live channel / live streaming** (3.16.1 trial → 4.1): channel live,
  TV/radio live (Tiwa), picture-in-picture.
- **Postchin (پست‌چین) feed** (4.1.17/4.1.21, 2021): recommendation feed of
  channel posts; paid posts viewable in feed (4.4.6).
- **Smart/voice assistant** (4.1.21), new-generation UI, **intra-channel
  payment** (پرداخت درون‌کانالی, 0% fee for businesses), new-gen calls.
- **New-generation search** (4.4.6): hashtag search in channels/groups,
  more active accounts in multi-account, online contacts counter in group.
- **Wallet limits raised** (4.7.1): payment-post creation improved, wallet
  ceiling to 5,000,000 rials.
- **Message Exchange Bus (MXB)**: interop with Bale/Eitaa/Rubika/Gap/iGap —
  cross-app messaging/calls (Wikipedia). Server-side federation.
- **Tamas Plus (تماس پلاس)**: calling Iranian landlines from the app.
- **Auto-archive**: messages from unknown users auto-archived, notifications
  off (official blog). Privacy: control who can message you (1404 report).

### 2023–2024
- **Stories**: story posting/viewing exists; later Pro raises story count,
  priority display, flexible time windows (2026-08 promo). Story uploads
  surge reported 2025; 8.3 adds reposting channel posts to story.
- **Likes/comments on channel posts**, polls/quizzes, stickers.
- **AI assistant/chatbots** integrated in-app (2025 reports; writing,
  translation, image generation) — likely bot/service based.
- **Bot API platform** (api.splus.ir, docs at soroushplus.com/en/p/documents):
  Telegram-Bot-API-shaped HTTP API. Formatting whitelist already recorded in
  COMPATIBILITY.md (bold/italic/underline/strike/spoiler/code/pre/blockquote/
  expandable blockquote/custom_emoji/date_time). Docs mention
  message_reaction / message_reaction_count updates and
  icon_custom_emoji_id on buttons. Note on official blog: bots currently
  personal-use only, cannot be added to groups/channels.
- **Web client** web.splus.ir (PWA) + Windows/macOS/Linux desktop; native
  iOS app (blog announces it as new; CEO 1404 report says native iOS active
  since 1401 — sources conflict, either way iOS exists now).

### 2025 (1404)
- **Pro subscription (حساب پرو)** launched ~2025-08-06 (15 Mordad 1404):
  no ads, upload 200 MB → 1 GB unlimited file count, exclusive badge next
  to name in chats, more stories, up to 4 accounts. Prices seen Nov 2026:
  99k/199k/699k toman (1/3/12 months). Free-tier upload cap reports
  conflict (50 MB on web per Nov 2026 video; 200 MB in Pro launch press;
  500 MB / 1 GB / 2 GB in various marketing) — trust only live getConfig.
- **Non-Iranian phone numbers** enabled 2025-06-19; call restrictions for
  Iranians abroad lifted (Ordibehesht 1405 / 2026).
- **Persian TalkBack** accessibility for blind users (2025-05).
- **Group video calls** promoted on national TV (2025-09/11); Live feature
  development focus (Myket); daily calls ~700k, story uploads surging,
  10M+ active users (2025), 52M users claimed in 1404 annual report.
- **Ads**: ad placements grew 3 → 13 during 1404; exclusive ad agency
  (Sanbuk, Jul 2025). Sponsored content is a real server feature now.
- **Privacy controls**: manage who can access/message your account (1404).
- **Schools package**: online classes, smart report-card maker (2026 press).
- **Mokeb-yab** (Arbaeen map, map.splus.ir) — Vitrin web service example.

### 2026 (1405)
- **Neghasht (نگاشت) cross-posting** (~2026-11-11, 20 Aban 1405): publish
  once in Splus, auto-publish to connected Telegram/Bale/Eitaa/Rubika
  channels; free, enabled from channel settings by owner; per-platform
  customization + publish status.
- **Version 8.3.0.0** (Myket 1405/09/28 ≈ 2026-12-19, matches Bazaar):
  new-generation photo/video/file download service (much faster);
  group-call permissions; group-call whiteboard (تخته); group-call link
  reset; repost channel post to story; gift Pro to friends (هدیه به
  دوستان در حساب پرو); delete multiple private chats at once; screen-share
  fixes web↔Android.
- **Pro story benefits + gift subscriptions** (2026-08 anniversary promo).
- **AI/voice assistant** continued; translation in Pro (conversation
  translation listed in 1405 review).
- Library ecosystem 2026: SPlusthon 1.1.4 (Jul 2026, layer 182 still),
  NSplusthon 1.8.1 (Aug 2026, layer 182), spluslib (LiveKit group calls:
  join_group_call(slug) returns LiveKit url/token; CallAudioSession),
  pysoroush (react to messages; WS upload/clear-history/invite-export
  server-restricted), splusx 0.6.0 (Dec 2026, Bot API), official `sorosh`
  Bot API library. **No library reports a layer bump** — server still 182.

## Feature → OctoSplus code mapping

| Splus feature | Mapping | Notes |
|---|---|---|
| Chats/groups/channels, pin, search, multi-account, cloud (Saved) | **Base** | Layer-182 core. Group cap 500 / supergroup 5000 (server limits, read from getConfig, don't hardcode Telegram's) |
| Rich formatting entities | **Base** | Whitelist in COMPATIBILITY.md; date_time entity may need render patch if base lacks it |
| Reactions (+ counts) | **Base/Flag** | In 182 schema; Bot API docs + pysoroush confirm server support → flip on after live check; custom-emoji reactions degraded |
| Stories (view/post) | **Flag** | Server clearly supports (Pro story perks, 8.3 repost-to-story). Base has stories UI. Enable after live check; Pro story limits are server-enforced |
| Repost channel post → story (8.3) | **Patch** | Small UI action on top of stories if base lacks it |
| Pro subscription (badge, no ads, bigger upload, 4 accounts, gift Pro) | **Patch + Hidden checkout** | This is Splus's Premium. Do NOT force isPremium()=false blindly: badge/limits come from server user flags — render badge if server sends it, respect server upload limit, allow 4 accounts (base multi-account). Buying/gifting Pro: hidden v1 (payment), link out to official app note |
| Ads / sponsored messages (13 placements) | **Patch** | Base has sponsored-message rendering; server may inject ads as messages. Render plainly or filter by sponsored flag if present; never crash. OctoSplus itself shows no extra ads |
| Upload size limits (free vs Pro) | **Patch** | Read limit from getConfig/account state; conflicting marketing numbers (50 MB–2 GB) must not be hardcoded. Honest error when over limit |
| Voice/video 1:1 + group calls, whiteboard, permissions, link reset, screen share | **New (LiveKit) / Hidden v1** | spluslib proves LiveKit: join returns url/token. tgcalls in base is useless. V2 = LiveKit Android SDK + call UI reuse; whiteboard/permissions are LiveKit data-channel features, later still |
| Tamas Plus landline calls | **Hidden** | Paid PSTN service, server-side; no client path |
| Live channel streaming / live TV-radio | **Degraded/New** | Base has group-call live streams (different stack). Watching a live may arrive as stream message → render placeholder/link; broadcasting hidden |
| Vitrin, Postchin feed, Cinema, Bebino, TV | **New / Hidden v1** | Content tabs, likely web/service-backed (Vitrin sections, Postchin feed). Not MTProto chat. Optional v2: WebView tab to official web sections; v1 hidden, chats first |
| Wallet, bill payment, intra-channel payment, paid posts | **Hidden + render** | Paid posts/invoices render as locked placeholder text; no checkout (same verdict as Telegram Payments). Wallet UI not in base |
| Bots (inline/reply keyboards, callbacks, commands) | **Base** | 182 bot UI works; note bots can't join groups/channels per official blog — hide add-bot-to-group flows that server rejects |
| Mini apps / web apps | **Degraded** | WebApp data validation exists in Bot API libs, so web apps exist server-side; base webview may work if server serves them — verify live, else external browser |
| Neghasht cross-posting | **New / Hidden v1** | Channel-settings server feature, no TL schema evidence; setup stays in official app, posts themselves arrive as normal channel messages |
| MXB cross-app messaging | **Base (transparent)** | Server federation; messages arrive as normal peers. Unknown peer types → tolerant parsing |
| Auto-archive / who-can-message-me privacy | **Flag/Patch** | If server enforces, base archive UI covers viewing; settings toggle may be server-side only — hide toggle if method unknown, archived folder still works |
| AI assistant / voice assistant / translation | **Degraded** | Likely bot/service chats — they appear as normal bot chats and just work. No native AI UI needed; OctoGram translator stays |
| TalkBack accessibility | **Base** | Android accessibility in base; ensure Persian content descriptions where patched UI is added |
| Non-Iranian numbers / intl calls | **Base** | Login flow already international-format; no +98 hardcoding in patches |
| New download service (8.3, faster media download) | **Patch (investigate)** | May be CDN/parallel-download server change; base downloader should benefit automatically if it's server-side; verify media download speed live |
| Delete multiple chats at once (8.3) | **Patch** | Base multi-select delete exists for messages; chat-list multi-delete is small UI patch if wanted |
| Schools package, Mokeb-yab, services | **Hidden** | Vitrin/web services, out of scope |
| Verified badge (blue tick channels), channel stats/monetization | **Base render** | Verified flag in 182 schema renders; monetization/ads management hidden |

## Verdict changes vs COMPATIBILITY.md
1. **Stories**: "degraded/hidden until verified" → server support is now
   well evidenced (Pro story perks, repost-to-story, upload stats).
   Still flag-gated, but expect flip-on at first live check.
2. **Premium**: Splus has a real equivalent (**Pro**). Forcing
   isPremium()=false would hide a real badge/limits. New rule: mirror
   server state (badge, upload limit, account count), hide only the
   purchase/upsell/gift checkout.
3. **Reactions**: evidence strengthened (Bot API reaction updates,
   pysoroush react) → expect works.
4. **Calls**: LiveKit confirmed by spluslib join flow (slug → url/token);
   group-call whiteboard/permissions/link-reset (8.3) are LiveKit-era
   features. Still hidden v1, but v2 path is concrete: LiveKit SDK.
5. **Ads**: sponsored content is real (13 placements) → tolerant rendering
   rule added; do not assume ad-free server.
6. **Upload limits**: marketing numbers conflict wildly; getConfig/account
   state is the only source. Pro = 1 GB per launch press.
7. **Bots in groups**: official note says bots personal-use only, cannot be
   added to groups/channels → hide those flows.
8. **Layer**: no 2025–2026 library reports a schema/layer change; still
   182. Base choice unchanged.

## Sources (accessed 2026-12-30)
- Cafe Bazaar listing mobi.mmdt.ottplus (updated 2026-12-19):
  https://cafebazaar.ir/app/mobi.mmdt.ottplus?l=en
- Myket listing + 8.3.0.0 changelog: https://www.myket.me/app/mobi.mmdt.ottplus
- Farsroid 8.3 changelog: https://www.farsroid.com/soroush-messenger-android/
- Version history 3.11–4.7: https://soroush-plus-messenger.soft112.com ,
  https://apkfab.com/soroush-plus-messenger/mobi.mmdt.ottplus/versions ,
  https://apkpure.com/soroush-plus-messenger/mobi.mmdt.ottplus/download/3.11.5
- Pro launch (15 Mordad 1404 press): https://khabarfarsi.com/u/222219705 ,
  https://khabarfarsi.com/u/222107296 ; Pro prices/free cap video 2026-11-19:
  https://www.instagram.com/reel/Df7ZEYpu0ZG/ ; Pro story promo 2026-08-28:
  https://www.instagram.com/p/DcmNqskyWkG/
- Neghasht (20 Aban 1405): https://vista.ir/2611/264/fa6p7/%D8%A7%D9%86%D8%AA%D8%B4%D8%A7%D8%B1-%D9%85%D8%AD%D8%AA%D9%88%D8%A7-%D8%AF%D8%B1-%DA%86%D9%87%D8%A7%D8%B1-%D9%BE%DB%8C%D8%A7%D9%85-%D8%B1%D8%B3%D8%A7%D9%86-%D9%85%D9%85%DA%A9%D9%86-%D8%B4%D8%AF%D8%9B-%D8%B1%D8%A7%D9%87-%D8%A7%D9%86%D8%AF%D8%A7%D8%B2%DB%8C-%D9%82%D8%A7%D8%A8%D9%84%D9%8A%D8%AA-%C2%AB%D9%86%DA%AF%D8%A7%D8%B4%D8%AA%C2%BB-%D8%AF%D8%B1-%D8%B3%D8%B1%D9%88%D8%B4-%D9%BE%D9%84%D8%A7%D8%B3
- Official blog: iOS https://soroushplus.com/en/p/blog/361/Soroush Plus Makes Its Debut on iPhone ;
  10M users/non-Iranian numbers https://soroushplus.com/en/p/blog/342/Soroush Plus Surpasses 10 Million Active Users ;
  auto-archive https://soroushplus.com/en/p/blog/281/Smart Message Management with Auto-Archive Feature ;
  Vitrin https://soroushplus.com/en/p/blog/105/Soroush Plus Vitrin ;
  bots https://soroushplus.com/en/p/blog/521/Your Bot, 20 Million Users on Soroush ;
  what-is https://soroushplus.com/en/p/blog/81/What is Soroush Plus
- Bot API docs: https://soroushplus.com/en/p/documents
- 1404 annual report (Pro, privacy, ads 3→13, calls, Postchin):
  https://www.zoomit.ir/report/461527-soroush-plus-1404-annual-report-filtering-user-growth/
- TalkBack 2025-05-10: https://www.instagram.com/p/DJe8E5bOa6-/
- Group video call TV 2025-11-29: https://www.instagram.com/reel/DRpIW3gDbSn/
- Wikipedia (MXB, features): https://en.wikipedia.org/wiki/Soroush_Plus
- Libraries: https://pypi.org/project/SPlusthon/ ,
  https://pypi.org/project/NSplusthon/1.8.1/ ,
  https://pypi.org/project/spluslib/1.0.0/ ,
  https://pypi.org/project/pysoroush/ , https://pypi.org/project/splusx/
