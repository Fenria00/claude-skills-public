# test_gen.py - exercise the skill: character sheet, item icon, tile.
# ASCII-only.

import random
import sys
import os

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "scripts"))
from pixel_canvas import PixelCanvas, SpriteSheet, load_palette, save_asset

SIZE = 32
pal = load_palette("db32")
OUT = os.path.join(os.path.dirname(__file__), "out")

# ---------------------------------------------------------------- character

def draw_knight(direction, pose):
    c = PixelCanvas(SIZE, SIZE)
    bob = 1 if pose in ("A", "C") else 0
    cx = SIZE // 2  # 16

    armor = pal["heather"]
    armor_hi = pal["light_steel"]
    armor_sh = pal["topaz"]
    skin = pal["pancho"]
    skin_sh = pal["twine"]
    plume = pal["brown_red"]
    dark = pal["valhalla"]
    belt = pal["oiled_cedar"]

    # legs: extended leg depends on pose
    ly = 23 + bob
    if pose == "A":
        lext, rext = 2, 0
    elif pose == "C":
        lext, rext = 0, 2
    else:
        lext, rext = 1, 1
    # left leg
    c.rect(cx - 5, ly, 3, 4 + lext, armor_sh)
    c.rect(cx - 5, ly + 3 + lext, 3, 1, dark)  # boot
    # right leg
    c.rect(cx + 2, ly, 3, 4 + rext, armor_sh)
    c.rect(cx + 2, ly + 3 + rext, 3, 1, dark)

    # torso
    ty = 17 + bob
    c.rect(cx - 6, ty, 12, 7, armor)
    c.hline(cx - 6, ty, 12, armor_hi)          # shoulder highlight
    c.hline(cx - 6, ty + 5, 12, belt)          # belt
    c.rect(cx - 6, ty + 1, 2, 4, armor_sh)     # side shade

    # arms swing opposite to legs
    asw = {"A": (1, -1), "B": (0, 0), "C": (-1, 1)}[pose]
    c.rect(cx - 8, ty + 1 + asw[0], 2, 5, armor_sh)
    c.rect(cx + 6, ty + 1 + asw[1], 2, 5, armor_sh)
    c.rect(cx - 8, ty + 5 + asw[0], 2, 1, skin)   # hands
    c.rect(cx + 6, ty + 5 + asw[1], 2, 1, skin)

    # head (helmet)
    hy = 6 + bob
    c.rect(cx - 6, hy, 12, 11, armor)
    c.hline(cx - 6, hy, 12, armor_hi)
    c.rect(cx - 6, hy + 8, 12, 3, skin)          # face lower part
    c.hline(cx - 6, hy + 10, 12, skin_sh)        # chin shade
    c.rect(cx - 5, hy - 2, 2, 2, plume)          # plume
    c.rect(cx - 3, hy - 3, 2, 3, plume)

    # face by direction
    if direction == "down":
        c.rect(cx - 4, hy + 8, 2, 1, dark)
        c.rect(cx + 2, hy + 8, 2, 1, dark)
    elif direction == "left":
        c.rect(cx - 5, hy + 8, 2, 1, dark)
    elif direction == "up":
        pass  # back of helmet, no face
    c.hline(cx - 6, hy + 6, 12, armor_sh)        # visor slit

    c.outline_region(dark)
    return c


directions = ["down", "left", "right", "up"]
sheet = SpriteSheet(SIZE, SIZE, directions, 3, fps_hint=8)
for d in directions:
    src = "left" if d == "right" else d
    for i, pose in enumerate(["A", "B", "C"]):
        frame = draw_knight(src, pose)
        if d == "right":
            frame = frame.mirror_x()
        sheet.put(d, i, frame)
a, p, m = sheet.save(os.path.join(OUT, "hero_knight.png"))
print("character:", a, p, m)

# ---------------------------------------------------------------- item icon

def draw_potion():
    c = PixelCanvas(16, 16)
    glass_hi = pal["white"]
    liquid = pal["mandy"]
    liquid_dk = pal["brown_red"]
    cork = pal["rope"]
    dark = pal["valhalla"]

    # bottle body (round flask)
    c.ellipse(8, 9, 4, 4, liquid)
    c.hline(5, 12, 7, liquid_dk)              # bottom shade
    c.rect(7, 3, 3, 3, glass_hi)              # neck (empty glass)
    c.rect(7, 2, 3, 1, cork)                  # cork
    c.rect(6, 6, 2, 2, glass_hi)              # reflection
    c.px(6, 8, glass_hi)
    c.outline_region(dark)
    return c

a, p = save_asset(draw_potion(), os.path.join(OUT, "potion_red.png"))
print("item:", a, p)

# ---------------------------------------------------------------- tile

def draw_grass(seed):
    c = PixelCanvas(16, 16)
    rng = random.Random(seed)
    base = pal["christi"]
    dk = pal["dell"]
    hi = pal["atlantis"]
    c.rect(0, 0, 16, 16, base)
    for _ in range(10):                        # seeded noise, edges quiet
        x = rng.randint(1, 14)
        y = rng.randint(1, 14)
        c.px(x, y, dk if rng.random() < 0.6 else hi)
    # tuft
    tx, ty = rng.randint(3, 11), rng.randint(3, 11)
    c.px(tx, ty, hi)
    c.px(tx - 1, ty + 1, dk)
    c.px(tx + 1, ty + 1, dk)
    return c

a, p = save_asset(draw_grass(20260716), os.path.join(OUT, "tile_grass.png"))
print("tile:", a, p)

# composed 3x3 seam test
tile = draw_grass(20260716)
scene = PixelCanvas(48, 48)
for gy in range(3):
    for gx in range(3):
        scene.paste(tile, gx * 16, gy * 16)
a, p = save_asset(scene, os.path.join(OUT, "grass_3x3_seamtest.png"))
print("seamtest:", a, p)
