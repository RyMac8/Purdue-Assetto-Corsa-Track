# Progress log

Read this first after any interruption, then carry on with "Next". No home addresses, names, emails or tokens in this file (it is in the public repository).

## Standing rules (from the owner, 14 Dec 2026)
- Work alone overnight, no questions: choose, write it down, move on. Blocked items are logged and skipped.
- Goal: make the track look REAL, mostly for free roam. Campus is approved now.
- Small batches: build, test, look at driver's-eye pictures, back up the installed version, install. Never install while `acs.exe` runs. A failed batch leaves the last good version in place.
- To scale, real AC physics, no Custom Shaders Patch. 60 fps minimum on an RTX 3050 6 GB laptop (250-300 before this work). Size limit now 1.5 GB.
- Blender if installed, else the Python tools. Only CC0 textures/models from Poly Haven and ambientCG, source and license recorded. No accounts, purchases or program downloads.
- Google Maps / Street View by eye in the browser only. Saved data comes from Mapillary and open map data.
- Local commits after good batches. Do NOT push.
- Lap route stays as it is; lap furniture never shows in free roam.
- Never say something works unless it was tested. Say what could not be tested in the game.

## Order of work
1. Quick fixes: gravel vs paved contrast; Wiggins ramp walls vs road
2. Whole map: road detail, curbs, manholes, grass, trees, lighting, no visible repetition
3. Buildings: stores, landmarks, houses along the main roads
4. Campus: roads, elevation, paths, buildings, landmarks, then the same treatment
5. Next nearest connected roads, area by area
- Low priority, between steps: car gets stuck in the road after a crash

## Done
- **Walled lap installed (14 Dec, 00:58).** Continuous walls down both sides of the whole lap, 8.2 km: concrete on the straights, red and white at corners and the centre divider. 13 trees and 7 light posts that stood in the way are out of the lap only; free roam keeps them. Traffic signals, power poles and bridge columns stay, the wall runs flush past them.
  - Tested: flood test from the racing line (no opening wider than 0.5 m anywhere), shortcut search over all paved ground (shortest way through the three timing lines = the lap itself, 100 % in the right direction), solid faces all the right way round, racing line clear of walls by 2.1 m and curbs by 1.27 m, both menu entries have their files.
  - Not tested: driven in the game.

- **Batch 1 installed (14 Dec, 01:25): gravel, asphalt, Wiggins ramp, road wear.** New texture stage `scripts/skin.py` (meshes untouched, textures only) and new see-through road layer `scripts/08b_decals.py`.
  - Streets are dark asphalt with wheel tracks, oil strip, lane seams, patches, trench cuts and a concrete gutter; lots and alleys are older, greyer asphalt; gravel pads (826, 7 ha) are light crushed limestone with a stone texture; sidewalks and paths are concrete.
  - Wiggins ramp: grey cast-concrete walls with form joints, dark asphalt road between them.
  - 2200 cracks and tar seals, 325 manholes, 809 drains, 946 parking stall lines, tyre marks, oil spots. Positions are invented (typical spacing), not surveyed.
  - Curb pieces that stuck out of retaining walls are gone.
  - Tested: every road, grass, paved and wall collision mesh identical to the installed version before (so no new bumps or holes); only three street-edge meshes changed; file reads back clean; before/after pictures. Not tested: in the game, frame rate.
  - Guess: which unmapped pads are gravel (small, warm-coloured pavement off the lanes in the aerial photo).

- **Batch 2 installed (14 Dec, 01:50): trees, bark, house materials, windows.** Branch pictures rendered in Blender from CC0 leaf photos (`blender_leaves.py`), windows and doors modelled and rendered in Blender (`blender_windows.py`), new brick, siding, shingles, block and stone. Tree positions unchanged. Not tested in the game.

- **Batch 3 installed (14 Dec, 02:12): stores and tall buildings.** Modelled fronts for Wabash Landing (TeeShirt Shoppe, GameStop, Mad Mushroom, Panera, Peppercorns, Latea, Great Clips, Cold Stone), Wendy's, McDonald's, Chipotle, Chase, Panda Express, Jimmy John's, Triple XXX, the theatre; automatic modelled bays for all other shops. 20 tall buildings with real floors, bays, balconies and signs. Rise (16 floors), hub, Verve and Hi Vine had been far too low because the laser scan (2018) is older than they are. Shopping-centre lot is concrete, false lawn patches in lots are gone.
  - Guesses: names 'Nail Spa', 'The UPS Store' and 'Mad Mushroom' (signs not readable in the street photos), hub height (9 upper floors counted on a 2021 photo), all sides of Rambler, Verve, Campus Edge and the Arches that no street photo shows. Street photos are from 2019-2021, so some tenants have changed.
  - Tested: house and wall collision meshes compared with the version before; not tested in the game.

- **Batch 4 installed (14 Dec, 02:46): the stuck-car problem and the Wiggins ramp.**
  - Reproduced from the replay of the last drive (14 Dec, 00:20-00:43), not in the game itself. At 3:44 the car left the upper street beside the Wiggins ramp at 117 km/h, dropped 7.5 m and went straight through the road below. Cause: Assetto Corsa's ground is a single thin sheet; a fall that fast pushes the car through it. The real ramp has a chain-link fence and a guardrail there, the model had nothing. Both are built now (solid), with the concrete barrier foot at the bottom. High edges near streets without a rail: 81 % before, 0.1 % now.
  - Found while looking: a 4-9 m deep pit beside the sidewalk at State and Chauncey. The 2018 laser scan caught the building site of Rise and hub. A car that fell in could not get out. Filled (02b_pits.py).
  - Other 'stuck' moments in the replay were crash damage: after a roll at 110 km/h one wheel hangs 15 cm too low (bent suspension), so it looks sunk into the road. That is the game's damage model, not the track.
  - No second drivable surface lies under the streets (05j_layers.py): nothing to wedge between, except normal bridge ends.
  - Ramp road and State Street hill are light concrete slabs now, as on the street photos. Ramp walls differ clearly in color from the road.
  - Checks: walls in a driving line 0, holes 0, things standing in the road 0, lap barriers unchanged to 5 cm. Not tested in the game.

- **Batch 5 installed (14 Dec, 09:32): Purdue campus, real house colours, lighter asphalt.** 1.29 GB.
  - Map 800 m wider to the west: about 3 km2, 46.9 km of streets. 163 campus buildings from the 2018 laser scan; red tile roofs where the 2023 aerial photo shows them; Bell Tower, Engineering Fountain, Mackey Arena, Ross-Ade Stadium modelled.
  - 158 houses have the wall colour seen on street photos (`scripts/housewalls.json`); other houses follow the same mix. Shutters, brick porch piers, railings on part of the houses (which ones is a guess).
  - Waldron Street leveled: the 2018 scan caught a trench and dirt heaps there.
  - Checks: bumps 0 on 46.9 km, walls in driving lines 0, things on the road 0, lap road holes 0, unread bytes 0, installed files identical to the build. Not tested in the game.
  - Guesses: campus building fronts not yet compared one by one with photos; top of the Bell Tower; campus sign positions; unmapped campus paving taken as concrete.

- **Batch 6 installed (14 Dec, 10:05): campus building fronts.** 45 fronts written from street photos one by one, steep roofs with gables, book store awnings, iron fence on Northwestern and State.
- **Batch 7 installed (14 Dec, 10:31): campus fixes.** Wang and Rawls Halls corrected, fenced and mulched medians on Northwestern, grey weathered paving instead of white patches.
- **Batch 7b installed (14 Dec, 10:49): wall on a high edge by Ross-Ade Stadium.** Near (-1386,856), 71 m long, 5.3 m drop, and (-1372,896), 22 m, 3.1 m. In the installed map from 09:32 (batch 5) until now. The solid barrier at the edge of the map stood on the street side, so nobody could drive off the street, but a car crossing the grass from the stadium side could reach the edge. Now a stone wall with a solid railing.
  - Why it was missed: the check sorts by size and I had read only the end of the list. It now says OPEN HIGH EDGES in one line, also reads `freeroam.kn5`, and `data/batch.sh` refuses to install while one is open. `08c_ramp.py` builds walls on the edges listed in `data/open_edges.json`.
  - Found: buildings stored in OpenStreetMap as a ring with courtyards were never read. Stanley Coulter Hall and Hansen Hall are missing on campus. Fixed in `ground.py` with the next area.

## In progress
- Batch 8: campus west, the loop State St - McCormick Rd - Stadium Ave (4.2 km2 in all). Map enlarged with `data/to_west.py` (earlier measurements kept in `backup/pre_west`), `X0` is now -2590, third border polygon `WEST` in `common.py`.
  - Terrain, curbs, widths, paving done. `data/west3.sh` (log `data/west3.log`) builds 04 to 11 and 08b. Then: paint (`skin.py classes ground`, `streets`, `houses`, `trees`, JOBS=2), copy `props.kn5`, 12, 13, views, `scripts/check_all.sh`, `05k_drops.py`, `data/batch.sh track_before_west`.
  - New: roundabout at Stadium and McCormick, white golf fence traced on the 2023 aerial photo, Purdue water tower (`campus_marks.west`), steel power poles and twin lamps on Stadium, sports fields from the aerial photo, buildings with courtyards.
  - Built after the 2018 scan, so heights come from floor counts or are a guess: Continuum, Aspire, Convergence, Meredith South, Provenance; **3rd and West (20 m) and the Hillenbrand addition (22 m) are pure guesses**.
  - Building looks from street photos 2020-2021 where one shows them (`# campus west` in `LOOK`, `scripts/campus.py`). About 40 have no usable photo, mainly the houses on Tower Drive and David Ross Road: believable local style, a guess.
  - 14 Dec 11:40: `data/west4.sh` (log `data/west4.log`) waits for west3, then houses, paint, merge, layouts, 12 pictures (`data/v_west_*.jpg`, spots named "W ..."), all checks (`data/check8.log`, `data/c9_*.log`). When it says finished: look at the pictures and checks, compare the lap part with the installed version, then `bash data/batch.sh track_before_west`, commit.

## Next
- After that: Grant St and Northwestern north to Cherry Lane.
- Campus leftovers: planted median on Mitch Daniels Blvd, buildings no street photo shows (about 80) are still a local-style guess.
- More houses along the main roads where photos exist.

## Decisions
- 14 Dec 09:25, from the user: the 1.5 GB size is not a real limit; a bigger track is fine, quality comes first. So no smaller textures. Own working ceiling: about 3 GB of textures, because the graphics card has 6 GB and the game, cars and screen need the rest.
- Blender 5.3 is installed (since 00:55). It is run scripted in the background (`blender -b -P script.py`), mainly to bake light and shade and to model trees, props and buildings; the Python tools still write the game files.

## Problems
- 14 Dec 04:15: Windows restarted for an update in the middle of a build. It also ended the session, so the planned 04:37 continuation could not run. Nothing installed was affected; work went on at 08:35 from the saved scripts.

## Installed versions
| When | What | Size | Backup of the version before |
|---|---|---|---|
| 14 Dec 09:32 | batch 5: Purdue campus, house colours, lighter asphalt | 1293 MB | backup/track_before_campus |
| 13 Dec | divider between the two directions | 298 MB | backup/track_before_divider |
| 14 Dec 00:58 | walled lap | 304 MB | backup/track_before_walls |
| 14 Dec 01:25 | batch 1: ground, streets, ramp, road wear | 621 MB | backup/track_before_skin1 |
| 14 Dec 01:50 | batch 2: trees, house materials, windows | 752 MB | backup/track_before_skin2 |
| 14 Dec 02:46 | batch 4: ramp rails, pit filled, concrete streets | 795 MB | backup/track_before_rails |
| 14 Dec 02:12 | batch 3: stores and tall buildings | 780 MB | backup/track_before_stores |
