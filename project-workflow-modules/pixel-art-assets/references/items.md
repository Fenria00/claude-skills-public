# Items: inventory / drop icons

## Rules of readable icons

1. **Silhouette first.** Draw the item as a single flat color; if it is not
   recognizable as a silhouette, redesign before adding detail.
2. **Diagonal composition.** Swords, staffs, arrows: point them from
   bottom-left to top-right (~45 degrees). Diagonals read better than
   vertical in square icons.
3. **Fill the frame.** The item should occupy 70-85% of the icon, with the
   mandatory 1px transparent margin.
4. **One focal detail.** A gem on the sword hilt, a glint on the potion:
   one accent, not five.

## Material shading recipes (3 tones each, light top-left)

- **Metal (blade)**: silver base; 1px white glint line along the top-left
  edge; gray shadow along bottom-right edge. A single diagonal highlight
  streak sells "shiny".
- **Wood (handle, staff, chest)**: brown base, dark_brown bottom edge, tan
  top edge. 1-2 short darker dashes = grain.
- **Glass (potion bottle)**: outline in the liquid's dark tone; leave 2-4
  transparent or white pixels top-left inside the bottle as reflection;
  liquid fills lower 2/3 with base color and a darker bottom row.
- **Gold (coins, rings)**: gold base, orange shadow, white 1px sparkle.
  For coins add an inner ellipse outline 1px inside the rim.
- **Leather (bag, armor)**: rope/brown base, oiled_cedar shadow,
  twine highlight, stitch dots along edges every 2px.

## Classic RPG item set (good test batch)

sword, shield, potion (red), potion (blue), key, coin, chest, herb,
scroll, ring, bomb, meat. Each 16x16, same palette, so they read as a set.

## Consistency across a set

- Same palette, same outline color, same light direction for every icon.
- Keep stroke weight identical (1px) - do not mix thick and thin outlines.
- Export each icon as its own PNG AND optionally a packed strip
  (SpriteSheet with directions=["items"], frames = count).
