---
name: pixel-art-assets
description: Generate 2D pixel art game assets (character sprite sheets, item icons, tilesets and scenes) as PNG files using Python + Pillow, with palette control, deterministic seeds, Pygame-ready JSON metadata, and automatic validation. Use this skill whenever the user asks to create, draw, or generate pixel art, sprites, sprite sheets, game characters, item/inventory icons, tiles, tilesets, backgrounds, or scenes for a 2D game (Pygame or similar), even if they just say "draw a character for my game" or "make game assets".
---

# Pixel Art Assets

Generate professional pixel art game assets programmatically with Python + Pillow.
Three asset types are supported: **characters** (animated sprite sheets), **items**
(inventory icons), and **scenes** (tilesets + composed maps / backgrounds).

## Core principles (apply to every asset)

1. **Logical pixel grid.** Design at true resolution (16x16, 24x24, 32x32, 48x48).
   Never draw at display resolution. Scale up ONLY with nearest-neighbor
   (`Image.NEAREST`) for previews. Save both the 1x master and an 8x preview.
2. **Limited palette.** Pick every color from one palette in `assets/palettes.json`
   (db16, db32, sweetie16, dq_classic, cyber_decay). Small palettes force cohesion.
   Never use arbitrary RGB values mid-drawing.
3. **Deterministic output.** Seed all randomness (`random.Random(seed)`). The same
   spec must always produce the same PNG so assets are reproducible and diff-able
   in git.
4. **Light from top-left.** Highlight top/left edges, shade bottom/right. Use 2-3
   shades per material (base, shadow, highlight).
5. **Selective outline.** 1px outline in a darker shade of the region color (not
   pure black everywhere) keeps sprites readable against any background.
6. **Transparency.** Characters and items are RGBA with fully transparent
   backgrounds. Tiles are opaque squares.
7. **Validate before delivering.** Always run `scripts/validate_asset.py` on every
   output. Fix violations instead of shipping them.
8. **ASCII-only scripts.** Any generated .py file must contain only ASCII
   characters (comments included) so it runs on any Windows locale (Big5, etc.).
   Use plain text console output, no emoji.

## Workflow

### Step 0 - Understand the request
Determine: asset type (character / item / scene), logical size, palette, theme,
animation needs (for characters), and output directory. If the user has an
existing project palette, honor it; otherwise default to `db32`.

### Step 1 - Write a spec (JSON)
Every asset starts from a small spec dict. Example:

```json
{
  "type": "character",
  "name": "hero_knight",
  "size": 32,
  "palette": "db32",
  "directions": ["down", "left", "right", "up"],
  "frames_per_direction": 3,
  "seed": 20260716,
  "out_dir": "out"
}
```

### Step 2 - Generate with the helper library
Import `scripts/pixel_canvas.py`. It provides:

- `PixelCanvas(w, h)` - RGBA grid with `.px(x, y, color)`, `.rect`, `.line`,
  `.ellipse`, `.outline_region`, `.mirror_x()`, `.paste`, `.shade_bottom()`
- `load_palette(name)` - returns `{color_name: (r,g,b,a)}` from palettes.json
- `save_asset(canvas, path, scale=8)` - writes `name.png` (1x) and
  `name_preview.png` (nearest-neighbor scaled)
- `SpriteSheet` - assembles frames into a sheet (rows = directions, cols = frames)
  and writes a Pygame-ready `name.json` metadata file

Write a dedicated generator script per asset (e.g. `gen_hero_knight.py`) so the
user can re-run and tweak it. Keep the drawing code readable: name body parts,
draw back-to-front (cape -> body -> head -> face), reuse a `draw_frame(pose)`
function and vary only limbs between animation frames.

Detailed technique guides (read the one matching the asset type):
- `references/characters.md` - proportions, 4-direction poses, walk cycles,
  sprite sheet layout, Pygame loading snippet
- `references/items.md` - icon silhouettes, material shading (metal, wood,
  glass, potion liquid), Dragon-Quest-style item conventions
- `references/scenes.md` - tile types, seamless tiling, autotile edges,
  composing maps, parallax background layers
- `references/style_cyber_decay.md` - Hollow-Knight-like characters
  (bone masks, void eyes, silhouette bodies) in a decayed cyberpunk world:
  mech-hybrid split rule, rust/decay recipe, binary-alpha glow recipe.
  Read this whenever the project's art direction is dark, grim, insectoid,
  or cyberpunk.

### Step 3 - Validate
```
python scripts/validate_asset.py out/hero_knight.png --palette db32 --grid 32
```
Checks: dimensions are multiples of the grid, every opaque pixel's color is in
the declared palette, alpha is binary (0 or 255), and sprites are not touching
the frame border (1px safe margin). Exit code 0 = pass. Fix and re-run on failure.

### Step 4 - Deliver
Provide: the 1x PNG (the real game asset), the preview PNG, the metadata JSON
(for sheets), and the generator script. Show the preview to the user. Mention
the exact Pygame load snippet if the project is Pygame.

## Security and reliability rules

- No network access, no downloading fonts/images/models. Pillow only.
- Never overwrite existing user assets: if the output path exists, write
  `name_v2.png` style suffixes or ask.
- Generated scripts must not read/write outside the declared `out_dir` and the
  script's own directory.
- Do not embed copyrighted sprites or trademarked characters (no Mario, Pokemon,
  etc.). Original designs or generic archetypes (knight, slime, potion) only.

## Quick reference: recommended sizes

| Asset            | Size              | Notes                              |
|------------------|-------------------|------------------------------------|
| RPG character    | 16x16 or 32x32    | 32x32 allows facial detail         |
| Item icon        | 16x16 or 24x24    | Must read clearly at 1x            |
| Tile             | 16x16 or 32x32    | Match character grid               |
| Boss / large NPC | 48x48 or 64x64    | Keep palette identical to cast     |
| Scene / bg layer | multiples of tile | Compose from tiles, don't hand-paint |
