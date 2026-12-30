#!/usr/bin/env python3
"""OctoSplus patch 11: cool fonts (see ../FONTS.md).

Written, NOT executed here (Yazdan: no tests/compiles in the Muse
environment). Run on the build VPS against the layer-182 base tree:
    python3 11-fonts.py /path/to/base-tree [--apply] [--download]

What it does (dry-run by default, loud failure on template mismatch):
1. (--download, --apply only) Fetch pinned font files from official
   repos into <tree>/TMessagesProj/src/main/assets/fonts/octosplus/
   plus each family's OFL.txt into .../octosplus/licenses/.
   All families SIL OFL 1.1, unmodified files, RFNs respected.
   Mojang's Mojangles is NOT included (all rights reserved);
   Rooyin Free / Noqte / Monocraft are the pixel lookalikes.
2. Report candidate hook points: AndroidUtilities.getTypeface,
   OctoGram appearance/font settings classes. Finalize the hook by
   hand against the real tree; never force.
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
from _common import parse_args, find_files  # noqa: E402

# family id -> (display fa, display en, regular file, medium, bold,
#               official repo, license)
FONTS = {
    "vazirmatn": ("وزیرمتن", "Vazirmatn", "Vazirmatn-Regular.ttf",
                  "Vazirmatn-Medium.ttf", "Vazirmatn-Bold.ttf",
                  "https://github.com/rastikerdar/vazirmatn", "OFL-1.1"),
    "estedad": ("استعداد", "Estedad", "Estedad-Regular.ttf",
                "Estedad-Medium.ttf", "Estedad-Bold.ttf",
                "https://github.com/aminabedi68/Estedad", "OFL-1.1"),
    "shabnam": ("شبنم", "Shabnam", "Shabnam-Regular.ttf",
                "Shabnam-Medium.ttf", "Shabnam-Bold.ttf",
                "https://github.com/rastikerdar/shabnam-font", "OFL-1.1"),
    "mikhak": ("میخک", "Mikhak", "Mikhak-Regular.ttf",
               "Mikhak-Medium.ttf", "Mikhak-Bold.ttf",
               "https://github.com/aminabedi68/Mikhak", "OFL-1.1"),
    # Minecraft-style pixel: fa+Latin in one family (default pixel pick)
    "rooyin": ("روییـن", "Rooyin Free (pixel)", "RooyinFree-Regular.ttf",
               "RooyinFree-Regular.ttf", "RooyinFree-Bold.ttf",
               "https://github.com/MDarvishi5124/Rooyin-for-Minecraft",
               "OFL-1.1 (verify bundled OFL.txt in release used)"),
    # Alt pixel pair: Noqte (fa) + Monocraft (Latin), needs fallback chain
    "noqte": ("نقطه", "Noqte (pixel)", "noqte.ttf", "noqte.ttf",
              "noqte.ttf", "https://github.com/mehdisadeghi/Noqte",
              "OFL-1.1"),
    "monocraft": ("", "Monocraft (pixel Latin)", "Monocraft.ttf",
                  "Monocraft.ttf", "Monocraft.ttf",
                  "https://github.com/IdreesInc/Monocraft", "OFL-1.1"),
    "lalezar": ("لاله‌زار", "Lalezar (display/titles only)",
                "Lalezar-Regular.ttf", "Lalezar-Regular.ttf",
                "Lalezar-Regular.ttf",
                "https://github.com/BornaIz/Lalezar", "OFL-1.1"),
    "jetbrainsmono": ("", "JetBrains Mono (code)",
                      "JetBrainsMono-Regular.ttf",
                      "JetBrainsMono-Medium.ttf",
                      "JetBrainsMono-Bold.ttf",
                      "https://github.com/JetBrains/JetBrainsMono",
                      "OFL-1.1"),
}

ASSETS_REL = "TMessagesProj/src/main/assets/fonts/octosplus"

# Java registry to drop in (finalize package path against base tree).
# Hook: in AndroidUtilities.getTypeface(String), before stock loading,
# if assetPath is fonts/rregular|rmedium|rbold.ttf and a family is
# selected, load OctoFonts.assetFor(weight) instead; on any exception
# fall through to stock. Mono asset -> jetbrainsmono if enabled.
# Pref: octosplus_font_family (default vazirmatn if fa/ar else system),
# octosplus_code_font_mono (bool), octosplus_pixel_size_bump (0/1/2sp).
# Settings row: OctoGram Appearance settings; preview each family in
# its own font: "سلام! Hello ۱۲۳". Changing family recreates activity.
OCTO_FONTS_JAVA = """\
package org.telegram.messenger;
// TEMPLATE — finalize against base tree. See FONTS.md.
public final class OctoFonts {
    public static String assetFor(String stockAsset) { return null; }
}
"""


def main():
    tree, apply = parse_args()
    download = "--download" in sys.argv[2:]
    print(f"fonts: {', '.join(FONTS)}")
    print(f"target assets: {ASSETS_REL}/ (+ licenses/ OFL.txt files)")
    if download and apply:
        print("TODO on VPS: download pinned releases from official "
              "repos listed in FONTS dict, verify checksums, pin them "
              "here, copy TTFs + OFL.txt into assets. Refuse any file "
              "whose bundled license is not OFL-1.1 (Rooyin check).")
    elif download:
        print("[dry-run] would download from official repos")
    hooks = find_files(tree, "**/AndroidUtilities.java")
    print(f"AndroidUtilities candidates: {hooks or 'NONE FOUND'}")
    settings = [p for p in find_files(tree, "**/*[Aa]ppearance*.java")]
    print(f"Appearance settings candidates: {settings[:10]}")
    if not hooks:
        print("Base tree differs from template — finalize by hand.")
        raise SystemExit(1)
    print("Next: add OctoFonts.java, hook getTypeface with stock "
          "fallback, add settings row. " +
          ("[apply: write files]" if apply else "[dry-run]"))


if __name__ == "__main__":
    main()
