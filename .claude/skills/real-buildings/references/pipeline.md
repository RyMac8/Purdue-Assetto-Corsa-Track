# From model to track

Contents: one building · distance versions · two files, two ways · short way · long way · installing · level C · committing

## One building

`make.sh <id> 2048 64`: spec → `mats.py` → Blender (`build_blender.py`, `geo.py`) → `export.py --one`. Result in `data/buildings/<id>/out/`. 1 to 4 minutes. 16 samples are enough for a first look.

## Distance versions

| Version | From | To |
|---|---|---|
| near | 0 | 150 m + radius |
| middle, no small parts | 150 m + radius | 450 m + radius |
| far, flat walls with the baked picture | 450 m + radius | always |

All three share one centre and one picture, so they change at the same moment and the same colour. The limits count from the centre of the mesh, that is why the radius is added.

## Two files, two ways

The game loads three files per layout, listed in `models_*.ini`: the track (`west_lafayette.kn5`, over 1 GB), the modelled buildings (`buildings.kn5`, small) and the layout's own file. Models, steps, ramps and posts are in `buildings.kn5`. The solid wall on a building's outline stays in the track file.

| What changed | Way |
|---|---|
| a building that already has a model | short way, minutes |
| a building gets its first model, or loses it | long way, once per batch: the old version is baked into the houses file and must come out |

Never mix them: with the wrong list a building shows twice or not at all. `12_merge.py`, `05n_buildings.py` and `install_buildings.py` compare the lists and stop.

## Short way

1. `make.sh <id> ...`, `compare.py`, `check.py <id>` until ALL PASS.
2. `export.py` without an id.
3. `install_buildings.py <backup name>` (`--dry` first). It checks the file, keeps the old one in `backup/`, and refuses when the game runs.
4. Copy `data/buildings/` to `backup/buildings/`.

To undo: copy the old `buildings.kn5` back from `backup/`, if it holds the same list of buildings.

## Long way: a batch of new buildings

Only when no other job is building here.

1. `05l_load.py` on the track as it is now: keep the numbers.
2. `status.py built <id>` for each passed building, then `export.py` without an id: `build/west_lafayette/buildings.kn5` and `data/buildings/real.json`.
3. `scripts/09_houses.py` (about 10 minutes). `scripts/real.py` tells it which buildings have a model. Their old walls, signs and hand-written parts are left out; outline, height and solid wall stay in `data/houses.pkl`, because trees, props, layouts and checks read them.
4. `scripts/skin.py houses`. Without it `12_merge.py` takes the old `build/skin/houses.kn5`, and the old building shows through the new one.
5. `scripts/12_merge.py`, then `scripts/13_layouts.py`, always both: the layouts list the buildings file.
6. `scripts/check_all.sh`, `05k_drops.py`, `05l_load.py` again, old and new folder.
7. Look from the road: `FINAL=1 see.py`.

## Installing the whole track

1. `acs.exe` is not running, all checks passed.
2. `cp -r data/buildings backup/buildings` (dated folder), then `data/batch.sh <backup name>`: it backs up the installed track, refuses on open high edges or a running game, swaps and compares.
3. `status.py installed`.

If anything fails, the installed version stays as it is. Say so.

## Level C: no model, only corrections

| What | Where |
|---|---|
| wall colour | `scripts/housewalls.json` |
| wall, roof colour, trim, low parts | `scripts/heroes.json` |
| campus style and material | `LOOK` in `scripts/campus.py` |
| height of buildings newer than the scan | `LEVEL` in `scripts/campus.py` |

These files are public. A colour name or a style is fine. A height traced from Google is not: put it into `data/buildings/<id>.json` as `{"id":…, "level":"C", "height":…, "floors":…, "facts":[…]}` and let the generator read it from there.

## Committing

`git status --short` and `git diff --cached` first: nothing from `data/`, no traced number, no address, name, email or token. Commit only files this skill changed. Never push.
