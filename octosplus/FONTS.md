# OctoSplus fonts

Cool fonts, all free-license (SIL OFL 1.1), good for Persian + Latin.
Written/prepared only — no tests/compiles here (Yazdan's rule).
Font binaries are NOT in this repo; `patches/11-fonts.py` downloads
them from the official repos at build time on the VPS and installs
them into the base tree's assets. Total added APK size ≈ 1.5–2 MB.

## Chosen set

| Font | Role | Weights shipped | Size (approx) | License | Official source |
|---|---|---|---|---|---|
| **Vazirmatn** | Default UI + messages (fa/Arabic + Latin, Roboto-based Latin) | Regular 400, Medium 500, Bold 700 (or 1 variable file) | variable TTF ≈236 KB | OFL 1.1 | https://github.com/rastikerdar/vazirmatn |
| **Estedad** | Alternative UI, compact/humanist, original Latin | 400/500/700 or variable | variable TTF ≈328 KB | OFL 1.1 (Reserved Font Name "Estedad") | https://github.com/aminabedi68/Estedad |
| **Shabnam** | Softer/rounder alternative UI | 400/500/700 (5 weights exist) | ≈100 KB/weight | OFL 1.1 (RFN "Shabnam") | https://github.com/rastikerdar/shabnam-font |
| **Mikhak** | Rounded semi-handwriting, the "cool/friendly" option, mono-width fa+Latin | 400/700 or variable | ≈150–250 KB | OFL 1.1 | https://github.com/aminabedi68/Mikhak |
| **Lalezar** | Display only: app title / headers / empty-state art. Film-Farsi poster lettering, fa+Latin, single heavy weight — never body text | Regular (only weight) | ≈116 KB zip | OFL 1.1 | https://github.com/BornaIz/Lalezar |
| **JetBrains Mono** | Code/pre entities + mono text | 400/700 or variable | variable TTF ≈183 KB | OFL 1.1 | https://github.com/JetBrains/JetBrainsMono |

Optional extras if Yazdan wants more (same author/license family):
Sahel (condensed UI, https://github.com/rastikerdar/sahel-font),
Samim (reading text, https://github.com/rastikerdar/samim-font),
Fira Code as alternate mono (https://github.com/tonsky/FiraCode, OFL).
IRANSans/IRANSansX deliberately NOT included: commercial license.

License notes (all OFL 1.1): embedding in the app and redistribution
allowed, including commercial; font files may not be sold alone;
keep each family's OFL.txt + copyright notice in
`assets/fonts/octosplus/licenses/`; modified versions must not use a
Reserved Font Name (we ship unmodified files, so no issue).

Digits: prefer the FD (Farsi-Digits) variants where a family offers
them (Vazirmatn/Shabnam/Sahel/Samim/Mikhak-FD) so 0123 render as
۰۱۲۳ in Persian UI; verify per-file at download time.

## How it plugs into Telegram Android / OctoGram

- Telegram Android loads typefaces from assets:
  `AndroidUtilities.getTypeface("fonts/rmedium.ttf")` etc.
  (files under `TMessagesProj/src/main/assets/fonts/`:
  rregular/rmedium/rbold, plus mono and italic variants).
  Every TextView/Paint in the app ultimately goes through these.
- OctoGram already advertises customizable fonts in its Appearance
  settings, so there is an existing font-choice surface to extend;
  exact class/row names must be confirmed against the layer-182
  base tree (patch 11 fails loudly listing candidates).
- Plan: install our files as
  `assets/fonts/octosplus/<family>-<weight>.ttf`, add a small
  `OctoFonts` registry (family id → regular/medium/bold asset paths,
  display name fa+en), and make `AndroidUtilities.getTypeface`
  return the selected family's file for the rregular/rmedium/rbold
  requests. Mono requests (`fonts/rmono.ttf` style) map to
  JetBrains Mono when the user enables it. Lalezar is used only
  where we explicitly ask for it (titles), never via the UI mapping.
- Selection stored in OctoGram/OctoSplus settings prefs
  (`octosplus_font_family`, default `vazirmatn` when system language
  is fa/ar, else `system` = stock Roboto behavior). Changing font
  requires activity recreate (same as theme change); no restart of
  the connection needed.
- Fallback safety: if a font file is missing/corrupt,
  `getTypeface` must fall back to stock — never crash on a font.
  Persian shaping is done by Android's text stack, fonts only
  supply glyphs; keep `Locale`/RTL handling untouched.

## User experience

Settings → OctoSplus Settings → Appearance → Font:
System / Vazirmatn وزیرمتن / Estedad استعداد / Shabnam شبنم /
Mikhak میخک — each row previewed in its own font with a sample
line «سلام! Hello ۱۲۳». Separate toggle: "Code font: JetBrains Mono".
Lalezar appears in titles automatically (can be turned off with the
same screen's "Display font in titles" toggle).

## Build-time steps (on VPS, via patches/11-fonts.py)

1. Download pinned releases from the official repos above
   (script lists exact URLs; verify checksums on first run and pin).
2. Copy R/M/B TTFs + OFL.txt files into
   `TMessagesProj/src/main/assets/fonts/octosplus/`.
3. Apply the AndroidUtilities hook + settings row (template in
   patch 11, finalize against base tree).
4. Build, then Yazdan live-checks Persian rendering/digits/RTL.

## Minecraft-style pixel option (Yazdan's request)

Mojang's actual in-game font (Mojangles / Minecraft Seven) is all
rights reserved, not distributed as a font file, and must NOT be
bundled. We ship clean-license lookalikes instead, labelled
"Minecraft-style (pixel)" in settings, never "Minecraft font"
(trademark; nothing official implied).

| Font | Script | Weights | Size | License | Source |
|---|---|---|---|---|---|
| **Rooyin Free** (Mohammad Darvishi) | Persian/Arabic **+ Latin in one family**, joined letters, vowel marks, OpenType shaping — the retro Minecraft style from the PersianFont mod | Regular 400, Bold 700 | ≈0.1 MB/weight | OFL 1.1, RFN "Rooyin" | https://github.com/MDarvishi5124/Rooyin-for-Minecraft (verify OFL.txt in the exact release used; some listings conflict, ship only files whose bundled license says OFL) |
| **Noqte** (Mehdi Sadeghi) | Persian/Arabic pixel + Latin subset (en/de/es), beta, one weight, vowel marks disturb spacing — short display text | Medium 500 only | TTF ≈40 KB | OFL 1.1, RFN "Noqte" | https://github.com/mehdisadeghi/Noqte |
| **Monocraft** (Idrees Hassan) | Latin/Greek/Cyrillic pixel, monospaced Mojangles lookalike, no Arabic | Regular (+Bold via fake-bold) | TTF ≈205 KB | OFL 1.1 | https://github.com/IdreesInc/Monocraft |
| Unixel (Darvishi) | Persian pixel, calligraphic flow | — | small | OFL 1.1 | https://github.com/MDarvishi5124/Unixel |

Pairing for mixed fa+en text:
- **Default pixel choice = Rooyin Free alone.** It already contains
  Latin glyphs drawn to match, so mixed text stays in one family,
  shaping/RTL untouched, Regular→UI, Bold→bold. Simplest + stable.
- Alternative "Noqte + Monocraft": needs a font fallback chain
  (Android `Typeface.Builder`/`FontFamily`, API 26+, or custom
  spans) because neither covers both scripts well. More code, more
  risk of mismatched sizes/baselines; only if Yazdan prefers the
  Noqte look after seeing previews. Pixel fonts render best at
  integer multiples of their grid; offer a +1/+2sp size bump toggle
  with the pixel option and disable fake-italic for it.
