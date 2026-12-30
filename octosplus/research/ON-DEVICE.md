# OctoSplus on-device replacements for server features

Date: 2026-12-30. Reading/research only, no tests/compiles here, no logins.
Question (Yazdan): what in the OctoGram/Telegram layer-182 app is
server-side and Splus doesn't support, and can some of it be made
on-device instead, like tiny ASR for voice transcription?

Short answer: yes — the two features users actually miss, **voice
transcription** and **message translation**, both have good on-device
options with Persian support, downloadable on demand so the APK stays
small. Several smaller things (link previews, reader mode, OCR search,
sticker rendering) are local already or easy. Social-graph features
(nearby, recommendations, boosts, gifts) cannot be faked locally and
stay hidden.

Evidence levels: **[probe]** measured on Splus server 2026-12-30,
**[docs]** official Splus/Bot API docs or feature history,
**[assumed]** no evidence either way, treat as unsupported until a
live check on Yazdan's account.

## 1. Inventory: server-side in Telegram, missing/restricted on Splus

| Feature | Telegram server role | Splus status | Evidence |
|---|---|---|---|
| Voice message transcription | Server ASR (`messages.transcribeAudio`), Premium-gated | No evidence of server ASR; Pro perks list translation, not transcription | [assumed] absent |
| Message translation | Server (`messages.translateText`) or client engines in OctoGram | Pro lists "conversation translation" — may exist server-side for Pro; free tier unknown | [docs] partial |
| Premium stickers / custom emoji packs | Server sticker store, `messages.getAllStickers` | Method exists in schema, login-gated; Bot API confirms custom_emoji entities; pack catalogue unknown | [probe] gated, [docs] entities |
| Animated emoji / message effects | Server-served effect assets | No evidence | [assumed] absent |
| Stories (view/post, reactions, stealth) | Server stories API | Supported (Pro story perks, repost-to-story 8.3) | [docs] works, flag-gated |
| Instant View | Server IV templates + page fetch | No evidence; Splus links are splus.ir | [assumed] absent |
| Web link preview | Server fetches URL, builds preview | Unknown; bots send previews via Bot API, user-send path unverified | [assumed] maybe |
| Spam/report flows | Server moderation queues | Unknown; report methods in schema | [assumed] degraded |
| People nearby | Server geo index | No evidence; privacy-hostile anyway | [assumed] absent, hidden |
| Similar channels / recommended chats | Server recommender | Postchin/Vitrin are Splus's own, not MTProto | [docs] different system |
| Emoji status / profile effects / profile music | Server profile fields | Pro badge exists; emoji status unknown | [docs] badge only |
| Gifts / Stars / paid media | Server payments | No Stars; wallet/intra-channel payment is separate | [docs] absent |
| Boosts / giveaways / channel levels | Server counters | No evidence | [assumed] absent |
| Verification / monetization stats | Server | Verified badge renders; stats hidden | [docs] render only |
| AI compose / summary / tone | Server AI (newer than 182, mostly absent in base) | Splus AI assistant is bot/service chat | [docs] bot chat |
| Chat themes / wallpaper cloud sync | Server theme store | Unknown | [assumed] local only |
| Scheduled / silent / self-destruct timers | Server executes | Schema present; server behavior unverified | [assumed] verify live |
| Global search / username resolve | Server index | Works presumably; resolve login-gated | [probe] gated |
| GIF search, venue search, image search inline bots | Server-named inline bots | getConfig names gif/foursquare/bing bots | [probe] named, verify live |
| Push notifications | FCM via server | No FCM path for third-party clients | [docs] persistent conn |
| Calls | tgcalls server relays | LiveKit instead | [docs] hidden v1 |

## 2. On-device replacements, feasibility

### Voice transcription (tiny ASR) — the headline
Voice messages arrive as OGG/Opus files the client already downloads;
transcription is pure local compute. Options, all offline after a
one-time model download, audio never leaves the phone (privacy win
over Telegram's server ASR too):

| Engine/model | Download | Persian quality | License | Notes |
|---|---|---|---|---|
| **Shenava Rizeh v1.6 int4 (sherpa-onnx)** | ~48 MB total (46 MB encoder + ~2 MB decoder/joiner) | Persian-first, fa+en, Zipformer2 RNN-T ~60M, built on tinyasr lineage | Model card says GPL-3.0 — **verify compatibility with GPL-2.0 base before bundling; download-on-demand from upstream likely fine, get explicit check** | Best size/quality for fa; streaming variant exists |
| Shenava Koochik v1.5 int8 (sherpa-onnx) | ~136 MB | Best fa WER (~8% CTC head claimed), 114M FastConformer | Check model license | "Accurate" tier, optional |
| Dolphin base (sherpa-onnx) | ~105 MB | 40 Eastern languages incl. Persian; **no English** | Apache-2.0 | Clean license, fa-only |
| Vosk small-fa-0.42 | 53 MB | WER 14.0 FLEURS / 23.4 CV17 — noticeably worse | Apache-2.0 | Streaming, ~300 MB RAM, mature Android lib; en small 40 MB separate |
| Whisper tiny q5_1 (whisper.cpp) | 31 MB | Weak fa (tiny multilingual; fa WER poor, large-v2 fa FLEURS 32.9% — tiny far worse) | MIT | 99 languages, auto-detect, translate-to-en; fa quality is the problem |
| Whisper base q5_1 | 57 MB | Better but still mediocre fa | MIT | Fallback multilingual |
| Android built-in SpeechRecognizer | 0 | Depends on phone's offline packs; fa pack availability varies, often cloud | System | Zero-size fallback where present, never rely on it |

Runtime cost: sherpa-onnx AAR ~50 MB all-ABI, arm64-only slice much
less (~15–20 MB APK growth, estimate — strip unused ABIs, we ship
arm64 standalone anyway). Apache-2.0 runtime, ONNX Runtime MIT.
Speed on mid phone: these models run faster than realtime for short
voice notes (RTF well under 1 for Rizeh/Vosk class; whisper.cpp tiny
on old phones can be slower than realtime — another reason to prefer
sherpa-onnx). RAM: model size + ~100–300 MB working set; load on
demand, unload after idle.

**Recommendation:** sherpa-onnx runtime + Shenava Rizeh int4 as the
default fa+en pack (~48 MB download), Koochik int8 as optional
"accurate" pack, Whisper base q5_1 as optional multilingual pack.
If Shenava's GPL-3.0 blocks distribution, Dolphin base (Apache-2.0)
is the clean-license fa fallback at ~105 MB.

### Message translation
- **ML Kit Translate**: Persian supported, ~30 MB per language model,
  on-demand download, fully offline after. Proprietary Google lib —
  standalone/FOSS-flavor concern: ML Kit via Play services may not
  exist on de-Googled phones; bundled variant grows APK. Quality:
  literal, fine for chat gist.
- **Bergamot (Mozilla)**: fa↔en models exist in Firefox Translations
  registry (fa-en/en-fa, MPL-2.0 models + engine), ~15–25 MB per
  direction (estimate from Marian intgemm packs). Open source, no
  Google dependency, WASM/native integration work is real (Marian
  C++). Best long-term FOSS answer, more integration effort.
- **Argos Translate**: Persian packages exist, ~50–100 MB per pair,
  Python/OpenNMT — heavy to embed in Android (CTranslate2 native
  port exists but is work). Not first choice.
- OctoGram already ships external-engine translator hooks; keep
  those as opt-in online option, default to on-device.

**Recommendation:** ML Kit for v1 speed-to-feature *if* Play-services
dependence is acceptable in standalone flavor; otherwise Bergamot.
Decide with Yazdan — this is a values/flavor call, not technical.

### Instant View → local reader mode
Fetch page client-side, extract article (Readability-style parser,
pure Java/Kotlin ports exist, <1 MB), render in base's IV viewer UI.
Works for any link, no server templates. Degraded vs Telegram IV
(some sites block, JS-heavy pages fail) but genuinely useful.
Privacy: fetch reveals IP to site — same as opening browser; note it.

### Link preview → local fetch
When composing, fetch URL metadata (OpenGraph) on-device and attach
as preview if server accepts client-supplied webpage media; if not,
preview only for own view. Receiving side: if server sends no
preview, client can lazily fetch on tap (never auto-fetch all links:
privacy + data). Auto-fetch off by default.

### Stickers / custom emoji / animated emoji
Rendering is already local (RLottie/TGS in base). Missing piece is
only the catalogue: bundled starter packs + import from files
(.tgs/.webp) + packs the Splus server does serve. Custom emoji in
text: render when document resolves, alt-text fallback (already in
COMPATIBILITY). No server needed for any of this.

### OCR + local search
ML Kit Text Recognition: Latin/Chinese/Devanagari/Japanese/Korean
only — **no Arabic script**, so no Persian OCR from ML Kit.
PP-OCRv5 Arabic-family ONNX model covers Persian, ~12 MB with
detector, runs on ONNX Runtime (already present if sherpa-onnx
ships). Enables: copy text from photo, search inside downloaded
media, translate photo text (OCR → ML Kit/Bergamot). v2 candidate.

### Message summary / AI compose — reality check
Small LLMs on mid phones: 1–3B quantized models are 0.7–2 GB
download, slow (single-digit tok/s on mid SoC), Persian quality of
small open models is weak, battery/heat real. Extractive summary
(keyword/TF-IDF over local history, <1 MB, instant) can do "what
did I miss" bullet gist honestly. Generative summary: not v1, maybe
never; Splus AI bot chat already covers ask-an-AI. Do not promise.

### Background removal / photo tools
ML Kit Subject Segmentation / selfie segmentation: on-device,
small, but Play-services flavor caveat again. Open alternative:
u2netp ONNX ~5 MB, decent cutouts. Nice-to-have v2, sticker-maker
flow (photo → cutout → sticker) is a genuinely fun local feature
Telegram does server/premium-side.

### Other local wins (no ML needed)
- Chat themes/wallpapers: local-only themes, export/import file.
- Emoji status: local-only cosmetic next to own name in own UI —
  **do not fake** it to others; label as local. Probably skip.
- Scheduled messages if server ignores: local scheduler sends at
  time if app alive; honest "needs app running" note. Verify server
  first — schema support may just work.
- Spam/report: local block + report-to-server if method works;
  local keyword filters (OctoGram already has filters) cover most.
- Similar channels: local heuristic from joined channels' forwards/
  mentions — weak, skip; Postchin exists in official app.
- People nearby, boosts, gifts, Stars, verification, monetization:
  **impossible locally** — social graph/money/authority. Stay hidden.

## 3. Priority list

**v1 (build first):**
1. **Tiny ASR transcription** — spec below.
2. **On-device translation** (ML Kit or Bergamot per flavor decision),
   wired into existing translate UI, fa↔en first.
3. Local reader mode for links (Instant View replacement).
4. Bundled/importable sticker packs; custom-emoji fallback (already
   planned).

**v2:** OCR (PP-OCRv5 fa) + photo text copy/search/translate;
sticker maker with u2netp cutout; local link-preview fetch;
extractive chat summary; accurate-ASR pack.

**Never/hidden:** nearby, boosts, gifts/Stars, emoji status to
others, generative AI summary promises.

### Tiny ASR spec (v1)
- **Engine:** sherpa-onnx (Apache-2.0), arm64 slice only.
- **Default model pack:** Shenava Rizeh v1.6 int4 fa+en (~48 MB),
  pending GPL-3.0-vs-GPL-2.0 distribution check; fallback Dolphin
  base (~105 MB, Apache-2.0) or Vosk small-fa + small-en (~93 MB).
- **Download-on-demand:** no model in APK. First tap on transcribe →
  sheet: size, language, Wi-Fi recommendation, download with
  progress + SHA-256 verify, stored in app-private storage, deletable
  in Settings → On-device models (list packs, sizes, delete).
- **UI:** voice message bubble gets a small "A→text" button (same
  slot Telegram Premium uses, bottom-right of waveform); tap →
  spinner in bubble → transcript expands under waveform, long-press
  to copy; transcript cached locally per message id (never sent to
  server, never synced). Round video messages: same button, audio
  track extracted locally.
- **Language:** fa+en auto (Rizeh embeds language handling);
  setting to force fa/en; other languages → offer Whisper pack.
- **Fallback when model absent/offline:** button still visible;
  tap explains download needed; if download impossible, honest
  toast, no dead end, no server call attempted.
- **Limits:** cap duration (e.g. 10 min) with chunking; cancel on
  scroll-away optional; unload model after 2 min idle; respect
  battery saver (defer long transcriptions).
- **Privacy label:** "Transcription happens on your phone. Audio is
  never uploaded." — true, and a selling point vs Telegram.

## 4. Verdict changes for COMPATIBILITY.md
- Transcription: hidden → **local (on-device ASR pack)**.
- Translation: degraded → **local (on-device model)**, online
  engines opt-in only.
- Instant View: absent → **local reader mode, degraded**.
- Link preview: assumed → **local fetch on tap/compose, degraded**.
- OCR/photo text: new **local v2** (PP-OCRv5 fa, not ML Kit).
- Summary/AI: **extractive local only**, generative not promised.
- Nearby/boosts/gifts/Stars/status-to-others: **impossible local**,
  stay hidden (explicit now).

## Sources (accessed 2026-12-30)
- whisper.cpp model sizes: https://huggingface.co/brett325/whisper.cpp
- Whisper fa WER context: https://www.azcunadynamics.com/blog/whisper-speech-recognition
- Vosk fa models/WER: https://whipscribe.com/tools/vosk ,
  https://wmkeyboard.app/tools/vosk/
- Shenava Koochik sherpa-onnx: https://huggingface.co/Reza2kn/Shenava-Koochik-v1.5-RNNT-sherpa-onnx
- Shenava family WER: https://huggingface.co/mah92/sherpa-onnx-nemo-ctc-fa-shenava-koochik-v1.0-streaming-2026-06-26
- Shenava Rizeh v1.6 sizes/license: https://radar-huggingface.686f6c61.dev/en/models/reza2kn-shenava-rizeh-v1-6-sherpa-onnx
- Dolphin/Whisper sherpa packs: https://github.com/DevEmperor/DictateKeyboard/releases/tag/whisper-models-v1
- sherpa-onnx license/AAR: https://github.com/k2-fsa/sherpa-onnx
- ML Kit Translate fa + 30 MB models: https://developers.google.com/ml-kit/language/translation/translation-language-support ,
  https://developers.google.com/ml-kit/language/translation/android
- Bergamot fa models MPL-2.0: https://github.com/mozilla/firefox-translations ,
  https://huggingface.co/seungduk/bergamot-translation-models
- Argos Persian packages: https://pypi.org/project/argostranslate/
- ML Kit OCR scripts (no Arabic): https://textdet.com/guides/text-detection-android-ios
- PP-OCRv5 Arabic/Persian ONNX: https://github.com/aidanpark/screen-translator
