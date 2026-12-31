# OctoSplus feature parity

Goal: OctoSplus should be usable as a real Soroush Plus client, not only
for sending text. The MTProto base already contains most messenger UI.
Parity work is therefore: keep supported SPlus features enabled, hide
Telegram-only entry points, degrade unknown server data safely, and add
native implementations for SPlus-only services that MTProto cannot cover.

Status meanings:
- Base: present in the layer-181-era OctoGram base, server permitting.
- Verify: present, but needs a live SPlus account test before claiming it.
- Interim: usable through SPlus web or an external route until native.
- Native gap: needs new OctoSplus code, not a config change.
- Hidden: Telegram-only or unsafe to fake, entry point should not show.

| Area | Status | Notes |
|---|---|---|
| Login, signup code, 2FA, sessions | Verify | Standard auth flow. Login quirks need live test. |
| Private chats, groups, supergroups, channels | Base, verify | Create, join, leave, mute, pin, archive, search. |
| Text, replies, edits, deletes, forwards, mentions, hashtags | Base, verify | Rich entities from the 182 set. |
| Photos, videos, files, voice, video notes, albums | Verify | Upload limit comes from server config, never hardcoded. |
| Stickers, GIFs, custom emoji, reactions | Base, verify | Server-served packs and reaction set only. |
| Polls, quizzes, locations, contacts, scheduled messages | Base, verify | Location uses external maps when needed. |
| Folders, topics, pinned chats, drafts, multi-account | Base, verify | Topics degrade if a group does not support them. |
| Saved Messages and cloud history | Base, verify | Same account data as official clients if server syncs it. |
| Search, global search, message search, media tabs | Base, verify | Depends on server search methods. |
| Contacts, usernames, deep links, invite links | Base | splus.ir links open in app, joingroup invites supported. |
| Group and channel admin tools | Base, verify | Permissions, bans, slow mode, invite links, statistics if served. |
| Bots, inline bots, keyboards, bot commands | Base, verify | SPlus bots are personal-use, add-to-group flows should hide. |
| Mini apps | Verify | WebView present. Native bridge must also answer as SoroushWebviewProxy. |
| Stories | Verify | Present in base and evidenced on SPlus. Keep enabled, test post/view/reply/repost. |
| Sponsored messages | Verify | Render tolerantly. OctoSplus adds no ads of its own. |
| SPlus Pro state | Verify | Mirror server premium state, badge and limits. Hide purchase and upsell. |
| Notifications | Interim | No FCM path. Persistent connection service defaults on. |
| Voice and video calls, group calls, meet links | Native, device proof pending | LiveKit 2.10.0 conference join in app, meet link is invitation and fallback only. Incoming ringing not mapped yet. See CALLS.md. |
| Live streams and voice chats | Native gap | Treat with LiveKit call work, do not send tgcalls methods blindly. |
| Vitrin, Postchin, Timeline, Bebino, Cinema, TV | Interim | Open SPlus web until native service APIs are mapped. |
| Wallet, bills, payments, shop, monetization | Interim | Open SPlus web. Never fake checkout inside OctoSplus. |
| Pro purchase and gifting | Interim | Mirror Pro state in app, purchase through official SPlus route. |
| Translation | Base | OctoGram translator goes direct to providers. |
| Voice transcription | Native gap | Local on-device model planned, no server premium call. |
| Secret chats | Hidden | Until SPlus E2E support is proven. Never downgrade silently. |
| Stars, gifts, paid media, boosts, giveaways | Hidden | Telegram economy features, render received content as plain text. |
| Business, Passport, Nearby people, TON wallet | Hidden | No SPlus equivalent in the MTProto base. |
| MTProxy | Hidden | Telegram DC proxies do not apply. SOCKS5 can stay. |
| Telegram Premium purchase, Play billing | Hidden | Billing connection disabled in OctoSplus. |

## Live test order

1. Install APK, login with code, confirm chat list and history load.
2. Send and receive text, reply, edit, delete, forward, react.
3. Send photo, video, file, voice note. Download each back.
4. Open group and channel, post, pin, mute, search, use invite link.
5. Open bot, use keyboard and inline bot, open mini app.
6. View and post story, reply to story.
7. Check folders, topics, saved messages, multi-account, 2FA, sessions.
8. Kill app, send message from official app, check notification.
9. Open splus.ir username, joingroup, meet and bot startapp links.
10. Check Pro badge and upload limit against official app.

Every failure gets the exact server error and log line. A feature is
only called working after this list passes on a real account.
