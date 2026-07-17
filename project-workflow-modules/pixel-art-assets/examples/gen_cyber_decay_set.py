# gen_cyber_decay_set.py - Hollow-Knight x decayed-cyberpunk asset batch.
# ASCII-only. Assets:
#   1. bug_wanderer   - bipedal insect character, 48x48
#   2. mech_door      - mechanical sliding door, 48x64
#   3. roulette_gun   - rusty mechanical revolver, 48x32
#   4. ladybug_hybrid - half-mech half-shadow ladybug, 48x48
#   5. merchant       - sitting vendor with cloth and goods, 64x48

import os
import random
import sys

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "scripts"))
from pixel_canvas import PixelCanvas, load_palette, save_asset

pal = load_palette("cyber_decay")
OUT = os.path.join(os.path.dirname(__file__), "out_cyber")
RNG = random.Random(20260716)

VOID = pal["void"]


def rust_patch(c, x, y, rng, n=5):
    """Small clustered rust blob around (x, y)."""
    tones = [pal["rust_dark"], pal["rust"], pal["rust_lite"]]
    for _ in range(n):
        dx = rng.randint(-2, 2)
        dy = rng.randint(-1, 2)
        if c.get(x + dx, y + dy)[3] != 0:
            c.px(x + dx, y + dy, tones[rng.randint(0, 2)])


def glow(c, x, y, core, dim, w=1, h=1):
    """Neon core with 1px dim halo (binary alpha friendly)."""
    for yy in range(y - 1, y + h + 1):
        for xx in range(x - 1, x + w + 1):
            c.px(xx, yy, dim)
    c.rect(x, y, w, h, core)


# ------------------------------------------------------------------ 1
def bug_wanderer():
    c = PixelCanvas(48, 48)
    cloak = pal["dark_violet"]
    cloak_sh = pal["shadow"]
    rim = pal["dusk"]

    # thin legs
    c.vline(20, 38, 7, cloak_sh)
    c.vline(21, 38, 7, cloak)
    c.vline(27, 38, 7, cloak_sh)
    c.vline(28, 38, 7, cloak)
    c.hline(19, 44, 3, cloak_sh)   # feet
    c.hline(27, 44, 3, cloak_sh)

    # teardrop cloak body (rows widen downward)
    for i, (y, half) in enumerate([(21, 3), (23, 4), (25, 5), (27, 6),
                                   (29, 7), (31, 7), (33, 7), (35, 6),
                                   (37, 5)]):
        c.rect(24 - half, y, half * 2, 2, cloak)
    # shading: bottom + right of cloak
    c.rect(24, 33, 7, 4, cloak_sh)
    c.rect(20, 36, 9, 2, cloak_sh)
    # rim light top-left
    c.line(21, 21, 18, 28, rim)
    # thin arms hanging
    c.vline(16, 25, 8, cloak_sh)
    c.vline(32, 25, 8, cloak_sh)

    # chest core (single glow accent)
    glow(c, 23, 26, pal["cyan"], pal["cyan_dim"], 2, 2)

    # bone mask head
    bone, bhi, bdk = pal["bone"], pal["bone_hi"], pal["bone_dark"]
    c.ellipse(24, 14, 8, 7, bone)
    # highlight top-left, shade bottom
    c.ellipse(22, 12, 5, 3, bhi)
    c.hline(19, 20, 11, bdk)
    c.hline(20, 19, 4, bdk)

    # horns: two curved spikes
    c.line(18, 9, 13, 3, bone)
    c.line(19, 9, 14, 3, bhi)
    c.line(13, 3, 12, 2, bdk)
    c.line(30, 9, 35, 3, bone)
    c.line(29, 9, 34, 3, bone)
    c.line(35, 3, 36, 2, bdk)

    # huge void eyes (vertical ovals)
    c.rect(20, 12, 2, 5, VOID)
    c.rect(27, 12, 2, 5, VOID)

    c.outline_region(VOID)
    return c


# ------------------------------------------------------------------ 2
def mech_door():
    c = PixelCanvas(48, 64)
    rng = random.Random(11)
    m, ml, mh, md = pal["metal"], pal["metal_lite"], pal["metal_hi"], pal["metal_dark"]

    # frame
    c.rect(8, 3, 32, 58, md)
    c.rect(9, 4, 30, 56, m)
    # door panels (inset)
    c.rect(12, 7, 24, 51, ml)
    c.rect(12, 7, 24, 1, mh)              # top edge light
    c.vline(12, 7, 51, mh)                # left edge light
    # center seam (sliding split)
    c.vline(23, 7, 51, md)
    c.vline(24, 7, 51, md)
    # horizontal panel seams
    for y in (20, 34):
        c.hline(12, y, 24, md)
    # vents on upper panels
    for i in range(3):
        c.hline(15, 10 + i * 3, 5, md)
        c.hline(28, 10 + i * 3, 5, md)
    # frame rivets with drip streaks
    for y in range(7, 58, 9):
        for x in (10, 37):
            c.px(x, y, mh)
            c.px(x, y + 1, md)
            if rng.random() < 0.6:
                c.vline(x, y + 2, rng.randint(2, 4), pal["rust_dark"])
    # hazard stripe band (worn)
    for x in range(12, 36):
        for y in range(48, 54):
            col = pal["amber"] if ((x + y) // 3) % 2 == 0 else VOID
            c.px(x, y, col)
    for _ in range(26):                    # wear: chip stripes back to metal
        c.px(rng.randint(12, 35), rng.randint(48, 53), ml)
    c.hline(12, 54, 24, md)
    # keypad on frame, right side
    c.rect(36, 26, 3, 5, md)
    c.px(37, 27, pal["green"])
    c.px(37, 29, pal["green_dim"])
    # warning light embedded in top frame
    glow(c, 23, 3, pal["amber"], pal["amber_dim"], 2, 1)
    # cable sagging from top-right
    c.line(40, 5, 44, 9, md)
    c.line(44, 9, 43, 14, md)
    c.px(43, 15, pal["cyan"])              # frayed spark
    # rust: bottom corners and lower panel
    for (rx, ry) in [(13, 56), (34, 56), (12, 44), (35, 40), (20, 57)]:
        rust_patch(c, rx, ry, rng, 7)
    # grime at ground contact
    for x in range(9, 39):
        if rng.random() < 0.5:
            c.px(x, 59, pal["shadow"])

    c.outline_region(VOID)
    return c


# ------------------------------------------------------------------ 3
def roulette_gun():
    c = PixelCanvas(48, 32)
    rng = random.Random(7)
    m, ml, mh, md = pal["metal"], pal["metal_lite"], pal["metal_hi"], pal["metal_dark"]

    # barrel pointing left
    c.rect(4, 11, 18, 5, m)
    c.hline(4, 11, 18, mh)                 # top glint
    c.hline(4, 15, 18, md)                 # under shade
    c.rect(3, 11, 1, 5, md)                # muzzle
    c.px(3, 13, VOID)                      # bore

    # cylinder (the roulette): big drum with chambers
    c.ellipse(27, 15, 7, 7, ml)
    c.ellipse(25, 13, 3, 2, mh)            # top-left sheen
    for yy in range(18, 23):               # bottom shade arc
        for xx in range(21, 34):
            if c.get(xx, yy) == ml:
                c.px(xx, yy, m)
    # chamber holes (visible three)
    c.ellipse(24, 15, 1, 1, VOID)
    c.ellipse(29, 12, 1, 1, VOID)
    c.ellipse(29, 18, 1, 1, VOID)
    # cylinder pin
    c.px(27, 15, md)

    # top strap + frame over cylinder
    c.rect(20, 8, 16, 2, m)
    c.hline(20, 8, 16, mh)
    # hammer at rear
    c.rect(36, 8, 2, 3, md)
    c.px(38, 7, md)
    # frame behind cylinder into grip
    c.rect(34, 10, 4, 8, m)
    # grip (worn wood-ish rust tones), diagonal
    for i in range(9):
        c.rect(36 + i // 2, 17 + i, 5, 1, pal["rust"])
    for i in range(9):
        c.px(36 + i // 2, 17 + i, pal["rust_lite"])
        c.px(40 + i // 2, 17 + i, pal["rust_dark"])
    # trigger guard
    c.line(28, 22, 30, 25, md)
    c.line(30, 25, 33, 25, md)
    c.line(33, 25, 34, 22, md)
    c.px(31, 22, md)                       # trigger

    # cyber touch: one amber status LED on frame
    glow(c, 35, 11, pal["amber"], pal["amber_dim"])

    # rust patches on barrel and cylinder
    for (rx, ry) in [(8, 14), (15, 12), (23, 19), (31, 17)]:
        rust_patch(c, rx, ry, rng, 4)

    c.outline_region(VOID)
    return c


# ------------------------------------------------------------------ 4
def ladybug_hybrid():
    c = PixelCanvas(48, 48)
    rng = random.Random(3)
    m, ml, mh, md = pal["metal"], pal["metal_lite"], pal["metal_hi"], pal["metal_dark"]

    # dome shell
    c.ellipse(24, 26, 14, 11, pal["blood_dark"])
    # organic left half: blood red top fading into shadow
    for yy in range(15, 38):
        for xx in range(10, 24):
            if c.get(xx, yy)[3] == 0:
                continue
            if yy < 22:
                c.px(xx, yy, pal["blood"])
            elif yy > 30:
                c.px(xx, yy, pal["shadow"])
    # void spots on organic half
    for (sx, sy) in [(14, 22), (19, 18), (17, 28)]:
        c.ellipse(sx, sy, 1, 1, VOID)
    # dissolve: shadow flecks drifting off the left edge
    for _ in range(8):
        fx = rng.randint(4, 9)
        fy = rng.randint(18, 34)
        c.px(fx, fy, pal["shadow"])

    # mechanical right half: plated metal
    for yy in range(15, 38):
        for xx in range(24, 39):
            if c.get(xx, yy)[3] != 0:
                c.px(xx, yy, m)
    # plate highlight and seams
    for yy in range(16, 21):
        for xx in range(25, 34):
            if c.get(xx, yy)[3] != 0:
                c.px(xx, yy, ml)
    c.hline(25, 24, 12, md)
    c.hline(26, 31, 10, md)
    c.vline(31, 16, 21, md)
    # rivets
    for (rx, ry) in [(27, 26), (34, 26), (28, 34), (33, 20)]:
        c.px(rx, ry, mh)
        c.px(rx, ry + 1, md)
    # center split seam
    c.vline(24, 15, 23, VOID)

    # head: small dark dome at top
    c.ellipse(24, 13, 5, 4, pal["dark_violet"])
    c.hline(21, 16, 7, pal["shadow"])
    # single glow lens on mech side of head
    glow(c, 26, 12, pal["cyan"], pal["cyan_dim"], 2, 2)
    # organic side faint void eye
    c.rect(21, 12, 1, 3, VOID)

    # antennae: left organic curved, right straight mech with tip
    c.line(21, 9, 17, 5, pal["shadow"])
    c.px(16, 5, pal["shadow"])
    c.line(27, 9, 31, 4, md)
    c.px(32, 3, pal["amber_dim"])

    # legs: 3 per side
    for i, lx in enumerate((13, 17, 21)):
        c.line(lx, 36, lx - 2, 41, pal["shadow"])
    for i, lx in enumerate((27, 31, 35)):
        c.line(lx, 36, lx + 2, 41, md)
        c.px(lx + 2, 41, mh)

    # rust on mech plates
    for (rx, ry) in [(36, 30), (29, 36)]:
        rust_patch(c, rx, ry, rng, 3)

    c.outline_region(VOID)
    return c


# ------------------------------------------------------------------ 5
def merchant():
    c = PixelCanvas(64, 48)
    rng = random.Random(5)

    # ground cloth: worn trapezoid
    cl, cld = pal["cloth"], pal["cloth_dark"]
    for i, y in enumerate(range(36, 45)):
        x0 = 14 - i
        x1 = 50 + i
        c.hline(x0, y, x1 - x0 + 1, cl)
    c.hline(5, 44, 55, cld)                 # front edge
    for fx in (22, 34, 46):                 # fold lines
        c.line(fx, 36, fx - 3, 44, cld)
    for _ in range(10):                     # stains / wear
        c.px(rng.randint(8, 56), rng.randint(37, 43), cld)

    # merchant sitting at left, hunched
    cloak, csh, rim = pal["dark_violet"], pal["shadow"], pal["dusk"]
    # round sitting body
    c.ellipse(18, 32, 8, 7, cloak)
    c.rect(10, 36, 17, 3, cloak)            # skirt spreading on ground
    for yy in range(33, 40):                # bottom shade
        for xx in range(12, 27):
            if c.get(xx, yy) == cloak:
                if yy > 35 or xx > 20:
                    c.px(xx, yy, csh)
    c.line(12, 27, 10, 32, rim)             # rim light
    # thin arms folded forward
    c.line(24, 30, 28, 34, csh)
    c.px(28, 35, csh)

    # bone mask head, slightly sunk (hunched)
    bone, bhi, bdk = pal["bone"], pal["bone_hi"], pal["bone_dark"]
    c.ellipse(18, 21, 6, 5, bone)
    c.ellipse(16, 19, 3, 2, bhi)
    c.hline(14, 25, 9, bdk)
    # drooping antennae
    c.line(14, 17, 10, 15, bone)
    c.line(10, 15, 9, 18, bdk)
    c.line(22, 17, 26, 14, bone)
    c.line(26, 14, 27, 17, bdk)
    # tired void eyes (slightly tilted)
    c.rect(15, 20, 2, 3, VOID)
    c.rect(20, 20, 2, 3, VOID)

    # goods on the cloth ------------------------------------------
    m, ml, mh, md = pal["metal"], pal["metal_lite"], pal["metal_hi"], pal["metal_dark"]
    # 1) potion bottle with dim cyan liquid
    c.rect(34, 30, 4, 7, pal["cyan_dim"])
    c.rect(34, 30, 4, 2, mh)                # glass top empty
    c.px(34, 33, pal["cyan"])               # inner glint
    c.rect(35, 28, 2, 2, cld)               # cork
    # 2) coin stack
    c.rect(43, 34, 5, 1, pal["amber"])
    c.rect(42, 35, 6, 1, pal["amber_dim"])
    c.rect(43, 36, 5, 1, pal["amber"])
    c.px(44, 34, pal["bone_hi"])            # sparkle
    # 3) gear
    c.ellipse(54, 33, 3, 3, m)
    c.ellipse(54, 33, 1, 1, VOID)           # hub hole
    for (gx, gy) in [(54, 29), (54, 37), (50, 33), (58, 33),
                     (51, 30), (57, 30), (51, 36), (57, 36)]:
        c.px(gx, gy, ml)
    c.px(52, 31, mh)
    # 4) single bullet lying flat
    c.rect(44, 39, 4, 2, ml)
    c.rect(47, 39, 2, 2, pal["rust_lite"])
    c.px(44, 39, mh)

    c.outline_region(VOID)
    return c


# ------------------------------------------------------------------ main
jobs = [
    ("bug_wanderer", bug_wanderer, 8),
    ("mech_door", mech_door, 8),
    ("roulette_gun", roulette_gun, 8),
    ("ladybug_hybrid", ladybug_hybrid, 8),
    ("merchant", merchant, 8),
]
for name, fn, scale in jobs:
    a, p = save_asset(fn(), os.path.join(OUT, name + ".png"), scale)
    print(name, "->", a)
