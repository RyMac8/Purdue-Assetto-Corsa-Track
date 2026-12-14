# Spec, materials and house kit

Contents: file · walls and openings · roofs · extras · materials · facts and checks · kit · dirt and wear

`data/buildings/<id>/spec.py` (ignored by git) writes `data/buildings/<id>.json`. Write it as a script, so a corrected trace flows through by running it again.

## File

| Key | Meaning |
|---|---|
| `id`, `name`, `level` | name without address or owner |
| `reference` | game height of height 0 (from `facts.json`) |
| `newest` | date of the newest look that was confirmed |
| `picture`, `budget`, `max_px_per_m` | 1024, 2048 or 4096; budget factor (2 = twice the level's triangles); limit for wall detail |
| `mats`, `ground`, `walls`, `roofs`, `extras` | below |
| `facts`, `checks` | below |

## Walls and openings

A wall runs from `a` to `b`, **left to right as seen from outside**. Its outside is then on the correct side by itself. Distances along the wall start at `a`.

- `y0`, `top` (one pair of heights, or a list of `[distance, height]` for gables), `mat`, `d` (set forward), `part: true` (does not count for the outline check), `thick` (free-standing), `far: false` (leave out of the far version).
- `openings`: `r: [s0, s1, y0, y1]`, `style` `fixed|hung|slider|double|door|blank`, `recess`, `frame`, `fw`, `casing [width, mat, depth]`, `sill [height, mat, depth, overhang]`, `lintel`, `grid [nx, ny]`, `lights` (several side by side) with `mw`, `mmat`, `pics`, `transom`, `arch` (height of the curve) with `band`, `glass` (material), `decals`.
- `regions`: `r`, `mat`, `d`. Without `d` painted flat into the wall, with `d` a raised band or plinth that leaves the openings free.

## Roofs

`{pts: {name: [x, y, h]}, faces: [[names]], mat, thick, eave: [names in order], fascia, inner: [wall corners], fmat, smat}`. Every face is flat and convex. Fit ridges and hips with `roof_fit.py`.

Hidden walls must end below the roof, and two roof surfaces must not lie within 10 cm of each other: both flicker.

## Extras

`k` = `box`, `prism` (ring upwards: chimney, steps, terrace), `tube` (posts, rails, downspouts), `lathe` (finials, urns), `plate` (sign of any outline), `lights`, `poly`. `lod`: 0 near and middle, always; 1 near and middle; 2 near only. `solid: true` stops cars.

Awnings and porch roofs are never `solid`. Their posts always are.

## Materials

`name: {color, tex, size, contrast, own, gloss, noise, boards, laps}`. `color` is the colour on the real wall in open shade, `tex` a CC0 photo from `data/cc0/` tinted to it, `size` how many metres that photo covers. `{"img": "img/x.png"}` for a sign redrawn by the spec script. `glass0` to `glass3` exist already.

New photo textures: `cc0.py <name> "<used for>"`. It downloads, and logs the licence.

Colours from photos: take the shade side, not full sun. The game adds its own light.

## Facts and checks

`facts: [{what, how, src, year, why}]`, `how` = `measured|traced|seen|guess`.

- measured: laser scan, map or aerial photo, by numbers
- traced: solved from marked points
- seen: visible in a photo, size estimated
- guess: nobody looked. Write why.

`checks: {traced: {wall: {name: {s0, s1, y0, y1}}}, scan_year, outline_limit, outline_why}`. `traced` holds the numbers from the trace, not from the model, otherwise the check compares the model with itself.

## House kit (level B)

`kit.py`: `Frame(azimuth)` turns along/across into map metres, `Kit` collects parts.

| Part | Call |
|---|---|
| windows | `pictures(D)` once, then `window(r, picture, n)`; pictures `dh` white double-hung, `dk` dark with bars above, `screen` porch screen, `door6`, `louver` |
| roof with boards under the overhang | `roof(faces)`, `rake`, `gutter`, `bracket` |
| pipes, blocks | `downspout`, `block` |
| chimney with shoulders | `chimney` |
| steps and railing | `steps`, `rail` |
| roof gable | `dormer` |

Missing a part that other houses also need: add it to `kit.py`, as a shape only. Sizes come from the spec, never from the kit, because the kit is public.

## Wear

Corner shading and dirt are baked by Blender: a little darker at the ground, under sills and eaves. `dirt` per material turns it up or down. No sunlight, no cast shadows: the sun moves in the game.
