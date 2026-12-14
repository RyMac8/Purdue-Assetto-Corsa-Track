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

## In progress
- Order of work item 1

## Next
- Order of work item 2

## Decisions
- Blender 5.3 is installed (since 00:55). It is run scripted in the background (`blender -b -P script.py`), mainly to bake light and shade and to model trees, props and buildings; the Python tools still write the game files.

## Problems
- none yet

## Installed versions
| When | What | Size | Backup of the version before |
|---|---|---|---|
| 13 Dec | divider between the two directions | 298 MB | backup/track_before_divider |
| 14 Dec 00:58 | walled lap | 304 MB | backup/track_before_walls |
