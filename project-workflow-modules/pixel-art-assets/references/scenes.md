# Scenes: tilesets, maps, and backgrounds

Never hand-paint a whole scene. Build a small tileset, then compose a map
from tile indices. This keeps memory small and lets the user reuse tiles
in Pygame.

## Minimal viable tileset (16x16 or 32x32 per tile)

- grass (2 variants: plain + tufted, to break repetition)
- dirt / path
- water (plus water edge tile)
- tree (may span 1x2 tiles: canopy + trunk)
- rock / cliff
- wall + floor (for interiors)

## Seamless tiling

A tile must connect to itself on all sides:
- Keep border pixels "quiet": no strong detail within 1px of tile edges,
  or make edge rows/columns match exactly (left edge == right edge,
  top == bottom).
- Test by pasting the tile in a 3x3 block and looking for visible seams
  or obvious repetition. Add 1-3 noise pixels (seeded!) to variants.

## Edges and transitions (simple autotile)

For terrain A meeting terrain B (grass -> water), draw 4 edge tiles
(N, S, E, W) and 4 corner tiles. For a small game, a cheaper trick:
give water a 1px darker top edge inside the tile so any grass above it
reads as a bank.

## Composing a map

Represent the map as a 2D list of tile ids, render with paste():

```python
TILES = {0: grass, 1: dirt, 2: water}
MAP = [
    [0, 0, 1, 0],
    [0, 1, 1, 0],
    [2, 2, 0, 0],
]
scene = PixelCanvas(len(MAP[0]) * T, len(MAP) * T)
for gy, row in enumerate(MAP):
    for gx, tid in enumerate(row):
        scene.paste(TILES[tid], gx * T, gy * T)
```

Save the tileset PNG, the composed scene PNG (marketing / mockup), and the
MAP as JSON so the game loads tiles + map data, not the composed image.

## Parallax backgrounds (side-scrollers)

3 layers, each a full-width opaque canvas:
- far: sky gradient made of 3-4 horizontal palette bands + sun/moon disc
- mid: mountain/city silhouettes in 1-2 dark tones
- near: ground/trees with the most detail
Scroll speeds in-game: far 0.2x, mid 0.5x, near 1.0x.
Make each layer's left and right edges match (wrap-around) by drawing
features with x positions modulo the width.

## Validation notes

Tiles and scene layers are opaque: validate with `--opaque` and
`--grid <tile_size>`. Sprites placed IN scenes keep transparency and are
validated separately.
