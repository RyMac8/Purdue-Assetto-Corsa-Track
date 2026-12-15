# CSP driving test for West Lafayette

Nothing in this list has been tested in the game yet. Everything here was only checked by scripts (file syntax against the names CSP v0.2.11 knows, mesh checks). Please drive and note what you see; one line per item is enough.

Written for the normal game launcher (Content Manager is not installed). Time of day and weather are set in the launcher when you set up the session. Whether CSP loaded the track config is read from `Documents/Assetto Corsa/logs/custom_shaders_patch.log` after a drive (I can do that).
For anything that looks off, press F8 in the game for a screenshot (saved in `Documents/Assetto Corsa/screens`) and say where it was.

## First drive, 15 Dec (owner)
- Drives like normal, about 60 fps at 3440x1440, roads look very good. Morning, Mid Clear.
- Open: some discoloration on the car; some windows and doors look a little off. Screenshots wanted.
- Changed since (16:33): window reflection much weaker and night glow dimmer; screen-space reflections off. Next drive: are the windows, doors and car colour right now, and is the frame rate the same or better?

## Second drive, 15 Dec (owner)
- Car: strong reflections on the paint, owner is fine with it. Frame rate: average about 10 higher, 1% lows lower, a bit less smooth.
- Windows: shop windows of the brick building with balconies look right; the boathouse ground-floor windows lose their white bars (the model has them). Next: the same spot with CSP off, to see whether CSP's TAA or the building's picture is the cause.
- Rain FX is switched off by CSP 0.2.11 itself, so section 5's puddles and wet roads will not show.

## 1. Plain AC still works (CSP off)
- With the game closed, CSP is switched off by renaming `dwrite.dll` in the game folder to `dwrite.dll.off` (I can do it). Drive a minute: the track must look and drive as before. Then rename it back.

## 1b. Sol is active
- Seen in the log on the first drive: Sol's weather style and the `__Sol` filter were active.
- The launcher's weather list should also show Sol's weathers (sol_01_clear … sol_36_heavy_rain).

## 2. Frame rate (the 60 fps goal)
| When | Weather | Where | Look for |
|---|---|---|---|
| 13:00 | Clear | lap start, then campus (Northwestern by the skybridges, Stadium Ave) | fps never under 60 |
| 21:00 | Clear | the same | fps under night lights (719 lamp lights) |
| 13:00 | Heavy rain | the same | fps with rain and wet roads |
If it is under 60: in `Documents/Assetto Corsa/cfg/extension/`, first `extra_fx.ini` ENABLED=0, then `grass_fx.ini` QUALITY=0, then `smart_shadows.ini` distance 100. Tell me which step fixed it.

## 3. Day, clear, 10:00 and 17:00 (low sun)
- Window glass on the modelled buildings: reflects the sky, not black, not mirror-bright, not flickering as you drive past.
- Brick and stone walls: matte, no plastic shine in low sun.
- Grass: tufts on lawns and verges only. **None on the road, kerbs, sidewalks, parking lots, gravel or painted lines.** Note any spot where grass grows through paving.
- Trees: shading under and inside the crowns looks soft, not black.
- Road paint and the worn patches (cracks, tar seals, skid marks, manholes, drains): no flicker or striping when seen 50–170 m ahead. Note street and direction if you see any.

## 4. Night, clear, 21:00–23:00 (the normal launcher's time slider may not go this late; if not, this waits for Content Manager)
- Street lamps: each lamp head glows and puts a warm pool of light on the road under it. Pools not too bright, not missing on long stretches.
- Modelled buildings: windows lit warm (all windows light the same; that is expected).
- Traffic signals are NOT lit (planned, see "not done").
- Lights turn on around sunset, not at midday.

## 5. Rain: light rain then heavy rain, 13:00
- Asphalt darkens and gets a wet sheen; puddles form in dips and at kerbs, not on the sidewalks or lawns.
- Painted lines look wet but not like puddles.
- Lawns get darker (soaked).
- Grip: CSP's rain also changes grip, so drive the lap carefully.

## 6. Dusk and rain at night, 20:30, light rain
- Lamp pools reflect on the wet road.

## Not tested in the game (all of it)
- Every line in `extension/ext_config.ini` and every file in `csp/preset_rtx3050_3440x1440/`.
- That CSP loads the track config at all, and that the key names act the way CSP's own files describe.
- The frame rate with CSP at 3440x1440.
- Sol 2.2.9 as the weather style, with the `__Sol` filter, and how it looks on this track.
- Traffic signal lights: not done (needs a timed light script).

## Third drive, 15 Dec (owner, CSP off)
- Plain AC: boathouse windows look better, much smoother, average about 130 fps. Owner prefers this for now.
- CSP is off (`dwrite.dll.off`); TAA is set off in the preset for any later try with CSP.
