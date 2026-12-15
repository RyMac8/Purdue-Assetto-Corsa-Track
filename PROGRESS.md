# Progress log

Read this first after any interruption, then carry on with "Next". No home addresses, names, emails or tokens in this file (it is in the public repository).

## Standing rules (from the owner, 14 Dec 2026)
- **NEWEST, 14 Dec about 12:05, from the owner: when the section in progress (batch 8, campus west) is done, STOP. Do not go on to step 5, the next nearby side roads; that waits until they say so.** This also covers any other new area, such as south campus. Goes before everything below. The owner also asked (12:08): **send a push notification when it is done; they will then test it in the game.**
- Work alone overnight, no questions: choose, write it down, move on. Blocked items are logged and skipped.
- Goal: make the track look REAL, mostly for free roam. Campus is approved now.
- Small batches: build, test, look at driver's-eye pictures, back up the installed version, install. Never install while `acs.exe` runs. A failed batch leaves the last good version in place.
- To scale, real AC physics, no Custom Shaders Patch. 60 fps minimum on an RTX 3050 6 GB laptop (250-300 before this work). The 1.5 GB limit was lifted by the owner on 14 Dec (see Decisions).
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
 Waiting for the owner to drive past the three modelled buildings; no more buildings before the OK. Batch 8 was the last area for now (owner, 14 Dec 12:05). The owner drove it in the game on 14 Dec: "it looks amazing and works great". Average frame rate 150-180 at 3440x1440 (owner's reading, batch 8, RTX 3050 6 GB laptop). The earlier 250-300 was at 1080p or 720p, so the two are not comparable; the lowest frame rate is not known. The stuck car after a crash was not mentioned. Next area only when the owner says so.

## Next
Nothing after batch 8 until the owner says so. Ideas that wait for a yes:
- South campus, still outside the map: Discovery Park south of State Street (Birck, Bindley, Mann, Jischke Hall), food and animal science (Nelson, Creighton, Lyles-Porter), the vet school. About 40 university buildings within 450 m of the border.
- Grant St and Northwestern north to Cherry Lane.
- Campus buildings no street photo shows are a local-style guess; more houses along the main roads where photos exist.
- One-way time trials between the boathouse and the two houses.

## Decisions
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
