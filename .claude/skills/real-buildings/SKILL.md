---
name: real-buildings
description: Makes the buildings in the West Lafayette Assetto Corsa track look like the real ones. Finds a building's real position and look, traces its sides from Mapillary and Street View, models it in Blender, puts it in the track and checks it against photos. Use it for /real-buildings <name, OSM id, street or area>, /real-buildings next <n> and /real-buildings status, and also whenever the user says in plain words that a building, house, store, hall, sign, roof, window or street front in the track should look more real, looks wrong, is missing something, has changed in real life or should match a photo, even if the skill is not named.
---

# Real buildings

Turns one building at a time from a generated box into a traced model. Work from the project's main folder (the one with `scripts/` and `PROGRESS.md`).

## How it is called

| Call | What to do |
|---|---|
| `/real-buildings <name, OSM id, street or area>` | Find the OSM outlines that match, say which ones in one line, do them. More than 10: do them in batches of about 10. |
| `/real-buildings next <n>` | `rank.py next <n>`, then do those. |
| `/real-buildings status` | `status.py`, and report it in plain words: done, what is a guess, what is next. Change nothing. |
| Plain words ("make the bank look real") | Same as the first row. |

`S=.claude/skills/real-buildings/scripts`; `. data/env.sh` gives `$V` (Python) and `$B` (Blender).

## Before anything

1. **Nobody else may be building here.** Look at file times in `build/` and `data/*.log` from the last 10 minutes, running Python or Blender, and the user's other sessions. If another job is active, stop and say so. Two jobs writing the same files ruin both.
2. `. data/env.sh && "$V" -V && "$B" --version`. Python sits in a Temp folder and can vanish. If it is gone, rebuild it from `requirements.txt` in a permanent folder and correct `data/env.sh`.
3. `status.py`: a building in state `started` was interrupted. Go on at its first missing step.
4. The first time in a new map state: `rank.py build` (1 minute).

## Rules

These come from the owner of the track. They hold for every building.

- **Private use, tracing is allowed** from Google Maps, Street View, the 3D view, Mapillary and the aerial photo.
- **Google only on screen, one building at a time.** No bulk downloads. No Google picture as a texture, and none saved in the project. Screenshots for measuring stay in a temporary folder outside the project.
- **The GitHub repository is public.** Specs, traces and measured numbers live in `data/buildings/`, which git ignores. Never put a traced number in `scripts/`, in this skill or in a commit. After each batch copy the folder to `backup/buildings/`, because git does not save it.
- **A building without a spec uses the current generator.** Never leave a hole.
- **Mapillary** pictures are CC BY-SA 4.0: `photos.py` logs photo id, author and year. It uses the project's token script. Never print the token.
- **Textures and models** only CC0 from ambientCG or Poly Haven, through `cc0.py`, which logs them in `TEXTURES.md`. Signs are redrawn: same lettering style, colour and size.
- **Every fact is marked** measured, traced, seen or guess, with source and year. Never present a guess as real, neither in the spec nor in the report. A side nobody could see is a guess.
- **Newest look you can confirm.** Read the capture date on screen. Shops change: check the current tenant.
- **No addresses, names of people, emails or tokens** in this skill, logs or commits. Use the OSM id.
- Only buildings inside the current map border. Do not change streets or the lap route.
- Back up before installing. Never install while `acs.exe` runs. If a check fails, the last good version stays.
- Commit locally, never push.

## Levels

`rank.py` scores every building by what a driver sees (size in view, distance, what hides it, the lap route counts three times) and saves `data/buildings/ranking.json`.

| | Which | How | Budget |
|---|---|---|---|
| **A** | landmarks, stores, corner buildings | own model, every visible side traced | 15,000 triangles, one 2048 picture. Big landmarks up to double and 4096 if the load check has room |
| **B** | other buildings facing a road | street side traced, put together with `kit.py` (windows, doors, porches, brickwork, roofs, trim) | 5,000 triangles, one 1024 picture, shared material set |
| **C** | set back or barely seen | no model. Correct wall colour, roof, height and floor count in the current generator | |

For level C, `references/pipeline.md` says where the colours and heights go.

## Steps for each building

Run `status.py start <id> <level>` first and `status.py step <id> <n>` after each step, so a stopped run can continue.

1. **Position.** `facts.py <id>`: outline, sides, ground, scan heights, aerial picture. Over half of the map outlines were drawn by a computer from aerial pictures and can be 1 m off. The scan's roof edges are the better anchor.
2. **Look.** `photos.py <id> all --get 2` for Mapillary, then Street View for missing sides and newer looks, the 3D view for roofs. → `references/tracing.md`
3. **Trace and spec.** Mark points in `trace.json`; `trace.py solve <id>`, then `trace.py read <id>`. Write `data/buildings/<id>/spec.py`, which writes `data/buildings/<id>.json`. → `references/spec.md`
4. **Model.** `make.sh <id> <picture size> <samples>` does steps 4 to 6: Blender in the background, real depth, soft shading and dirt baked in, never sunlight.
5. **Distance versions** come out of the same run: near, middle, far.
6. **Export** to `out/one.kn5`, a preview without rebuilding the track.
7. **Compare.** `compare.py <id> <out.jpg> <view>=<photo> ...` puts photo, model and both on top of each other, from the same spot. Look at the picture yourself. Fix and repeat, at most 3 times, then log what is still off with `status.py off <id> "..."` and go on.
8. **Check.** `check.py <id>` must say `ALL PASS`. Then `status.py built <id>`. Only if the owner accepts a logged fault in chat: `status.py built <id> --owner-accepted`, and say so in the report.

### Detailed version (since 21 Dec 2026)

For buildings close to the lap. The spec uses `HD` from `data/buildings/hd.py` instead of the older house kit; `scripts/hd_tex.py` makes the shared textures once. `make_hd.sh <id> 1024 48` takes the place of `make.sh` (about half a minute per house; big blocks 2048 and 2 minutes). Real sash windows, trim, gutters and small parts are geometry; brick, siding, shingle and glass are shared textures. A new building on the ground of torn-down ones: `replaces=[ids]` and `solid_rings`, then `scripts/cleartrees.py write` after the houses step.

## Checks

`check.py` per building, by numbers:

- outline and height within 0.5 m of the data
- windows, doors and signs within 0.3 m of the trace on every traced side
- edges seen in two views agree
- solid, nothing over the road
- every face looks outwards (the game hides back faces, the preview does not)
- no jump when the distance version changes
- within the budget

A failed check means a fault in the model, the trace or the check itself. Find out which. Never widen a limit to get a pass. If a limit really does not fit a building, write the reason into the spec (`outline_why`) and into the report.

The models are in their own small file, `buildings.kn5`, which the game loads next to the track. → `references/pipeline.md`

- **Building that already has a model:** only that file changes. `export.py`, then `install_buildings.py`. Minutes.
- **New buildings, per batch of about 10:** the old versions must come out of the houses file. `export.py`, `09_houses.py`, `skin.py houses`, `12_merge.py`, `13_layouts.py`, then `scripts/check_all.sh`, `05k_drops.py`, and `05l_load.py` before and after. 60 fps minimum on an RTX 3050 6 GB laptop.

Before each commit: `git status` shows nothing from `data/buildings/`, and `git diff --cached` holds no traced number, address or name.

## Report

After each batch, in this order:

1. Photo next to model, and before next to after (`OLD=1 compare.py ...`).
2. What is measured, traced, seen and guessed, per building.
3. Time per building, what is still off.
4. Load before and after.
5. What was **not tested in the game**. Previews and number checks are not a drive.

Never say "done" for a step that was skipped, and never call a preview a test in the game.

## When to stop and ask

- another job is building, or the game is running at install time
- a check fails and the fix is not clear after 3 rounds
- the load check gets worse than the budget allows
- the building on the photos is clearly not the one on the map (torn down, replaced)

## Files

| Read when | File |
|---|---|
| taking views, marking points, solving, scale problems | `references/tracing.md` |
| writing a spec, choosing materials, using the house kit | `references/spec.md` |
| putting models into the track, batch checks, installing, level C | `references/pipeline.md` |
| something looks wrong or a script stops | `references/traps.md` |

| Script | Does |
|---|---|
| `rank.py`, `status.py` | who is next, who is done |
| `facts.py`, `photos.py`, `edges_scan.py`, `roof_fit.py` | what the data already says, Mapillary, roof edges and roof shape from the scan |
| `views.sh`, `enlarge.py`, `trace.py` | screen views to a temporary folder, enlarged with a pixel grid, pixels to metres |
| `cc0.py`, `kit.py` | CC0 textures with log, house parts |
| `make.sh` (`mats.py`, `geo.py`, `build_blender.py`, `export.py`) | spec to preview file |
| `compare.py`, `check.py` | against photos, against numbers |
| `install_buildings.py` | puts a changed `buildings.kn5` into the game, with backup |
