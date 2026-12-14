# Known traps

## Files and formats

- Blender (x, y, z) becomes game (x, z, −y). Flip V. Game height = metres above sea level − 150.
- One UV set, no vertex colours: baked shading must be in the picture itself.
- `kn5write.py`: under 65,000 vertices per mesh, and every tangent is (1,0,0). `export.py` writes real tangents. Use it, not `KN5.mesh`, for walls with normal maps.
- Mesh names starting with `1` are solid.
- `12_merge.py` reads only its `F` list and stops when two files use one texture name for different pictures. `buildings.kn5` is on purpose not in that list. Everything in it is called `rb<id>` all the same.
- A file added to `LODF` must also be handled in `lods()`, or its visible meshes disappear. `buildings.kn5` has its own limits.
- `see.py`, `look.py`, `top.py` and the checks have fixed file lists. A check that reads only `west_lafayette.kn5` does not see the models: `05e`, `05k`, `05l` and `05n` read both.
- `build/skin/` wins over `build/west_lafayette/`. An old repainted file hides a new one.

## Looks right, is wrong

- The previews (`gl.py`) draw both sides of every face, ignore normal maps and draw any `NM_UVMult` material as water. A wall that faces the wrong way looks fine there and is invisible in the game. Believe `check.py`, not the picture.
- Aerial pictures show roofs, and tall roofs lean. Trace walls at the ground.
- An overlay that fits at the marked points proves little. Look at edges that were not marked.
- A preview is not a drive. Light, reflections, frame rate and collisions are only seen in the game.

## Replacing a building

- `09_houses.py` has hand-written parts far below the main loop, and `campus_marks.py` adds landmarks. `scripts/real.py` takes back pieces on modelled buildings. After adding a new hand-written part, make sure it asks `GB` or `HB`, not `BL`.
- A neighbour can belong to the model in real life but have its own OSM id (carport, garage). Either model both or leave the neighbour to the generator, and write down which.

## This computer

- Python from `data/env.sh` sits in a Temp folder.
- Windows Python cannot open very long paths. Copy with bash first (`views.sh`).
- Two big steps at once fill the memory (the house step alone takes 2 GB, skin.py much more).
- Very long shell commands are refused: write the file with the Write tool.
