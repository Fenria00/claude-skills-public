# validate_asset.py - verify a generated pixel art PNG before delivery.
# ASCII-only. Usage:
#   python validate_asset.py path/to/asset.png --palette db32 --grid 32
#       [--opaque] [--no-margin-check]
# Exit code 0 = all checks passed.

import argparse
import json
import os
import sys
from PIL import Image

_HERE = os.path.dirname(os.path.abspath(__file__))
_PALETTE_PATH = os.path.join(_HERE, "..", "assets", "palettes.json")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("path")
    ap.add_argument("--palette", required=True)
    ap.add_argument("--grid", type=int, required=True,
                    help="logical tile/frame size, e.g. 16 or 32")
    ap.add_argument("--opaque", action="store_true",
                    help="asset is expected fully opaque (tiles, scenes)")
    ap.add_argument("--no-margin-check", action="store_true",
                    help="skip the 1px transparent border check")
    args = ap.parse_args()

    errors = []

    with open(_PALETTE_PATH, "r") as f:
        palettes = json.load(f)
    if args.palette not in palettes:
        print("FAIL: unknown palette '%s'" % args.palette)
        sys.exit(2)
    allowed = set(tuple(v[:3]) for v in palettes[args.palette].values())

    img = Image.open(args.path).convert("RGBA")
    w, h = img.size
    pix = img.load()

    # 1. Grid check
    if w % args.grid != 0 or h % args.grid != 0:
        errors.append("size %dx%d is not a multiple of grid %d"
                      % (w, h, args.grid))

    # 2. Palette + alpha checks
    bad_colors = set()
    bad_alpha = 0
    opaque_count = 0
    for y in range(h):
        for x in range(w):
            r, g, b, a = pix[x, y]
            if a == 0:
                continue
            if a != 255:
                bad_alpha += 1
                continue
            opaque_count += 1
            if (r, g, b) not in allowed:
                bad_colors.add((r, g, b))
    if bad_alpha:
        errors.append("%d pixels have partial alpha (must be 0 or 255)"
                      % bad_alpha)
    if bad_colors:
        sample = sorted(bad_colors)[:8]
        errors.append("%d colors outside palette '%s', e.g. %s"
                      % (len(bad_colors), args.palette, sample))
    if opaque_count == 0:
        errors.append("image is fully transparent")

    # 3. Opaqueness expectation
    if args.opaque:
        transparent = w * h - opaque_count - 0
        if transparent > 0:
            errors.append("expected fully opaque asset but found "
                          "transparent pixels")

    # 4. Safe margin (sprites should not touch the frame border)
    if not args.opaque and not args.no_margin_check:
        touching = 0
        for x in range(w):
            if pix[x, 0][3] != 0 or pix[x, h - 1][3] != 0:
                touching += 1
        for y in range(h):
            if pix[0, y][3] != 0 or pix[w - 1, y][3] != 0:
                touching += 1
        if touching:
            errors.append("%d opaque pixels touch the border "
                          "(keep a 1px margin)" % touching)

    if errors:
        print("FAIL: %s" % args.path)
        for e in errors:
            print("  - " + e)
        sys.exit(1)
    print("PASS: %s (%dx%d, %d opaque px, palette=%s)"
          % (args.path, w, h, opaque_count, args.palette))
    sys.exit(0)


if __name__ == "__main__":
    main()
