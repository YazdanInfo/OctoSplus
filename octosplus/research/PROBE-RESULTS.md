# OctoSplus live probe results (2026-12-30, trial VPS, NO account login)

Method: SPlusthon 1.1.4 on Yazdan's trial VPS, TCP-obfuscated to
im-server.splus.ir:8443 unless noted. Handshake + unauthenticated methods
only; no phone number, no bot token, no sign-in attempt.
Scripts: probe1.py, probe2.py (this folder).

## help.getConfig — full server constants (use these, don't guess)

- date = server time, offset vs VPS clock = 0.0s; expires = +1h
- test_mode = False; this_dc = 1 (via im-server host)
- dc_options (all port 8443, tcpo_only=True, ipv6=False, cdn=False):
  - DC 1: 185.60.137.29 (normal), 185.60.137.28 (media_only)
  - DC 2: 185.60.137.29 (normal), 185.60.137.28 (media_only)
  - DC 4: 185.60.137.29 (normal), 185.60.137.28 (media_only)
  - DC 6: 185.60.137.29 (normal), 185.60.139.28 (media_only)
  - DC 8: 185.60.137.29 (normal), 185.60.137.28 (media_only)
  - dc_option.secret fields present (values not recorded)
- dc_txt_domain_name = '' (no DNS TXT config fallback — hardcode DCs)
- chat_size_max = 20; megagroup_size_max = 10000; forwarded_count_max = 40
- caption_length_max = 4096; message_length_max = 4096
- edit_time_limit = 1576800000 (~50 years, effectively unlimited)
- revoke_time_limit = revoke_pm_time_limit = 2147483647 (unlimited)
- stickers_recent_limit = 30; channels_read_media_period = 604800
- online_update_period_ms = 120000; offline_blur_timeout_ms = 5000
- offline_idle_timeout_ms = 30000; online_cloud_timeout_ms = 300000
- notify_cloud_delay_ms = 30000; notify_default_delay_ms = 1500
- push_chat_period_ms = 60000; push_chat_limit = 2
- call_receive_timeout_ms = 20000; call_ring_timeout_ms = 90000
- call_connect_timeout_ms = 30000; call_packet_timeout_ms = 10000
- me_url_prefix = 'https://splus.ir/'; me_url_prefixes = []
- webfile_dc_id = 1; default_p2p_contacts = True
- preload_featured_stickers = False; revoke_pm_inbox = False
- blocked_mode = False; force_try_ipv6 = False; tmp_sessions = None
- autoupdate_url_prefix = None; static_maps_provider = None
- gif_search_username = 'gif'; venue_search_username = 'foursquare'
- img_search_username = 'bing'
- suggested_lang_code = 'en'; lang_pack_version = 55
- base_lang_pack_version = 0; reactions_default = None
- autologin_token field present (value not recorded)

## Per-DC IP behavior (TCP-obfuscated :8443)

- 185.60.137.29: connect + getConfig OK (~1.0s). The normal-request server.
- 185.60.137.28: handshake OK, then RPCError 422
  NORMAL_REQUEST_RECEIVED_ON_FILE_SERVER on initConnection/getConfig.
  Confirms media_only: file transfer only, exactly as flagged.
- 185.60.139.28: same 422 NORMAL_REQUEST_RECEIVED_ON_FILE_SERVER.
- Implication: native DC table must keep media_only flags; sending normal
  requests to .28 fails cleanly (422), client must route media there only.

## Unauthenticated method behavior (exact errors)

Works without login:
- help.getConfig OK (0.13-0.16s)
- help.getNearestDc OK: country='IR', this_dc=2, nearest_dc=2
  (note: getConfig said this_dc=1 via same host — DC id is logical,
  don't hardcode assumptions from this_dc)
- help.getCountriesList OK (full list; IR = +98, pattern 'XXX XXX XXXX')
- langpack.getLanguages('') and ('android') OK:
  only [('en','English'), ('fa','Persian'), ('ar','Arabic')]
- langpack.getLangPack(android, fa) OK: version 55, ~5579 strings
  (2.89s, large) — server langpack is real and usable by OctoSplus

Fails without login, all with AuthKeyUnregisteredError
"The key is not registered in the system":
- updates.getState, users.getUsers(self), auth.exportAuthorization(1),
  messages.getDialogs, account.getAuthorizations, help.getSupport,
  contacts.resolveUsername('gif'), messages.getAllStickers(0),
  account.getPassword
  → Standard Telegram behavior; no deviation. Client must not call
  these before login (and getState is NOT a pre-login probe here).

Server deviation:
- help.getAppConfig(hash=0): RPCError 500 INTERNAL_SERVER_ERROR,
  repeatable (tried twice, 2.3-4.3s). OctoSplus must tolerate
  getAppConfig failure: use built-in defaults, never block startup on it.
- help.getAppUpdate: not in layer-182 schema (no such request).

## initConnection acceptance

All accepted (connect + getConfig OK ~1.0-1.1s):
- lang fa (SPlusthon default), lang en
- device_model='OctoSplus', system_version='Android 14', app_version='1.0.0'
- empty device/system/app strings
→ No device/app-version whitelist observed. OctoSplus can identify
  honestly as itself.

## Stability / repeatability

- 5x connect+getConfig: 5/5 OK, 1.12-1.14s each, no rate limiting,
  no connection closing, 1s apart.
- WSS (wss://im-server.splus.ir:443/apiws) getConfig: identical
  dc_options to TCP. Same backend.
- Server clock offset vs VPS: 0.0s.

## Stability rules for OctoSplus patches (from evidence, not guessing)

1. DC table = the 10 dc_options above with media_only flags; port 8443;
   tcpo_only. No DNS/TXT fallback (dc_txt_domain_name='').
2. help.getAppConfig may 500 forever: catch, fall back to defaults,
   never retry-loop at startup.
3. Pre-login, only call: getConfig, getNearestDc, getCountriesList,
   langpack.*. Everything else → AUTH_KEY_UNREGISTERED; don't treat
   that as a broken connection / don't logout-loop.
4. Limits from config: message/caption 4096, chat 20, megagroup 10000,
   forward 40, edit/revoke effectively unlimited.
5. Langpack: en/fa/ar only, version 55; suggested_lang_code='en'
   despite IR nearest-DC — default UI language decision is ours.
6. me_url_prefix https://splus.ir/ for username links (not t.me).
7. gif/foursquare/bing inline bots named in config, but resolving them
   needs login; hide inline-bot UI until logged in.

## Probe round 3: layer negotiation + remaining help.* (same session)

invokeWithLayer with SPlusthon schema fixed at 182, varying declared layer:
- layer 181, 182, 183, 195, 220: connect + getConfig OK (~1.1s),
  config parses cleanly with the 182 schema.
- layer 158: server replies with a different (older) Config constructor
  ID 0x330b4067 that the 182 schema cannot parse.
→ Server does layer-dependent serialization at least for Config.
  Declaring a newer layer than our schema is a risk (unknown constructors
  may appear in other responses); OctoSplus declares exactly 182.
  Declaring older also changes formats. 182 is the only safe value.

help.getPeerColors / getPeerProfileColors / getPremiumPromo /
getTimezonesList unauthenticated: all AuthKeyUnregisteredError.
Premium promo exists in schema but is login-gated; no evidence of a
premium system being reachable pre-login.
