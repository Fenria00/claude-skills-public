# Style guide: Hollow-Knight-like characters in a decayed cyberpunk world

Use palette `cyber_decay`. This guide overrides generic advice in
characters.md / items.md when the project uses this art direction.

## Character formula (Hollow Knight influence)

1. **Bone-white mask head, dark everything else.** The head/mask uses
   bone_hi / bone / bone_dark. Body, cloak and limbs are near-silhouette:
   shadow and dark_violet with dusk only as a rim light.
2. **Huge black eyes.** Eyes are void-colored voids, 2-4px wide, vertically
   oval, no pupils, no whites. They carry all the emotion; spacing and tilt
   set the mood (wide apart = innocent, tilted inward = sinister).
3. **Horns / antennae define the silhouette.** Every character gets a unique
   head shape: curved horns, straight spikes, drooping antennae. Test the
   silhouette in one flat color first.
4. **Thin limbs, heavy body.** Limbs 1-2px wide, bodies round or teardrop.
   Grim Beholder-style posture: slight hunch, heads slightly sunk.
5. **One glow accent per character.** A single cyan / amber / pink detail
   (eye lens, chest core, implant) at most. Misery first, neon second.

## The mech-hybrid rule (half machine characters)

Split along a clean vertical or diagonal line. Organic side follows the
formula above; mechanical side uses metal tones with:
- 1px panel seam lines in metal_dark
- 2x2 or 1x1 rivets (metal_hi dot with metal_dark below)
- exactly one glowing lens (glow recipe below)
Do not mirror details across the split - asymmetry sells the hybrid.

## Decay recipe (apply to all metal objects)

- Base object in metal / metal_lite with metal_hi top-left edges.
- Rust eats from bottom and from corners: irregular patches of rust_dark ->
  rust -> rust_lite (seeded random blobs, 2-6px, clustered low).
- Streaks: 1px vertical rust_dark drips under bolts and seams, 2-4px long.
- Scratches: 1-2 diagonal metal_hi single-pixel lines on upper surfaces.
- Grime: replace a few metal pixels near the ground with shadow.

## Glow recipe (alpha must stay binary, so fake the bloom)

- Core: 1-4px of the bright neon color (cyan / amber / pink / green).
- Halo: surround core with the matching *_dim color, 1px thick.
- Optional 2nd halo on dark backgrounds only: dark_violet.
Never gradient more than these 2-3 steps.

## Objects that sell "decayed cyberpunk"

hazard stripes (amber/void diagonals, worn: erase seeded pixels), exposed
cables (1px dark lines with a sagging curve, one cyan pixel where frayed),
CRT/keypad panels (metal_dark inset + 2-3 green or cyan pixels), warning
lights (amber glow recipe), vents (2px slats in metal_dark), broken pipes,
bullet holes (void pixel + metal_dark ring).

## Scenes

Backgrounds stay in shadow / dark_violet / dusk so bone-white characters
pop. Ground is metal grating or cracked concrete (dusk + shadow cracks).
Neon signage in the distance = 2-4px dim color shapes, never bright.
