# pixel-art-assets

A Claude Code skill that generates 2D pixel art game assets (character
sprite sheets, item icons, tilesets, scenes) as PNG files using Python +
Pillow. Deterministic, palette-locked, validated, Pygame-ready.

## Features

- Pure Python + Pillow. No network access, no external downloads.
- ASCII-only scripts: safe on any Windows locale (Big5 / CP950 included).
- Deterministic seeded generation: same spec, same PNG, git-friendly.
- Built-in validator: grid size, palette compliance, binary alpha,
  1px safe margin. Assets are checked before delivery.
- Sprite sheets ship with JSON metadata + a ready Pygame loading snippet.
- Never overwrites existing files (auto `_v2` suffix).

## Structure

```
pixel-art-assets/
  SKILL.md                       workflow + core principles
  scripts/
    pixel_canvas.py              drawing library (PixelCanvas, SpriteSheet)
    validate_asset.py            pre-delivery checks
  references/
    characters.md                proportions, walk cycles, Pygame loader
    items.md                     icon silhouettes, material shading
    scenes.md                    seamless tiles, maps, parallax layers
    style_cyber_decay.md         Hollow-Knight-like x decayed cyberpunk
  assets/
    palettes.json                db16 / db32 / sweetie16 / dq_classic /
                                 cyber_decay
  examples/
    gen_sample_assets.py         knight sheet, potion, grass tile
    gen_cyber_decay_set.py       insect chars, mech door, rusty revolver
```

## Install

Requirement: `pip install pillow`

**Per project** (recommended): copy the folder to

```
<your-project>/.claude/skills/pixel-art-assets/
```

**Global** (all projects on this machine):

- Windows: `%USERPROFILE%\.claude\skills\pixel-art-assets\`
- macOS / Linux: `~/.claude/skills/pixel-art-assets/`

Then just ask Claude Code things like "draw a 32x32 slime enemy" or
"make a rusty pipe tileset" and the skill triggers automatically.

## Standalone use (no Claude)

The scripts also work as a plain library:

```
python examples/gen_sample_assets.py
python scripts/validate_asset.py out/hero_knight.png --palette db32 --grid 32
```

## License / content policy

Original art only. The skill refuses to reproduce copyrighted or
trademarked characters.
