# Characters: sprite sheets and walk cycles

## Proportions

- **16x16 (chibi)**: head ~7px tall, body ~6px, legs ~3px. No facial detail
  beyond 2px eyes.
- **32x32 (standard RPG)**: head 12-14px, torso 10px, legs 8px. Eyes 2x2,
  room for hair, helmet, weapon.
- Head is intentionally oversized (40-45% of height) - this is the classic
  JRPG look and keeps faces readable.
- Keep the character 1px inside the frame on all sides (validator enforces it).

## Draw order (back to front)

1. cape / shield on back
2. legs
3. torso / clothes
4. arms
5. head + hair / helmet
6. face (eyes, mouth)
7. held item (front hand)
8. finally `outline_region()` with a very dark palette color (e.g. valhalla
   in db32), NOT pure black unless the palette's black is the darkest tone.

## Shading

Pick 3 tones per material from the palette: shadow / base / highlight.
Light comes from top-left:
- top row of hair and shoulders: highlight
- under the chin, under arms, inner legs: shadow
- 1-2px highlight is enough; do not gradient.

## The 4-direction convention (RPG Maker style)

Sheet rows top to bottom: **down, left, right, up**. This matches most
tutorials and tools. Generate `right` by `mirror_x()` of `left` (then fix
asymmetric details like a sword hand if needed).

## Walk cycle (3 frames, ping-pong)

Frames: A (left foot forward), B (idle/contact), C (right foot forward).
Play as A-B-C-B loop for a 4-step cycle from 3 drawings.

Per frame changes ONLY:
- swap which leg is extended (1-2px)
- opposite arm swings with opposite leg (1px)
- body bob: shift the whole head+torso down 1px on A and C
  (use `canvas.shift(0, 1)` on the upper-body sub-canvas, or draw with a
  `bob` offset parameter)

Structure the generator as:

```python
def draw_frame(pal, direction, pose):
    c = PixelCanvas(SIZE, SIZE)
    bob = 1 if pose in ("A", "C") else 0
    # ... draw using bob and pose to offset limbs ...
    return c
```

## Idle / extra animations

- idle: 2 frames, blink (eyes 1px shorter) every other frame
- attack: 3 frames - windup (weapon back), strike (weapon extended,
  body leans 1px), recover (frame B)
- hurt: single frame, body shifted 1px, eyes as x or closed

## Pygame loading snippet (give this to the user)

```python
import json
import pygame

def load_sheet(png_path):
    meta = json.load(open(png_path.replace(".png", ".json")))
    sheet = pygame.image.load(png_path).convert_alpha()
    fw, fh = meta["frame_width"], meta["frame_height"]
    frames = {}
    for d, row in meta["directions"].items():
        frames[d] = [
            sheet.subsurface(pygame.Rect(i * fw, row * fh, fw, fh))
            for i in range(meta["frames_per_direction"])
        ]
    return frames, meta["fps_hint"]
```

Scale in-game with `pygame.transform.scale_by(surf, k)` (integer k only).
