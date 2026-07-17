# pixel_canvas.py - core helper library for pixel art asset generation.
# ASCII-only. Depends only on Pillow. No network access.

import json
import os
from PIL import Image

_HERE = os.path.dirname(os.path.abspath(__file__))
_PALETTE_PATH = os.path.join(_HERE, "..", "assets", "palettes.json")

TRANSPARENT = (0, 0, 0, 0)


def load_palette(name):
    """Return {color_name: (r, g, b, a)} for a palette in palettes.json."""
    with open(_PALETTE_PATH, "r") as f:
        data = json.load(f)
    if name not in data:
        raise KeyError("Unknown palette '%s'. Available: %s"
                       % (name, ", ".join(sorted(data))))
    return {k: tuple(v) for k, v in data[name].items()}


class PixelCanvas(object):
    """A small RGBA pixel grid with drawing helpers.

    All coordinates are logical pixels. (0, 0) is top-left.
    Out-of-bounds writes are silently ignored so drawing code stays simple.
    """

    def __init__(self, width, height, fill=TRANSPARENT):
        self.w = int(width)
        self.h = int(height)
        self.img = Image.new("RGBA", (self.w, self.h), fill)
        self._pix = self.img.load()

    # --- primitives -------------------------------------------------------

    def px(self, x, y, color):
        if 0 <= x < self.w and 0 <= y < self.h:
            self._pix[x, y] = color

    def get(self, x, y):
        if 0 <= x < self.w and 0 <= y < self.h:
            return self._pix[x, y]
        return TRANSPARENT

    def rect(self, x, y, w, h, color):
        for yy in range(y, y + h):
            for xx in range(x, x + w):
                self.px(xx, yy, color)

    def hline(self, x, y, length, color):
        self.rect(x, y, length, 1, color)

    def vline(self, x, y, length, color):
        self.rect(x, y, 1, length, color)

    def line(self, x0, y0, x1, y1, color):
        """Bresenham line."""
        dx = abs(x1 - x0)
        dy = -abs(y1 - y0)
        sx = 1 if x0 < x1 else -1
        sy = 1 if y0 < y1 else -1
        err = dx + dy
        while True:
            self.px(x0, y0, color)
            if x0 == x1 and y0 == y1:
                break
            e2 = 2 * err
            if e2 >= dy:
                err += dy
                x0 += sx
            if e2 <= dx:
                err += dx
                y0 += sy

    def ellipse(self, cx, cy, rx, ry, color, fill=True):
        """Filled or hollow ellipse centered at (cx, cy)."""
        rx = max(rx, 0)
        ry = max(ry, 0)
        for yy in range(cy - ry, cy + ry + 1):
            for xx in range(cx - rx, cx + rx + 1):
                if rx == 0 and ry == 0:
                    inside = (xx == cx and yy == cy)
                else:
                    nx = (xx - cx) / float(rx if rx else 1)
                    ny = (yy - cy) / float(ry if ry else 1)
                    d = nx * nx + ny * ny
                    inside = d <= 1.0 if fill else 0.75 <= d <= 1.0
                if inside:
                    self.px(xx, yy, color)

    # --- composition ------------------------------------------------------

    def paste(self, other, x, y):
        """Paste another PixelCanvas at (x, y), skipping transparent pixels."""
        for yy in range(other.h):
            for xx in range(other.w):
                c = other.get(xx, yy)
                if c[3] != 0:
                    self.px(x + xx, y + yy, c)

    def mirror_x(self):
        """Return a horizontally flipped copy (for left/right facing)."""
        out = PixelCanvas(self.w, self.h)
        out.img = self.img.transpose(Image.FLIP_LEFT_RIGHT)
        out._pix = out.img.load()
        return out

    def shift(self, dx, dy):
        """Return a copy shifted by (dx, dy). Useful for walk-cycle bob."""
        out = PixelCanvas(self.w, self.h)
        out.paste(self, dx, dy)
        return out

    # --- finishing --------------------------------------------------------

    def outline_region(self, outline_color, targets=None):
        """Draw a 1px outline around opaque pixels.

        targets: optional set of colors to outline around; default = any
        opaque pixel. The outline is drawn on transparent neighbors only,
        so existing art is never overwritten.
        """
        to_draw = []
        for y in range(self.h):
            for x in range(self.w):
                c = self.get(x, y)
                if c[3] == 0:
                    continue
                if targets is not None and c not in targets:
                    continue
                for nx, ny in ((x + 1, y), (x - 1, y), (x, y + 1), (x, y - 1)):
                    if self.get(nx, ny)[3] == 0:
                        to_draw.append((nx, ny))
        for x, y in to_draw:
            self.px(x, y, outline_color)

    def replace_color(self, old, new):
        for y in range(self.h):
            for x in range(self.w):
                if self.get(x, y) == old:
                    self.px(x, y, new)

    def scaled(self, factor):
        """Nearest-neighbor scaled copy as a PIL Image."""
        return self.img.resize((self.w * factor, self.h * factor),
                               Image.NEAREST)


def save_asset(canvas, path, scale=8):
    """Write the 1x PNG and an *_preview.png scaled copy.

    Refuses to overwrite an existing file: writes name_v2.png etc. instead.
    Returns (asset_path, preview_path).
    """
    base, ext = os.path.splitext(path)
    if ext.lower() != ".png":
        ext = ".png"
    final = base + ext
    v = 2
    while os.path.exists(final):
        final = "%s_v%d%s" % (base, v, ext)
        v += 1
    os.makedirs(os.path.dirname(os.path.abspath(final)), exist_ok=True)
    canvas.img.save(final)
    preview = os.path.splitext(final)[0] + "_preview.png"
    canvas.scaled(scale).save(preview)
    return final, preview


class SpriteSheet(object):
    """Assemble animation frames into a sheet with Pygame-ready metadata.

    Layout: one row per direction, one column per frame.
    Metadata JSON schema:
    {
      "frame_width": int, "frame_height": int,
      "directions": {"down": row_index, ...},
      "frames_per_direction": int,
      "fps_hint": int
    }
    """

    def __init__(self, frame_w, frame_h, directions, frames_per_direction,
                 fps_hint=8):
        self.fw = frame_w
        self.fh = frame_h
        self.directions = list(directions)
        self.n = frames_per_direction
        self.fps = fps_hint
        self.sheet = PixelCanvas(self.fw * self.n,
                                 self.fh * len(self.directions))

    def put(self, direction, frame_index, canvas):
        row = self.directions.index(direction)
        self.sheet.paste(canvas, frame_index * self.fw, row * self.fh)

    def save(self, path, scale=8):
        asset, preview = save_asset(self.sheet, path, scale)
        meta = {
            "frame_width": self.fw,
            "frame_height": self.fh,
            "directions": {d: i for i, d in enumerate(self.directions)},
            "frames_per_direction": self.n,
            "fps_hint": self.fps,
        }
        meta_path = os.path.splitext(asset)[0] + ".json"
        with open(meta_path, "w") as f:
            json.dump(meta, f, indent=2)
        return asset, preview, meta_path
