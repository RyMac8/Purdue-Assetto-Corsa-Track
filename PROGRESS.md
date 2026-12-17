# Progress log

Read this first after any interruption, then carry on with "Next". No home addresses, names, emails or tokens in this file (it is in the public repository).

## Standing rules (from the owner, 14 Dec 2026)
- **NEWEST, 14 Dec about 12:05, from the owner: when the section in progress (batch 8, campus west) is done, STOP. Do not go on to step 5, the next nearby side roads; that waits until they say so.** This also covers any other new area, such as south campus. Goes before everything below. The owner also asked (12:08): **send a push notification when it is done; they will then test it in the game.**
- Work alone overnight, no questions: choose, write it down, move on. Blocked items are logged and skipped.
- Goal: make the track look REAL, mostly for free roam. Campus is approved now.
- Small batches: build, test, look at driver's-eye pictures, back up the installed version, install. Never install while `acs.exe` runs. A failed batch leaves the last good version in place.
- To scale, real AC physics. Custom Shaders Patch: allowed since 15 Dec (owner), as extras only; the track must still work in plain AC. 60 fps minimum on an RTX 3050 6 GB laptop (250-300 before this work). The 1.5 GB limit was lifted by the owner on 14 Dec (see Decisions).
- Blender if installed, else the Python tools. Only CC0 textures/models from Poly Haven and ambientCG, source and license recorded. No accounts, purchases or program downloads.
- Google: this track is for private use, so tracing from Google Maps, Street View and the 3D view is allowed, on screen and one building at a time (since 2026-12-14). No bulk downloads, no Google pictures saved in the project or used as textures. Everything traced stays in data/buildings/, which git ignores; never in scripts/ or a commit. Mapillary and open map data as before.
- Local commits after good batches. Do NOT push.
- Lap route stays as it is; lap furniture never shows in free roam.
- Never say something works unless it was tested. Say what could not be tested in the game.

## Order of work
1. Quick fixes: gravel vs paved contrast; Wiggins ramp walls vs road
2. Whole map: road detail, curbs, manholes, grass, trees, lighting, no visible repetition
3. Buildings: stores, landmarks, houses along the main roads
4. Campus: roads, elevation, paths, buildings, landmarks, then the same treatment
5. Next nearest connected roads, area by area. **ON HOLD since 14 Dec 12:05, owner's decision. Campus west was the last area.**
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

- **Batch 8 installed (14 Dec, 17:18): campus west, real corners and curbs, parking lanes.** 1684 MB on disk (it was 1262). Backup: `backup/track_before_west`.
  - Tested: 55.6 km without a hole or step, a GT3 ride height clears every street, nothing solid in the road (trees, posts, walls, buildings), no open high edge, every tree on the ground, files read back clean, both menu entries have their files, installed files identical to the tested ones. Lap: road surface within 1.8 cm of the version before on the lap line, walls within 30 cm (99 % within 7 cm), same gates.
  - **Not tested in the game:** nothing since the walled lap has been driven, so frame rate, loading time of the bigger file and the distance limits are unknown.
  - 14 Dec 16:10: my new file for the measured wall had overwritten the lap's own `scripts/walls.py`. The layout step stopped because of it, nothing wrong was installed. The lap file is back from the last commit, the new one is now `scripts/scarp.py`.
  - Last fixes after the pictures: yellow lines run straight instead of following every small bump of the curb; 1.5 ha of grey slivers behind moved curbs are lawn.
  - `05b_bumps.py` looked at too few road pieces and reported a jump on the Union Street bridge that isn't there; corrected.
  - Notes from the work on this batch:
    - Batch 8: campus west, the loop State St - McCormick Rd - Stadium Ave (4.2 km2 in all). Map enlarged with `data/to_west.py` (earlier measurements kept in `backup/pre_west`), `X0` is now -2590, third border polygon `WEST` in `common.py`.
      - Terrain, curbs, widths, paving done. `data/west3.sh` (log `data/west3.log`) builds 04 to 11 and 08b. Then: paint (`skin.py classes ground`, `streets`, `houses`, `trees`, JOBS=2), copy `props.kn5`, 12, 13, views, `scripts/check_all.sh`, `05k_drops.py`, `data/batch.sh track_before_west`.
      - New: roundabout at Stadium and McCormick, white golf fence traced on the 2023 aerial photo, Purdue water tower (`campus_marks.west`), steel power poles and twin lamps on Stadium, sports fields from the aerial photo, buildings with courtyards.
      - Built after the 2018 scan, so heights come from floor counts or are a guess: Continuum, Aspire, Convergence, Meredith South, Provenance; **3rd and West (20 m) and the Hillenbrand addition (22 m) are pure guesses**.
      - Building looks from street photos 2020-2021 where one shows them (`# campus west` in `LOOK`, `scripts/campus.py`). About 40 have no usable photo, mainly the houses on Tower Drive and David Ross Road: believable local style, a guess.
      - 14 Dec 12:28: first full build of batch 8 finished and passed the file, wall and distance-limit checks, but the pictures and the full check showed the faults below. **Not installed.**
      - 14 Dec 12:43: faults fixed in the sources, `data/west7.sh` (log `data/west7.log`) rebuilds 02b, 04, 08, 08c, 09, 10, 11, 08b. Then `data/west8.sh`: paint (`skin.py ground` with the western squares forced, `streets`, `houses`, `trees`, JOBS=2), copy `props.kn5` to `build/skin`, 12, 13, pictures (`data/drive.py`, `data/views.py`), `scripts/check_all.sh`, `05k_drops.py`, `05l_load.py`, `data/lapcmp.py`. If everything passes and the game is not running: `LINES_=3 bash data/batch.sh track_before_west`, commit, push notification to the owner, stop.
      - Paused 12:47 to 12:50 at the owner's request, then continued. If it stops again: the computer keeps working alone: `data/west7.sh` (rebuild), then `data/west8.sh` (log `data/west8.log`: paint, merge, layouts, pictures, every check) starts by itself when west7 says "built". To continue: read both logs. If one says "Error", fix it and run that script again. When west8 says "finished": read `data/c10_*.log`, `data/check10.log`, `data/load10.log`, `data/lapcmp10.log` in full, look at `data/v_west_*.jpg` and `data/dr_*.jpg`, then install as described above.
      - Checked already in the height data: sudden grade changes of 20-60 % per metre on Stadium Avenue and at the roundabout are under 1 % after the repair. Lap map picture looked at: right. "Before" pictures from the installed version: `data/v_westold_0.jpg`.
      - Faults found and fixed in the sources:
        1. Brown winter grass was taken for concrete (big field north of the roundabout, strips along Stadium Avenue, under trees): 7.7 ha. `pave.dead_grass()` turns warm-coloured pieces the map does not know as paved back into lawn, west part only.
        2. The 2018 laser scan caught Stadium Avenue being rebuilt and McCormick Road before its roundabout: dirt heaps up to 2.9 m, trenches down to 3.9 m, and the old straight road. The street got notches and steps up to 17 cm. `02b_pits.py` now bends the ground smoothly across those spots. **Street heights there are smoothed, not measured.**
        3. Convergence Center came out as a one-storey house (built after the scan, so the scan shows a field). Buildings with a known floor count now use it first.
        4. Trenches and a dirt heap of the Aspire building site south of State Street: leveled.
        5. Roundabout centre and islands are planted beds, not lawn. Centre height is a guess (0.5 m).
        6. Trees on the steel towers of the substation: removed.
        7. One of the two yellow lines looked broken every 2 m, because the same worn spot of the paint picture came back each time.
        8. Two open high edges near Ross-Ade Drive (-1386,855) and (-1388,818): added to the wall list.
        9. About 1,000 trees outside the border stood up to 52 m too high (see Problems). Fixed in `10_trees.py`; new check `05m_trees.py`, part of `check_all.sh`.
        10. Substation on Stadium Avenue modelled (`substation.py`): gantries, bus frames, transformers, control building, phone mast, chain-link fence, crushed stone yard, small evergreens. Positions and heights from the 2018 scan, look from the 2023 aerial photo; small parts are typical shapes.

      - 14 Dec 13:25: second full build finished (`data/west7.sh`, `data/west8.sh`): 1656 MB, bumps 0 on 55.6 km, nothing solid in the road, no open high edge, every tree on the ground, lap unchanged. **Not installed**, because of the next fault.
      - 14 Dec 13:40: **streets in the west were the wrong width.** A kink in a curb led to it: the automatic curb trace had jumped from the curb to the far side of the sidewalk. Compared with the 2023 aerial photo: Stadium Avenue 16-17 m instead of 11.5 m (530 m long), McCormick Road between Third and State Street 15 m instead of 12 m and 2.4 m too far east, Airport Road 12 m instead of 19 to 14 m, Tower Drive 2.4 m too wide for 130 m. About 200 street pieces on campus and in the west looked at one by one on straightened photo strips (`scripts/strips.py`): only these were off. Measured by eye at 12 pixels a metre and written into `SECT` in `scripts/lanes.py`, together with the real paint: hatched yellow medians, turn lanes, arrows, give-way triangles. Roundabout islands now have their real length (`ISLAND`). The owner marked the same three missing pieces in green on the outline picture (13:45): north tip, long east island, south tip. They count as raised median with a curb.
      - Power lines no longer throw shadows (thin wires gave wide smears on Stadium Avenue and McCormick Road).
      - Running now: `data/west9b.sh` (log `data/west9b.log`, rebuild from 04), then by itself `data/west10.sh` (log `data/west10.log`: paint, merge, layouts, pictures, every check). To continue after a stop: if a log says "Error", fix it and run that script again. When west10 says "finished": read `data/c11_*.log`, `data/check11.log`, `data/load11.log`, `data/lapcmp11.log` in full, look at `data/v_west_*.jpg` and `data/dr_*.jpg`, then install as described above.
      - 14 Dec 13:45 to 14:12, found by comparing every old viewpoint in the installed and the new version, and fixed in the sources:
        1. Wabash Landing: the map's outline "Wabash Landing Mall" became one plain brick block over my four store buildings (new version only, never installed). Outlines of that kind are now skipped when single buildings already stand there.
        2. Ross-Ade Stadium: the same thing put a brick wall with windows inside the bowl (new version only). The stadium keeps only its own model.
        3. **South Salisbury Street beside the Rise and Verve** (also in every installed version since the first): the street was 11-12 m wide, because the edge trace climbed the old 2018 bank, and a zigzag grass hump ran down the middle. Real: one lane, about 5 m. North half read off the 2023 photo; south half seen on street pictures of March 2026, width by eye. Wide concrete walk, brick walk, planting beds, young trees and yellow curbs added. Verve's Salisbury side is tan brick with small windows now (was a guess). Ground there leveled: the 2018 scan shows the old lots.
        4. **Wall between Ross Ade Drive and North Steven Beering Drive** (also installed): ragged curbs and a sloped white bank. The scan's "ground" points stop 1-2 m before the edge, so the model sloped through the sidewalk. All raw points show the sidewalk, the face and a railing. New `scripts/scarp.py` holds the measured face (152 m long, up to 5.5 m high); 02b, 04 and 08c use it.
      - 14 Dec 13:52: the app crashed. No file was damaged, nothing installed was touched. The build was restarted at 14:12 with `data/west9b.sh` (log `data/west9b.log`, steps 04 to 11), then `data/west10.sh` runs by itself (log `data/west10.log`: paint, merge, pictures, every check; ends with "finished").
      - 14 Dec 14:25 to 15:20: **street corners and curbs.** The owner marked 19 corners that were rounded differently from the real ones. Cause: every corner got the same fixed rounding, in every installed version too. Now: the marked corners follow the owner's lines; the other 459 were compared one by one with the 2023 photo, 110 already fitted and stay, the rest follow the real curb. The curbs between corners were followed on the photo as well (5.8 km moved more than 50 cm). Nothing changed within 15 m of the lap line.
        - Found on the way: the side parking was missing on Waldron Street (angled, both sides, street 15 m instead of 8 m wide), MacArthur Drive, Foundry Drive, John R. Wooden Drive, North Russell Street and Andrew Place; also in every installed version since batch 5. Added, with painted bays read off the photo. Those streets no longer get a centre line the real ones don't have.
        - Files: `scripts/outline.json` (the outline 04 uses now), `scripts/bays.json` (bay lines, 08b), `scripts/03e_outline.py` (street edges for paint and signs follow it). The old edges are in `data/*_before_outline.json`.
        - Uncertain: curbs in deep shade or under trees, for example the alley off Smiley Street.
      - A raised curb at the wall by Ross-Ade Stadium (new build only, never installed) is fixed.
      - Running since 15:20: `data/west12.sh` (outline, pits, ground), then `data/west9c.sh` (streets to decals), log `data/west9b.log`; then start `data/west10.sh` (log `data/west10.log`). After that as described above: read every log, look at the pictures, install, commit, notify, stop.
      - Known small leftovers: a square notch in a parking-lot median at (308,-380) and stepped edges at (252,-396), private lot near the levee; River Road's hillside edge has 1-2 m nicks (left alone, it is the lap route); the north end of McCormick Road is cracked concrete in reality, asphalt here.
- **First three real building models installed (14 Dec, 18:21).** Triple XXX, Purdue Memorial Union and one ordinary house, made in another session with the skill `.claude/skills/real-buildings` (owner's request). 1699 MB on disk. Backup: `backup/track_before_buildings1`.
    - They are in their own file, `buildings.kn5` (17 MB), loaded by both layouts. `scripts/real.py` makes `09_houses.py` leave the old versions out; outline and solid wall stay in the track file. Measurements and models are only in `data/buildings/` (git ignores it), copy in `backup/buildings/2026-12-14`.
    - Passed: all of `check_all.sh`, `05n_buildings.py`, `05k_drops.py`. Load from the road before and after: most triangles in view 2.25 M and 2.25 M, most meshes 1366 and 1366. Looked at before/after pictures from the road. The old lawn sign in front of the Union went out with the old building.
    - Not tested in the game. Known gaps per building: the skill's `status.py`.
    - `check_all.sh` needs `V` exported (`set -a; . data/env.sh; set +a`). Without it every check failed while the script still ended with exit code 0; it now stops at once. `data/batch.sh` now installs only when the drop check really finished.

- **Ten more real building models installed (15 Dec, 00:10).** Owner's request: Rawls Hall, Krannert, Armstrong Hall, 3rd and West, the CoRec, and the Northwestern Avenue row: Physics, MSEE, BHEE and the two skybridges joining them. Each skybridge has its own small model so the halls keep their own outlines. All made with the real-buildings skill; every one passes `check.py`. Before/after pictures from the street views looked at.
    - Rebuilt the long way (export, `09_houses.py`, `skin.py houses`, `12_merge.py`, `13_layouts.py`). Passed: all of `check_all.sh` incl. `05n_buildings.py` (13 buildings, each in exactly one file), `05k_drops.py` ("no open high edge", same as the installed track).
    - Load from the road, installed vs new: most triangles in view 2.25 M / 2.24 M, campus 1.91 M / 1.87 M; most meshes 1366 / 1375; median unchanged. `buildings.kn5` grew from 17 MB to 116 MB (six big halls have 4096 pictures). Watch graphics memory when driving campus.
    - Backups: installed track `backup/before_batch9_20261215_0010`, building data `backup/buildings/batch9_20261215_0010`.
    - Skill changes: `check.py` counts a skybridge's walls from its bottom height (OSM min_height). `compare.py` can take `OLDFILE=<installed west_lafayette.kn5>` for before pictures after the houses were rebuilt; without it OLD=1 shows empty ground.
    - Roofs of BHEE and the CoRec come straight from the scan's high and low parts (hipped high wings, flat lower parts, brick steps between them). The first ring-shaped roof missed the scan by 0.9 m.
    - Still off: 3rd and West's map outline differs from Street View by up to about 10 m (north wing, south-east tower). Sides nobody could see are guesses (per building in `status.py`). Not tested in the game.

## In progress
Overnight work from `data/NIGHT_PROMPT.md` (owner approved in chat 15 Dec 00:05: a friend's email with building attachments, push of the combined rebuild, handover buildings with accepted failed checks, a one-time continuation at 3:05 am). Handover copied to `data/handover_batch2/`. Earlier: nothing.

Night 2 log (15 Dec):
- 00:05 Owner approved in chat everything in `data/NIGHT_PROMPT.md` that needed a yes. 00:20 owner: for the last step, after Dehart Street, alternate one Greek house and one academic building, at most 10 buildings per batch.
- 00:15 One-time continuation scheduled for 3:05 am (`west-lafayette-night-continue`); it stops at once if this folder is busy.
- 00:25 Handover batch 2 (seven buildings) copied to `data/handover_batch2/`, merged into `data/buildings/` one by one, status entries merged (13 + 7 = 20). No id was already here. Their spec scripts only read their own files. Check results as the handover says: Mackey wing and Windsor pass; bungalow, Ross-Ade press box, Mackey dome fail only the outline faults the owner accepted; both Aspire blocks fail only the height check (built after the 2018 scan). The owner said to include Aspire although it stands south of the map border.
- 00:25 Skill fixes from the user-level copy brought into the project copy: `make.sh` hands Python a Windows path; `export.py` reads gloss flags given as numbers; `status.py built <id> --owner-accepted`; `trace.py` view option `focal_free`. Track scripts in the other session's copy are identical to these.
- 00:25 No email from the friend yet. Check again after the rebuild and later in the night.
- 00:30 Desktop backup of `data/buildings` (zip, 336 MB, tested), on the owner's word.
- 00:35 The friend's email came with a Drive link, not an attachment; the owner downloaded the zip. Unpacked outside the project: four building folders, a report per building, and `pack.py` (makes the PDF reports with Chrome on a Mac; not a building script, left out). Every .py read for network, process, delete and outside-path use: the specs and trace scripts only write inside their own folder. None was run: the folders already hold the finished spec json and model. Four buildings taken, all pass `check.py`: 117396621, 283273616 (boathouse), 301841334 and 970736982 (houses). Their own "still off" notes kept in `status.json`.
- 00:40 Stopped the rebuild that had only the handover seven (it was in `09_houses.py`) and started one rebuild for all eleven.
- 00:52 **Eleven more buildings installed** (seven from the second building session, four from the friend): Ross-Ade west stand and press box, Mackey dome and Mackey wing, two Aspire blocks, Windsor Halls, a bungalow, the University Book Store, the Purdue Crew boathouse, Zeta Beta Tau, one house. 24 modelled buildings in all. Five go in with a failed check the owner accepted: bungalow, Ross-Ade and Mackey dome (map outline), both Aspire blocks (height: built after the 2018 scan).
    - Passed: all of `check_all.sh`, `05n_buildings.py` ("BUILDINGS FILE OK"), `05k_drops.py` ("no open high edge", same as installed). Load installed vs new: most triangles in view 2.24 M / 2.22 M, campus 1.87 M / 1.87 M, most meshes 1375 / 1385. `buildings.kn5` 163 MB.
    - `05n_buildings.py` crashed on the Mackey dome: landmarks drawn by `campus_marks` have no house footprint. It now falls back to the map outline; 91% of the dome outline is solid in the track file.
    - Before/after from the street (installed vs new, whole track with trees) looked at for all eleven. The Aspire blocks look flatter than the generated blocks they replace (painted windows, no storefronts); the owner said to include them. Their windows and glass entry are on the follow-up list.
    - Backups: installed track `backup/before_batch10_20261215_0052`, building data `backup/buildings/batch10_20261215_0052`. Not tested in the game.
- 01:20 Dehart Street started (step 3). 35 houses left (one was modelled in the first batch). Facts made for all 35. Wrote a private quick level-B house builder, `data/buildings/hb.py` (roof planes fitted to the scan over the outline's smallest rectangle, walls on the outline, openings from `house.json`, porch, sides not seen get a pattern marked guess). It is NOT run on any house yet. Its roof fit is thrown off by trees over the houses (fits miss 0.2 to 1.4 m). Next: mask tree cells with `canopy.npz` 'multi' and use the trimmed least-squares fit from `scripts/09_houses.py` `fit()`, then do the first ten houses in `data/dehart_ids.json` order: trace each front on a rectified Street View, `make.sh`, `check.py`, compare. Stopped here: usage limit reached.
- 03:06 Scheduled continuation started. Folder quiet: no file in `build/` or `data/*.log` changed in 10 min, no Blender or Python running, the other sessions here idle since 01:01. Python and Blender found.
- 03:08 `hb.py` roof fit: cells the scan saw as tree crown (`canopy.npz` 'multi') are left out, and the plane is fitted with the trimmed least squares from `09_houses.py`. On the house traced in the first batch it now lands within 0.07 m. Old version kept as `data/buildings/hb_v1.py`.
- 03:12 Bug found in `hb.py`: roof faces were cut with the wrong sign, so every hip or gable came out wrong (check.py: 0.64 m off the scan, 11% of faces backwards). Fixed; the first house now passes every check.
- Method for each Dehart house (level B): one Street View front on screen (temporary folder, nothing saved in the project), corners of the front wall read with `enlarge.py`, openings turned into metres with a plane homography from the four wall corners (`rectify.py`, in the scratch folder), roof from the scan fit, `make.sh`, `check.py`, then photo/model overlay with `compare.py` from a camera fitted to the two wall corners. Overlay corrections are written into `house.json` notes. Helper `data/buildings/hdone.sh` records a passed house in `status.json`.
- 03:17 House 1117014604 built (level B, about 10 min including the tools): green lap siding, hip roof, front traced 2026-03. Left out: hipped front dormer, chimney, carport. Sides and back are a guess.
- 03:19 `hb.py` takes `parts` in `house.json`: strips across one outline side, each with its own roof fit and wall bands (stone, brick), walls between parts marked as inner walls. Same spec as before for a one-part house (checked on 1117014604). Old version `data/buildings/hb_v2.py`.
- 03:24 House 1117015067 built (level B, about 7 min): split-level, two-storey part with tan brick lower storey and maroon siding, one-storey wing; split point read off the scan profile. Before: a flat brick block. Upper floor's east end hidden by a tree.
- 03:33 House 1117014573 built (level B, 9 min): white two-storey house, side-gable roof from the scan. Photo, scan and map disagree on the front width, so openings are placed in proportion and may be a little off. 1117014598 is the house from the first batch (already installed), skipped.
- 03:37 House 1117015046 built (level B, 8 min): brick cottage, steep side gable, garage set back on the west with a white door (new opening kind `g` in `hb.py`). Cross gable and arched portico over the entry left out.
- 03:46 House 1117014601 built (level B, 9 min): ivy-covered brick colonial with a low east wing over a garage. The roof fit was thrown off by a strip of the map outline where the scan shows ground (patio); roof read off a 1 m scan grid instead, and new `hb.py` options `deg`, `inset` and `roof_rect` used for it.
- 03:46 `hb.py` fix: concave roof faces (outlines with a notch) are split into triangles; the kit fills a polygon as a fan, which had flipped part of a roof (check.py: faces outwards 0.73%). The four earlier houses were rebuilt with it and still pass every check.
- 03:54 House 1117014605 NOT built: after three rounds the level-B roof still missed the scan (half within 0.67 m, limit 0.5). Street gable over the front half, side gable behind, lower mixed back part. Status `started`, front openings kept in its `house.json`; the generated house stays. New `hb.py` options on the way: lean-to roofs `sh0`..`sh3`, `cut` (a part limited across a second side).
- 03:59 House 1117014602 built (level B, 12 min): dark brick Tudor, side-gable roof from the scan with a steep front gable over the recessed entry. New `hb.py` feature `gables`: a front gable with its two slopes, rakes and a gable wall that takes windows; its projection read from scan cells in front of the outline. The garage beside it is outside the map outline. `data/buildings/hb_v3.py` is the version before.
- 04:01 House 1117015046 rebuilt with its front cross gable (traced feet and peak); still passes every check.
- 04:04 House 1117014569 built (level B, 11 min): grey-green ranch, west wing with its gable to the street and a bay window, east wing side gable with five windows. Scan fit within 0.07 m.
- 04:05 House 1117015063 NOT built: the scan puts the building west of the map outline and narrower than it (bare ground in the outline's east strip). `hb.py` builds walls on the outline, so it needs a corrected outline first. Logged in `status.py`.
- 04:07 House 1117014574 built (level B, 9 min): small bungalow, gable to the street, enclosed screened porch on a brick knee wall; back wing with an east-west ridge (`inset` used for its off-centre ridge).
- 04:12 House 1117014570 built (level B, 9 min): narrow two-storey house, steep gable to the street, shingle siding, shed roof over the enclosed porch (`porch` with no posts).
- 04:17 House 1117015061 built (level B, 10 min): raised ranch with a gable to the street and a garage door in the slope. New `hb.py` key `base` (walls reach deeper than 1 m below the reference). The real garage floor sits in a driveway cut that the track ground does not have, so the door stands on the track ground, higher than in reality.
- Photo scale: on several houses the photo's vertical scale came out about 1.1 to 1.3 times the horizontal one (viewport 1024 x 768 scaled evenly to 800 x 600, so not the screenshot). Heights were taken from a vertical reference where one exists (door, garage door, ground); otherwise in proportion between eave and ground. Logged per house.
- 04:18 Batch 11 (ten Dehart Street houses, level B) rebuild started the long way: `data/batch11.sh`, log `data/batch11.log` (export, 09_houses, skin houses, 12_merge, 13_layouts, check_all, drops, load new and installed).
- 04:46 **Ten Dehart Street houses installed (batch 11, level B).** 34 modelled buildings in all. Before/after pictures (model renders only): `data/batch11_pics/` (`all.jpg`; the "after" renders show the new model without its neighbours).
    - Passed: all of `check_all.sh` (0 failures, "BUILDINGS FILE OK", every tree on the ground), `05k_drops.py` ("no open high edge"), and every house's own `check.py`. Installed files identical to the tested ones.
    - Load installed vs new: most triangles in view 2.22 M / 2.22 M, campus 1.87 M / 1.87 M, west 2.14 M / 2.14 M; most meshes 1385 / 1394. `buildings.kn5` 176 MB. 1830 MB on disk.
    - Backups: installed track `backup/before_batch11_20261215_0446`, building data `backup/buildings/batch11_20261215_0446`.
    - Two Dehart houses left on the generator and logged in `status.py`: one with a street gable and a lower back part the level-B roof could not fit, one whose map outline is off.
    - **Not tested in the game.** Previews and number checks only; frame rate and how the houses look while driving are unknown.
- 04:50 Stopped after batch 11. Next for Dehart Street, in `data/dehart_ids.json` order: 1121116277 (raised ranch, hip roof, garage under), 1117014600 (bungalow mostly behind a tree), 1117014599 (brick colonial, clear front view), 1117014572 (needs a view from further west), then the rest. Front photos were looked at for these four, nothing saved. Method and tools: see the 03:08 to 04:17 entries; `hb.py` now has parts, cut, inset, roof_rect, deg, lean-to roofs, front gables, porch, garage doors and base.
- 08:01 Ten more Dehart Street houses built (level B, 8-14 min each), fronts traced from Street View on screen: 1117014599 (brick colonial, hip roof, portico), 1121116277 (raised ranch, garage doors under), 1117014600 (bungalow, screened front recess), 1117014572 (bungalow with a lean-to west part), 1117014571 (hip-roof bungalow, three screened porch bays), 1117015042 (bungalow, brick band), 1117015041 (ranch with a flat-roofed end), 1117015043 (bungalow), 1117015044 (two-storey, three roof parts), 1117015045 (bungalow with an enclosed brick-and-white front porch). New `hb.py` opening kind `p`: a dark screened recess between posts. Fronts traced, sides and backs guessed.
- 08:03 Batch 12 rebuild the long way (`data/batch12.sh`, log `data/batch12.log`).
- 08:35 **Ten more Dehart Street houses installed (batch 12, level B).** 44 modelled buildings in all. Before/after pictures (model renders only): `data/batch12_pics/` (`all.jpg`).
    - Passed: all of `check_all.sh` (0 failures, every tree on the ground), `05k_drops.py` ("no open high edge"), and every house's own `check.py`.
    - Load installed vs new: most triangles in view 2.22 M / 2.21 M, campus 1.87 M / 1.87 M, west 2.14 M / 2.14 M; most meshes 1394 / 1404. `buildings.kn5` 184 MB.
    - Backups: installed track `backup/before_batch12_20261215_0833`, building data `backup/buildings/batch12_20261215_0833`.
    - Still off: 1117014572's roof reads like a saltbox; porch hip roofs, small entry gables, piers, shutters and chimneys are left out on several houses.
    - **Not tested in the game.** Previews and number checks only.
- 08:10 Fronts for batch 13 traced on screen (nothing saved): ten more Dehart houses on both sides of the street, settings written, not built yet.
- 08:40 Batch 13: ten more Dehart Street houses built (level B, 7-16 min each): purple ranch, white storybook cottage, white bungalow with a brick porch and two-storey back, dark bungalow with a green gable, white ranch, grey bungalow with a garage wing, red brick ranch (hip roof, low flat north part), narrow white two-storey house, white storey-and-a-half house with a centre gable, small white cape. Fronts traced on screen, sides and backs guessed.
    - Check fix: `check.py` height test now leaves out scan cells where the 2018 scan saw several returns (tree crowns), the same mask `hb.py` already used for its roof fit. Three houses under big trees had failed with roofs "3.7 m too low" because tree crowns high above the roofs were counted as roof; with crowns left out they match within 0.1-0.4 m. The check prints how many points it left out. No limit was changed.
    - `hb.py` fix: flat roofs had no edge between the top and the boards below (a 16 cm slit, seen by the faces check). They now get an edge board. The four earlier houses with flat parts were rebuilt with it; every built house still passes `check.py`.
    - Camera note: the screenshots' focal length is about 384 px (vertical view 76 degrees, as `cam.py` uses), not 521 px. New helpers `data/buildings/tools/hit.py` and `rects.py` turn screenshot pixels into wall positions with it; where the Street View position is a few metres off, positions are stretched between the visible corners and the outline ends.
- 09:37 **Batch 13 installed (ten Dehart Street houses, level B).** 54 modelled buildings in all. Before/after pictures (model renders only): `data/batch13_pics/` (`all.jpg`).
    - Passed: all of `check_all.sh` (0 failures), `05k_drops.py` ("no open high edge"), every house's own `check.py`.
    - Load installed vs new: most triangles in view 2.21 M / 2.21 M, campus 1.87 M / 1.87 M, west 2.14 M / 2.14 M; most meshes 1404 / 1414. `buildings.kn5` 193 MB.
    - Backups: installed track `backup/before_batch13_20261215_0937`, building data `backup/buildings/batch13_20261215_0937`.
    - Left on the generator: 1117014605 (street gable over a side-gable body: three rounds, still 0.67 m off; needs a cross-gable roof), 1117015063 (map outline off).
    - **Not tested in the game.**
- 09:40 Last step (alternate Greek and academic) started. Picked by the skill's ranking (what a driver sees most): FarmHouse fraternity (highest-ranked Greek house) and Wang Hall (highest-ranked academic building; parking garages left out as not academic). Passed over for now: Triangle Fraternity (plain tan brick walls hidden by trees from all three roads, little gain over the generator), Alpha Chi Rho (photo wall height and scan roof edge disagree; needs a second view), the Armory (arched drill-hall roof the house builder cannot make; level A).
- 09:50 Batch 14 built: the last three Dehart Street buildings (a dark blue two-car garage with a loft window, a tan two-storey house on a wooded slope seen only through branches, a brown split-level with a garage under the east end and a greenhouse on the front) and Wang Hall (first academic building of the last step).
    - Wang Hall: four storeys, stone shop floor, six bays per wing, glass entrance tower; traced from three Street View spots along Northwestern Ave (Aug 2025). The level-B limits (1024 picture, 5,000 triangles) cannot hold a hall that long and tall (the picture packing failed even at 4 px per metre), so `hb.py` now reads `picture`, `budget` and `budget_why` from a house file; Wang Hall uses picture 2048 and 15,000 triangles (11,518 used), reason written in its spec. Roof within 0.12 m of the scan. Still off: the entrance tower is drawn flush with the front (the map outline is one flat front), canopy and lettering left out.
    - FarmHouse fraternity NOT built: the map outline is wider than the walls on three sides (scan sees ground inside it) and the north wing roof is steeper than a level-B fit; three rounds, still 0.9-1.0 m off. Needs level A with a traced outline. Front openings stay in its house file.
- 10:24 **Batch 14 installed (four buildings).** 58 modelled buildings in all. Before/after pictures: `data/batch14_pics/`.
    - Passed: all of `check_all.sh` (0 failures), `05k_drops.py` ("no open high edge"), every building's own `check.py`.
    - Load installed vs new: most triangles in view 2.21 M / 2.21 M, campus 1.87 M / 1.86 M, west 2.14 M / 2.13 M; most meshes 1414 / 1416. `buildings.kn5` 200 MB.
    - Backups: installed track `backup/before_batch14_20261215_1024`, building data `backup/buildings/batch14_20261215_1024`.
    - Dehart Street is finished except two houses left on the generator (see 09:37).
    - **Not tested in the game.**
- 10:30-11:30 Batch 15 built, alternating Greek and academic, most visible first (ranking score, then whether a clear Street View exists):
    - Pi Kappa Phi (Greek): limestone Tudor-style house; picked as the Greek house with the simplest outline and a clear front view. New `top` option in `hb.py`: a hip or gable roof cut flat at a given height (its steep roof edges end in a flat top, as the scan shows). Still off: front gables of the end wings, dormers and entry arches left out.
    - Lawson Hall (academic): highest-ranked academic building left that the generator draws badly; brick over a stone ground floor, curved glass corner, road-side openings traced. Still off: the north stair tower is light concrete in reality (drawn brick); glass corner without mullions.
    - Chi Omega (Greek): front gable and slate roof; roofs set by hand from the scan after the automatic fit missed (west wing gable, east front a slope to a flat top). Still off: dormers left out; camera spot a few metres off, positions stretched to the outline.
    - Nelson Hall of Food Science (academic): picked next by score; six roof parts from the scan (main roof, south wing, low corner, round-topped middle hall drawn as a low gable). South street had no Street View (only an indoor photo), traced from the west.
    - Alpha Chi Sigma (Greek): blue square house with a hip roof; small but next to the road.
    - Matthews Hall (academic): window bays traced in one view, checked in two more and repeated along the road side.
    - Lawson, Nelson and Matthews use the level-A size limits (picture 2048, 15,000 triangles), reason written in each spec, as for Wang Hall.
    - Not built: Phi Kappa Tau (Street View Mar 2026 shows a cleared lot: torn down; generated box still in the track, owner to decide); Zeta Tau Alpha (3 rounds, roof passes but 5,272 triangles against 5,000); Kappa Sigma (roof parts do not settle, 0.61 m, and 5,378 triangles); Alpha Kappa Lambda (front behind trees and cars, front gable where the 2018 scan is flat). Delta Tau Delta and Phi Delta Theta not tried: both need 6-7 roof parts and would go over the level-B size limit like the two above.
    - The browser pane was narrower than 800 px, so screenshots came scaled to 544 x 408; they are scaled back to 800 x 600 before measuring.
- 12:04 **Batch 15 installed (six buildings).** 64 modelled buildings in all. Before/after pictures: `data/batch15_pics/`.
    - Passed: all of `check_all.sh` (0 failures), `05k_drops.py` ("no open high edge"), every building's own `check.py`.
    - Load installed vs new: most triangles in view 2.21 M / 2.21 M, campus 1.86 M / 1.86 M, west 2.13 M / 2.13 M; most meshes 1416 / 1422. `buildings.kn5` 216 MB.
    - Backups: installed track `backup/before_batch15_20261215_1204`, building data `backup/buildings/batch15_20261215_1204`.
    - **Not tested in the game.**
- 12:10-14:00 Batch 16: the owner OKed level-A size limits for the big multi-wing Greek houses (15 Dec). Reason written into each spec.
    - Zeta Tau Alpha: rebuilt with level-A limits; west wing roof changed to a slope ending in a flat top, which fits the scan better. Still off: pediment, Greek letters, dormers and chimneys left out; the real west roof is a hip with dormers.
    - Delta Tau Delta: north side traced from the parking lot (Street View Mar 2026). Its two big roofs have off-centre ridges, so each is drawn as two one-way slopes fitted to the scan. The scan cells along the north edge are raised by dormers and the gutter, so the eave there follows the photo. Still off: dormers, chimneys and the rendered stair block left out.
    - Phi Delta Theta: north front traced from two Street View spots (May 2026): brick house with a white attic storey, a two-storey columned portico (drawn as a dark recess with white posts) and a three-storey brick wing. Still off: pediment, balcony, column capitals, Greek letters and steps left out.
    - Phi Kappa Tau: the house is gone (cleared lot on Street View, Mar 2026). Its generated box is taken out of the track through the drop list in `scripts/campus.py` (assumed; the owner can undo it there).
    - Kappa Sigma NOT built: three more rounds with level-A limits; size now passes but the roof stays just outside the height limit. Logged with `status.py off`.
- 14:31 **Batch 16 installed (three Greek houses, one torn-down house taken out).** 67 modelled buildings in all. Before/after pictures: `data/batch16_pics/`.
    - Passed: all of `check_all.sh` (0 failures), `05k_drops.py` ("no open high edge"), every building's own `check.py`.
    - Load installed vs new: most triangles in view 2.21 M / 2.21 M, campus 1.86 M / 1.84 M, west 2.13 M / 2.13 M; most meshes 1422 / 1425. `buildings.kn5` 226 MB.
    - Backups: installed track `backup/before_batch16_20261215_1431`, building data `backup/buildings/batch16_20261215_1431`.
    - **Not tested in the game.**
- 14:49 **Phi Delta Theta fixed and reinstalled (`buildings.kn5` only).** The owner saw that it did not line up with the photo: the portico was one dark slab and the pediment was missing. Now four white columns, a white beam over three dark bays, and the pediment drawn as the front of the cross gable the scan shows over the main wall. Picture: `data/batch16_pics/117396592_fix.jpg`.
    - Passed: `check.py` (all), all of `check_all.sh` (0 failures, "BUILDINGS FILE OK"); load unchanged (most triangles 2.21 M, campus 1.84 M, west 2.13 M).
    - Backups: installed file `backup/before_pdt_fix_20261215_1449`, building data `backup/buildings/batch16b_20261215_1449`.
    - Still off: columns are flat white posts (no round shafts, capitals or fluting); balcony, balustrade, Greek letters, steps and terrace wall left out. **Not tested in the game.**
 Waiting for the owner to drive past the three modelled buildings; no more buildings before the OK. Batch 8 was the last area for now (owner, 14 Dec 12:05). The owner drove it in the game on 14 Dec: "it looks amazing and works great". Average frame rate 150-180 at 3440x1440 (owner's reading, batch 8, RTX 3050 6 GB laptop). The earlier 250-300 was at 1080p or 720p, so the two are not comparable; the lowest frame rate is not known. The stuck car after a crash was not mentioned. Next area only when the owner says so.

## Buildings: where we stopped (15 Dec 2026)

Building work is paused here; the next focus is lighting and graphics with Custom Shaders Patch.

- **Built and installed:** 67 buildings with their own models (22 level A, 45 level B), all in `buildings.kn5`. Campus landmarks (Memorial Union, Rawls, Krannert, Armstrong, MSEE, Physics, Wang, Lawson, Nelson, Matthews and others), all of Dehart Street, and the Greek houses Pi Kappa Phi, Chi Omega, Alpha Chi Sigma, Zeta Tau Alpha, Delta Tau Delta and Phi Delta Theta (portico fixed after the owner's check). Every other building is still the generated version.
- **Logged as still off (not built):**
    - FarmHouse fraternity: map outline wider than the real walls on three sides, roof steeper than the level-B fit; needs level A with a traced outline.
    - Kappa Sigma: crossing gables and a tall entrance block; after six rounds the roof stays just outside the height limit; needs a traced roof plan (3D view).
    - Alpha Kappa Lambda: front hidden by trees and parked cars, and the photo shows a gable where the scan is flat; needs a clearer view.
    - Two Dehart Street houses: one with a street gable over a side-gable body (needs a cross-gable roof), one whose map outline is off from the scan.
    - Phi Kappa Tau: torn down; its box is taken out of the track.
- **Next in the ranking** (what a driver sees most, level A): FUSE apartments, Campus Edge, Hi Vine, Hub, Rambler, the Northwestern parking garage, Continuum, Verve, the Grant Street and University Street parking garages.
- Rules that stay: one building at a time from Street View on screen, specs and traced numbers only in `data/buildings/` (not tracked), backups in `backup/buildings/`.

## Robinson Street houses from a second computer (15 Dec 2026)

- 20 level-B house models arrived as zip files from the owner's second computer (built there with the same kit). Zips copied into a private folder, scripts read before running, merged into `data/buildings/` (not tracked). Backup before the merge: `backup/buildings/robinson_before_20261215_1752`.
- `check.py` here: 19 of 20 pass every check. One small cottage fails the height check: the 2018 scan over it mostly sees tree crowns, so the old generator had made it a 3 to 4 storey tower. The owner looked at the new model (a 1.5 storey white cottage) and accepted it; logged in its status note.
- Long rebuild (export, houses, paint, merge, layouts, CSP config, all track checks): every check passes, no open high edge.
- Load, before → after (worst view): first part 2.21 M → 2.20 M triangles, 1425 → 1445 meshes; campus 1.84 M both; west 2.13 M both. File 12.53 M → 12.60 M triangles.
- Installed 15 Dec 18:39; the game folder matches the build. **Not tested in the game:** only previews and number checks.

## Batch 17: Lilly Hall and the Mathematical Sciences Building (15 Dec 2026)

- **Lilly Hall** (level A, budget doubled for its size and many wings): front on Mitch Daniels Blvd **seen** on Street View (May 2026, positions from an unsolved view, about 0.5 m): three storeys of red brick, twelve groups of four white-framed windows per storey. Wall and roof heights of every part **measured** from the 2018 scan. Other sides **guessed** (painted window rows with the front rhythm). Left out: small vents between storeys, the hedge.
- **Mathematical Sciences Building** (level A, budget doubled): west face **seen** on two Mapillary photos (2021, CC BY-SA 4.0, logged): brick tower with narrow window strips, a light stone band round the top, light ground floor. Heights **measured** from the scan. **Still off:** the real strips come in pairs and run nearly floor to floor; here they are evenly spaced, one window per storey (taller painted strips made the faces check fail). North, east and south faces **guessed** like the west face.
- **Smith Hall: not built.** Front on University Street seen (March 2026); the Mitch Daniels Blvd front is hidden by trees in every street view. After several rounds the faces check stays just over its limit (thin wall ends round the hipped middle block show their backs). Left as the generator box, logged as off, limit not widened.
- Fault found on the way: in the hall spec kit a single traced side has to be written as a run to the next corner; written to its own corner it takes in every side, and all walls got the front's height. Fixed in both specs; the kit itself is unchanged.
- Rebuild with `data/batch17.sh` (export, houses, paint houses and streets, merge, layouts, CSP config, all track checks, CSP check). Every track check passes; no open high edge (list the same as installed). The CSP check fails on the same 484 decal and 105 paint spots as the installed version (logged on 15 Dec at the CSP install); this batch does not change it.
- Load, before → after (worst view): first part 2.20 M → 2.21 M triangles, 1445 → 1447 meshes; campus 1.84 M both, 1105 → 1107 meshes; west 2.13 M both. File 12.60 M → 12.62 M triangles.
- Installed 15 Dec 19:56, game closed; the game folder matches the build. **Not tested in the game:** only previews and number checks.

## Racing kerbs at the lap's corners (16 Dec 2026)
- Owner's request: kerbs like a street circuit at the corners of the lap, smoother, and not something that wrecks the car when you touch it.
- Before: the curb a car actually touched was a ramp of 9 to 16 cm in the ground mesh, with grass grip (0.6) and drag. The visible curb stood up to 19 cm tall and did not match it.
- New `scripts/kerbs.py`, used by `08_streets.py`: low red and white kerbs (1 m blocks) at all 14 lap corners. They run along the inside of each turn and along the outside from the apex to past the exit, 889 m in 25 pieces. Short stray pieces across junction mouths are left out.
  - Shape across: starts 1 m inside the road edge at road level, rises to 6 cm at the edge, then follows the ground 0.55 m beyond it. The ends rise over 2.5 m. There is no kerb where a wall or bank meets the road.
  - The city curb gives way to the kerb along those stretches. The kerb is both seen and driven on (`1KERB_*`, about 25,000 triangles).
  - Surface `KERB`: grip 0.92, kerb sound, force feedback and rumble, values copied from the game's own Magione circuit. Added to `surfaces.ini` by `08_streets.py`, and by `04_build.py` for future full builds. `14_csp.py` treats it as paved and rough.
  - The kerbs are in the shared track file, so free roam has them at the same corners too.
- Dropped at the owner's word: paving the River Road median islands beside the lap's divider, and smoothing Vine Street. Both would need the road itself changed; the owner said to leave the road as it is.
- Checks: every track check passes. Lap road missing at 0 of 4612 points; walls in a driving line 0; bumps 0 findings; race car on the lap peak 1.0 g; solids on the road 0; trees on the ground; no open high edge; buildings file OK. The CSP check fails on the same known item as before (cracks and drains sitting under 1 cm above the road); the kerbs don't touch it.
- Load: 12.62 → 12.64 M triangles in the file. Busiest view in the first part 2.21 → 2.22 M.
- Installed 16 Dec 21:20 with the game closed; the game folder matches the build. Backup: `backup/track_before_kerbs_20261216`. **Not tested in the game:** only preview renders and number checks. Not yet felt: how the kerbs drive, the rumble on the wheel, and the sound.

## Smoother lap road (16–17 Dec 2026)
- Owner's request: the lap road should drive like a street circuit: smooth, flat, predictable grip. Felt in the game: a couple of bumps, air on Vine Street before the braking zone, brakes that lock far too easily. Free-roam roads off the lap stay as they are.
- **Measured first** with the new `scripts/lapride.py`: the road height along the lap in three lanes (left, centre, right, 1.8 m apart), how hard the car is pushed up or down at the lap speed (capped at 100 km/h), and the crests where a car at 100 km/h would go light.
  - Assumption, logged: the lanes follow the rounded driving line, not the street centre. On the street centre the car would have to turn 6–7 g sideways in two corners, which showed false bumps on the cross-slope there.
  - Before (installed track): 55 / 36 / 62 m of the lap over 0.4 g (left / centre / right), peak 1.18 g (right lane on the Wiggins ramp), one take-off spot (Vine Street crest, the air the owner felt).
- **Grip:** the lap road is surface ROAD, grip 1.00, no damping, no bumps added: the same as the game's default ROAD. Kunos tracks use 0.91 to 1.00 (Magione 0.97–1.00, Vallelunga 0.91–0.95, Highlands 0.95). Nothing to change; left as it is.
- **Brakes, measured not changed:** the car in the race file is the Tatuus FA01 (assumption, logged: "Taurus" in the request means this car). It has no ABS and no traction control, 530 kg, brake torque 1800 Nm, 53% front, very stiff front springs (about 3 cm travel), slicks that are cold at the start. The pedal setting has a steep curve (gamma 2.4) and reaches full brake at 94% of travel. So the lock-ups come mostly from the car and the pedal curve; bumps made them worse, and those are now gone. Nothing in the car or the controls was changed. Tips for the driver: brake bias back a step or two in the cockpit, or a lower brake gamma in the controls.
- **New `scripts/lapsmooth.py`**, run after `04_build.py` in `build_all.sh`. It moves only heights of the road surface on the lap and up to 17 m beside it, fading out, and leaves every other vertex alone:
  - Bumps along the road smoothed over a few metres, the crown across the road kept but made even, then a fit of the road vertices that removes the kinks between faces.
  - Crests and dips limited so that at the lap speed the car is never pushed more than 0.4 g up or down. Real hills stay: the change is 99% within 3.5 cm, 7.9 cm at most.
  - Side streets keep their own slope where they meet the lap; walls, kerbs, runoff and the route did not move.
  - Shared change, unavoidable: free roam uses the same road, so the lap's streets are smoother in free roam too. Nothing off the lap changed.
- Tried and dropped: rebuilding the lap road as a finer mesh in `04_build.py`. A rebuild of the ground now differs from the installed one by up to 12 cm away from the lap (two ground scripts were changed after that build), so the installed ground is edited in place instead.
- Held back, after 3 tries: the dip at the bottom of the Robinson Street hill (right lane) stays at 0.54 g, just over the 0.5 g aim. It sits where a side street meets the lap; flattening it harder made it worse.
- After: 3 / 4 / 6 m over 0.4 g, peak 0.54 g (Robinson, right lane), every other spot of the lap under 0.5 g, take-off spots 0. Worst crest at 100 km/h from -0.40 to -0.28 g. Race-car check on the lap: peak 1.0 → 0.8 g, rms 0.13 → 0.07 g.
- Rebuilt on the new road: paint, curbs, kerbs, ramp walls, props, decals; then merge, layouts, CSP config. Props, decals and paint changed only near the lap.
- Checks: every track check passes, the same as before (road missing 0 of 4612, walls in a driving line 0, bumps 0 findings, solids on the road 0, trees on the ground, no open high edge, buildings file OK). The road still matches the height scan on the lap: 95% within 6.9 cm. CSP check: the same known item as before. Load unchanged: 12.64 M triangles, busiest views 2.22 / 1.86 / 2.15 M. Preview of Vine Street: no steps or holes.
- Installed 17 Dec 00:26 with the game closed; the game folder matches the build. Backup: `backup/track_before_lapsmooth_20261217`. **Not tested in the game:** only number checks and preview pictures. Not yet felt: whether the bumps and the Vine Street air are gone at speed, how the brakes feel now, and the force feedback over the smoothed stretches.

## Lap only: River Road medians and State Street curbs by JL Records (17 Dec 2026)
- Owner's request (16 Dec, confirmed "yes, after install"): for the lap, remove the River Road medians (curb and grass, not the barrier) and the curbs on State Street by JL Records that stick into the road; move the remade kerb there back against the wall and remove what is left between.
- New `scripts/13b_lapcut.py`, run after `13_layouts.py` in `build_all.sh`. Both layouts share the track file, so it makes the shared file the lap's version and puts the old pieces back into `freeroam.kn5`:
  - **River Road:** the three grass medians the divider stands on (418 m2) come down to road level (15–18 cm) as ROAD with the road picture; the road edges round them stay where they were, so there is no step. The divider stays; its blocks already reach 30 cm into the ground.
  - **State Street** (the lap between the corner by JL Records and the west end, about 220 m): between the road and the lap walls there are no city curbs or sidewalks; the ground there (566 m2 of paving and grass) is ROAD and follows the road edge out to the wall. A 15–17 cm bank in front of the wall at the west end is gone. The ground only comes down, never up.
  - **Kerb by JL Records:** the old one (in the road, 3.5 m from the wall) moved to free roam; a new one of the same shape (46 m) runs along the foot of the wall, 3 cm short of it (`lap.kn5`).
  - **Free roam:** keeps the medians, curbs, sidewalks and both old kerbs exactly as before, from its own file, 1.2 cm higher than the lap's road underneath. Checked at 16,104 points over these areas: the same surface everywhere, at most 1.2 cm higher.
- Assumptions, logged: "the road with JL Records on it" is the lap's whole State Street stretch; the turn-7 racing kerb on the nose of the northern median went with the median (it would stand in the middle of the road); the grass strip with a yellow curb at the slip-road mouth on the outer edge of River Road is not a median and stays.
- Left as it is: the road picture still shows a pale gutter line where the old road edge and the median outlines were, like a filled-in kerb line on a real street.
- `14_csp.py` now also reads the material names of the two layout files, so the new kerb and free roam's copies get the same CSP treatment as the originals.
- Checks: every track check passes as before (road missing 0 of 4612; walls in a driving line 0; bumps 0 findings; solids on the road 0; trees on the ground; no open high edge; buildings file OK; race car on the lap peak 0.8 g). Road faces pointing down 0; 44 more road faces steeper than 25%, 0.4 m2 in all, all under the wall blocks or slivers at a block's foot. Lap ride unchanged (peak 0.54 g, take-off spots 0). CSP check: the same known item. Load: 12.64 → 12.65 M triangles, busiest views 2.23 / 1.87 / 2.16 M.
- Installed 17 Dec 01:42 with the game closed; the game folder matches the build. Backup: `backup/track_before_lapcut_20261217`. **Not tested in the game:** only number checks and preview pictures. Not yet felt or seen in the game: driving over the old median areas and the wider State Street, the new kerb at the wall, and whether free roam looks the same as before.

## Lap only: turn 6 exit paved to the wall (17 Dec 2026)
- Owner's request: remove the kerbs on the outside of the exit of the left turn at the end of Vine Street (turn 6, onto the street that leads to the Wiggins ramp); then "pave to the wall", the grass behind the kerb should be gone.
- The outside of that exit had one racing kerb piece. It wraps round the corner by the crosswalk and then runs along the wall, so it looks like two. It is off the lap now; the inside kerb of turn 6 stays.
- The grass verge behind it (about 7 cm above the road, the old curb ramp) is ROAD now, flat from the old road edge to the wall line, from the corner to where the road meets the wall further east (90 m2 or so). Done in `13b_lapcut.py` (`ONESIDE`, `GONE_AT`), the same way as State Street: ground only comes down, at most 20 cm under the wall blocks.
- Free roam keeps the kerb and the grass, from `freeroam.kn5`, 1.2 cm higher than the lap's road underneath. Checked at 17,976 points over all the lap-only areas: the same surface as installed free roam, at most 1.2 cm higher.
- Checks: every track check passes as before (road missing 0 of 4612; walls in a driving line 0; bumps 0 findings; solids on the road 0; trees on the ground; no open high edge; buildings file OK; race car on the lap peak 0.8 g; scan match on the lap 95% within 6.9 cm). 9 more road faces steeper than 25%, all on the wall line under the blocks. CSP check: the same known item. Load: 12.65 M triangles, busiest views 2.23 / 1.87 / 2.16 M.
- Installed 17 Dec 12:30 with the game closed; the game folder matches the build. Backup: `backup/track_before_turn6_20261217`. **Not tested in the game:** only number checks and preview pictures.

## Graphics with Custom Shaders Patch and Sol (15 Dec 2026)

Owner's prompt 2 (15 Dec): CSP and the free Sol weather pack, as extras only; the track must still work in plain AC. Nothing below has been driven yet: every setting is **UNTESTED in the game**. Driving list: `csp/DRIVE_TEST.md`.

- **CSP v0.2.11** (build 3465, the "recommended" version from acstuff.club), installed 14:57 with the game closed: `extension/` and `dwrite.dll` copied to the game folder, checked identical (694 files). Backup first: `backup/csp_before_20261215_1457` (the game folder had no CSP before).
- **Sol 2.2.9**, installed 15:44 from the archive the owner downloaded from Sol's official page (it needs an account). Copied by hand as Sol's guide says: weathers, Sol's weather style and controllers, filters (323 files, all checked identical, none of the game's files overwritten). Left out: Sol's four in-game apps. Backup and the list of every Sol file: `backup/sol_before_20261215_1544`.
- **Preset for the RTX 3050 6 GB at 3440x1440** (aim 60 fps), in `csp/preset_rtx3050_3440x1440/`, copied to the game's settings folder (`Documents/Assetto Corsa/cfg/extension`). Each untested:
    - Weather FX: on, Sol style, CSP's base controller (the session shows the weather picked in Content Manager), extra cloud fidelity off.
    - Extra FX: on; screen-space reflections off (since the first drive), ambient occlusion off, motion blur off, TAA on.
    - Grass FX: quality 1, grass shadows off. Reflections: cubemap 512, no dynamic local cubemaps. Lights: at most 4 cars with lights, none in mirrors or reflections. Shadows: split distance 150.
    - Game `video.ini`: cubemap one face per frame, filter `__Sol` (originals in both backups). Sol's tip of two faces per frame not used, for the frame rate.
    - If under 60 fps: Extra FX off first, then grass quality 0, then shadow distance 100.
- **Track config** `extension/ext_config.ini`, written by the new last build step `scripts/14_csp.py` from the material names in the built files (so it follows every rebuild). Each untested:
    - Masonry (brick, stone, concrete, block, foundations) and the walls of the modelled buildings: low shine.
    - Window pictures of the 67 modelled buildings: light reflective shader (lowered after the first drive).
    - Night (from sunset): window glass of the modelled buildings glows warm (every window the same); every lamp head glows and casts a downward warm light (719 lamps).
    - Grass FX on the lawn materials only; road, kerbs, sidewalks, paint, gravel, paving, water and walls block it. The colour mask that keeps grass off driveways painted into the lawn picture is a guess on CSP's meaning.
    - Rain FX: puddles on the asphalt, soaking lawns and gravel, rough sidewalks and kerbs, wet painted lines.
    - Tree shading: CSP's own for the tree shader; nothing added.
    - Not done: traffic and walk signals do not light (a plain glow would show red and green at once; a timed sequence needs a script).
- **CSP look check** `scripts/05o_csp.py` (new): flipped normals, flicker of paint and decals on the road, see-through faces without a back face, glow without an emissive map.
    - Flipped normals: 183 of 12.5 M faces (0.00%), ok. Leaves and wires are two-sided cards that keep an "up" normal on purpose.
    - Flicker: the wear decals (cracks, tar seals, potholes, skid marks, manholes, drains) were only 6-7 mm over the road. Fixed in the build scripts in three rounds: every decal 6 mm higher (`08b_decals.py`, order kept), road paint from 1.4 to 2.0 cm so it stays on top (`08_streets.py`, then `skin.py streets`). Spots under 1 cm went from about 169,000 of 175,000 decal samples to 484. **Still off after three rounds:** 484 decal samples (mostly the alligator cracks, 1.1 cm by design) and 105 paint samples, where the road mesh between its corners lies up to about 1 cm off the height grid the decals and paint are placed on; a few paint spots lie under the road. Logged, limit not widened. Fixing it means placing decals on the road mesh itself.
    - Back faces: none needed (decals, paint and water are seen from above; window glass is solid).
    - Glow: no emissive maps; whole glass surfaces glow, which is what lit windows and lamp glass should do.
- **Rebuild and install** 16:19, game closed: `08_streets`, `skin.py streets`, `08b_decals`, `12_merge`, `13_layouts`, `14_csp`, then every check: buildings file OK, nothing solid on the road, every tree on the ground, no open high edge; load the same as the installed version (most triangles 2.21 M, campus 1.84 M, west 2.13 M; most meshes 1425). Changed files: `west_lafayette.kn5` and the new `extension/ext_config.ini`. Backup `backup/before_csp_20261215_1619`.
- **First drive by the owner, 15 Dec about 16:25** (free roam, Tatuus FA1, Mid Clear, morning sun, the preset as installed):
    - TESTED (owner): drives like normal; frame rate "right around 60, very playable" at 3440x1440; roads "look very good"; "overall pretty solid".
    - TESTED (CSP log): CSP 0.2.11 found and loaded the track's `ext_config.ini`; Sol's weather style and the `__Sol` filter were active; track lights set; no errors from the track config.
    - Open: "some discoloration on the car" and "some of the windows and doors look a little off". Not yet seen by me (the replay only plays in the game); screenshots asked for.
    - Rain FX: CSP 0.2.11 switches it off itself ("not available yet" in its log), so the puddle and wet-road lines do nothing in this version.
    - Still not tested: night (lamps, lit windows), rain, grass up close, plain AC with CSP off.
- **Changes after the first drive (16:33, installed, game closed):**
    - Windows and doors: the modelled buildings' "glass" material holds whole window pictures from the photos, with frames and some doors (shop fronts, glazed doors), which already look like glass. The strong CSP mirror on top made them look off. Reflection lowered (at most 0.3 instead of 0.75, shine back to the plain-AC value); night glow of those pictures dimmed to about half. In `scripts/14_csp.py`. Backup `backup/before_glass_20261215_1633`.
    - Car colour: screen-space reflections switched off in the preset (`extra_fx.ini`), the likely cause of patchy colour on the car and some frames back; with Rain FX off there is no wet road for them. Backup of the old preset `backup/preset_20261215_1633`.
    - Both UNTESTED until the next drive.
- **Second drive by the owner, 15 Dec about 16:40** (same car and weather), with two screenshots:
    - TESTED (owner): car colour comes from strong reflections on the paint, "growing on me", left as it is. Average frame rate about 10 higher than the first drive, but the 1% lows are lower: "a little less smoothness than before".
    - Windows: only some are off. The photo-traced shop windows (brick building with balconies) look right. The boathouse ground-floor windows look wrong: the white bars and cross bar are almost gone, only bits of the opening light's frame show. The model itself is right (preview render shows every bar, glass sits behind them), so in the game the thin frame pieces (5 cm, about 2 pixels in the building's picture) fade into the dark glass: either the picture's smaller mip levels or CSP's TAA. Not yet known which; a drive past it with CSP off would tell.
    - CSP log: one cache file fails to save at every start ("[KN5MMF_BS] Failed to move updated cache file"); the game runs without a frame cap and without vsync. Possible causes of the uneven frame times; nothing changed yet.
- **Third drive, 15 Dec about 16:55, CSP switched off** (`dwrite.dll` renamed to `dwrite.dll.off` in the game folder, game closed at the time; the owner asked for it):
    - TESTED (owner): plain AC works; boathouse windows "already look better"; "running much smoother too, average 130 frames" (against about 60-70 with CSP). Owner: "I think this is the way to go."
    - So CSP smeared the thin window bars (most likely its TAA) and costs about half the frame rate on this laptop. TAA set off in the preset (`extra_fx.ini`), untested, in case CSP is switched on again.
    - CSP and Sol stay installed but inactive; the track's `extension/ext_config.ini` is ignored without CSP. To switch CSP on again: rename `dwrite.dll.off` back to `dwrite.dll` with the game closed.
- **Not tested in the game:** all of it, including whether CSP loads the track config, the frame rate with CSP and Sol at 3440x1440, plain AC with CSP switched off, and the raised paint and decals.

## Colour-blind options (15 Dec 2026)
For a red-green colour-blind driver; which kind (protan or deutan, full or weak) is not known. Details, settings and switching: [colourblind/README.md](colourblind/README.md).
- Research (sources listed in colourblind/README.md):
    - Correction filters ("daltonization") change the picture so colours that look the same to a colour-blind person get a difference they can see: red-green moves into blue-yellow and brightness. Simulation filters only show normal eyes what she sees and do not help her. Studies of how much daltonization helps are few and mixed (Simon-Liedtke and Farup 2016, a visual-search test), so her own drive decides.
    - Kinds: deutan (weak or no green) is the most common, about 5-6% of men, and much rarer in women. Protan (weak or no red) is about 2%; protans also see reds as darker. The weak forms (protanomaly, deuteranomaly) are more common than the full ones and are helped most by stronger colour; the full forms need the colour turn.
    - Where a filter can run: the game's own post-processing filter (`[COLOR]` block: hue, saturation, brightness, contrast; no lookup table without CSP), the cheapest and the only one switchable by file. Windows 11 colour filters (red-green, green weak or red weak, with intensity and colour-boost sliders on newer builds) run in the GPU's colour hardware with no frame-rate cost according to Microsoft, but are a system setting. CSP has more (colour lookup tables), but costs half the frame rate on this laptop, so it is out. ReShade and other programs: not without the owner's OK.
- Made: four filters `cb1_red_weak` (Red-weak), `cb2_green_weak` (Green-weak), `cb3_both` (Both), `cb4_bold` (Bold). Each is a copy of `__Sol.ini` with only `[COLOR]` changed, made by `scripts/cb_switch.py install` from `colourblind/options.ini`. The Sol filter itself is not copied into git.
- Settings chosen with a model (`scripts/cb_model.py`): the game's colour maths as usual shader maths (a GUESS), colour blindness simulated with Machado, Oliveira and Fernandes (2009), CIELAB differences for 12 colour pairs taken from the build scripts and track renders. A grid search gave a colour turn of about -30 for protan and -45 to -50 for deutan; turning the other way helps protan eyes far less.
- Model results (colour difference, under about 10 is hard to tell apart): grass / red kerb blocks, protan full 3 -> 47 to 75; grass / brick, deutan full 3 -> 25 to 36; red / green signal, deutan full 39 -> 61 to 100. Yellow / white paint stays above 45 for all options. Full table: `cb_model.py table`.
- Picture sheets (`scripts/cb_sheet.py`, in `colourblind/sheets/`, not in git): signals and kerbs, brick and grass, and one game screenshot; each option for normal eyes, protan and deutan, full and weak, plus colour swatches.
- Switching (`scripts/cb_switch.py on N | next | off | status`) refuses while `acs.exe` runs and backs up video.ini first. TESTED here: install; on 1, next through to off; on 3, next, next; video.ini afterwards byte-identical to the backup; option files identical to `__Sol.ini` except the changed lines; a wrong number changes nothing.
- NOT TESTED in the game: whether the game reads HUE in degrees and with this sign (first check: brick pinker, grass yellower; else flip the signs), how each option looks and helps her, the frame rate with an option on. Windows colour filters: not set up, not tested.
- Left as it is: the filter is `__Sol` (off), as before.

## Next
Nothing after batch 8 until the owner says so. Ideas that wait for a yes:
- South campus, still outside the map: Discovery Park south of State Street (Birck, Bindley, Mann, Jischke Hall), food and animal science (Nelson, Creighton, Lyles-Porter), the vet school. About 40 university buildings within 450 m of the border.
- Grant St and Northwestern north to Cherry Lane.
- Campus buildings no street photo shows are a local-style guess; more houses along the main roads where photos exist.
- One-way time trials between the boathouse and the two houses.

## Decisions
- 15 Dec about 17:00, from the owner: keep the setup of the third drive ("whatever this is right now"): plain AC with CSP switched off (`dwrite.dll.off`), the game's `__Sol` post-processing filter still selected, about 130 fps. CSP, Sol and the track's CSP config stay installed but inactive, for a later try.
- 14 Dec 12:15: distance limits (`scripts/lod.py`, used by `12_merge.py`), because the batches since the last frame rate reading (250-300 fps, 13 Dec evening) draw much more. Checked against the game's own tracks with `data/stock.py`: nearly all their meshes have a far limit, measured from the mesh's own centre. Buildings: full detail within 450 m, then one simplified mesh per 200 m block with average colours. Curbs, road paint, signs, poles and rails stop at 500 m, lamps and signals at 700 m, sidewalks at 750 m, far trees are joined in 400 m blocks. All distances are to the nearest part, so nothing changes closer than that.
- 14 Dec 09:25, from the user: the 1.5 GB size is not a real limit; a bigger track is fine, quality comes first. So no smaller textures. Own working ceiling: about 3 GB of textures, because the graphics card has 6 GB and the game, cars and screen need the rest.
- Blender 5.3 is installed (since 00:55). It is run scripted in the background (`blender -b -P script.py`), mainly to bake light and shade and to model trees, props and buildings; the Python tools still write the game files.

## Problems
- 14 Dec 12:55: **floating trees in the installed version.** Since batch 5 (09:32) about 640 tree spots outside the east border, toward and beyond River Road, float 23-44 m above the ground. Cause: the tree script looked up ground heights with the old map width (1410 m) after the map had grown. I had not noticed it on the pictures. Fixed for batch 8, and every build is now checked for it.
- 14 Dec 12:42: the full check of the first batch 8 build found steps of 8 to 17 cm on Stadium Avenue and at the roundabout, caused by the building site in the 2018 scan. A car would have jumped there. Not installed; see In progress.
- 14 Dec 12:09: painting batch 8 stopped three times with missing textures. Cause: when the map grew west every square got a new number, and the stored pictures were renamed but still had the old name inside. Fixed in `skin.py` (the name now always comes from the square asked for) and everything repainted. The file check stopped it, so nothing wrong was installed. The paint step now prints the real error instead of only "trying again".
- 14 Dec 10:45: two open high edges by Ross-Ade Stadium (5.3 m and 3.1 m drop) were installed with batches 5, 6 and 7, from 09:32 to 10:49, because I read only the end of the drop list. Not reachable from the street, but a car crossing the grass from the stadium side could have reached them. Fixed in 7b; `data/batch.sh` now refuses to install when the drop check finds one.
- 14 Dec 04:15: Windows restarted for an update in the middle of a build. It also ended the session, so the planned 04:37 continuation could not run. Nothing installed was affected; work went on at 08:35 from the saved scripts.

## Installed versions
| When | What | Size | Backup of the version before |
|---|---|---|---|
| 17 Dec 01:42 | lap only: River Road medians gone, State Street curbs gone, JL Records kerb at the wall | 1978 MB | backup/track_before_lapcut_20261217 |
| 17 Dec 12:30 | lap only: turn 6 exit kerb gone, paved to the wall | 1982 MB | backup/track_before_turn6_20261217 |
| 17 Dec 00:26 | smoother lap road (road heights on the lap only) | 1958 MB | backup/track_before_lapsmooth_20261217 |
| 16 Dec 21:20 | racing kerbs at the lap's corners | 1958 MB | backup/track_before_kerbs_20261216 |
| 15 Dec 19:56 | batch 17: Lilly Hall and the Mathematical Sciences Building | 1957 MB | backup/before_batch17_20261215 |
| 15 Dec 18:39 | Robinson Street: 20 house models from the second computer | 1933 MB | backup/track_before_robinson_20261215 |
| 15 Dec 16:19 | CSP extras: track config, decals and paint raised (CSP 0.2.11 and Sol 2.2.9 installed in the game) | 1874 MB | backup/before_csp_20261215_1619 |
| 15 Dec 17:22 | Colour-blind filters cb1 to cb4 added to the game's ppfilters folder (new files); video.ini left at __Sol | - | backup/colourblind_before_20261215 |
| 15 Dec 14:49 | Phi Delta Theta fixed (buildings.kn5 only) | 1874 MB | backup/before_pdt_fix_20261215_1449 |
| 15 Dec 14:31 | batch 16: three Greek houses, torn-down house taken out | 1874 MB | backup/before_batch16_20261215_1431 |
| 15 Dec 12:04 | batch 15: three Greek houses and three academic halls | 1865 MB | backup/before_batch15_20261215_1204 |
| 15 Dec 10:24 | batch 14: last Dehart Street buildings and Wang Hall | 1851 MB | backup/before_batch14_20261215_1024 |
| 15 Dec 09:37 | batch 13: ten more Dehart Street houses (level B models) | 1845 MB | backup/before_batch13_20261215_0937 |
| 15 Dec 08:35 | batch 12: ten more Dehart Street houses (level B models) | 1838 MB | backup/before_batch12_20261215_0833 |
| 15 Dec 04:46 | batch 11: ten Dehart Street houses (level B models) | 1830 MB | backup/before_batch11_20261215_0446 |
| 14 Dec 17:18 | batch 8: campus west, real corners and curbs, parking lanes | 1684 MB | backup/track_before_west |
| 14 Dec 18:21 | three real building models in their own file | 1699 MB | backup/track_before_buildings1 |
| 14 Dec 10:49 | batch 7b: wall and railing on two open edges by Ross-Ade Stadium | 1296 MB | backup/track_before_campus4 |
| 14 Dec 10:31 | batch 7: Wang and Rawls Halls, planted medians, weathered paving | 1295 MB | backup/track_before_campus3 |
| 14 Dec 10:05 | batch 6: campus building fronts from street photos, gables, awnings, iron fence | 1294 MB | backup/track_before_campus2 |
| 14 Dec 09:32 | batch 5: Purdue campus, house colours, lighter asphalt | 1293 MB | backup/track_before_campus |
| 14 Dec 02:46 | batch 4: ramp rails, pit filled, concrete streets | 795 MB | backup/track_before_rails |
| 14 Dec 02:12 | batch 3: stores and tall buildings | 780 MB | backup/track_before_stores |
| 14 Dec 01:50 | batch 2: trees, house materials, windows | 752 MB | backup/track_before_skin2 |
| 14 Dec 01:25 | batch 1: ground, streets, ramp, road wear | 621 MB | backup/track_before_skin1 |
| 14 Dec 00:58 | walled lap | 304 MB | backup/track_before_walls |
| 13 Dec | divider between the two directions | 298 MB | backup/track_before_divider |
