# CSP driving test for West Lafayette

## Drive of 28 Dec (owner): bigger free roam map (expand_9) + CSP "Balanced"
- Across campus and the back roads: about 120 to 165 fps. Screen not named, taken as the laptop screen at 1920x1080. First measured frame rate on the new roads.
- Not tested yet: 3440x1440 (2.4 times the pixels), evening, 17:00 low sun.

## Drive of 27 Dec (owner): new roads + CSP "Best looking"
- Lap layout, one car, morning (10:00), mid clear, laptop screen at 1920x1080: "looks pretty good", lowest single frame 75 fps. Road steady, no flicker seen (owner). CSP log: the track config loaded, no error about the track in it.
- Not tested yet: 3440x1440 (2.4 times the pixels), free roam, evening, 17:00 low sun.

---
## New road surfaces of 22 Dec (about 10 minutes, plain Assetto Corsa, CSP off)

Nothing here has been driven. It was looked at in a preview that is not the game, and checked by scripts. Road shape, bumps and grip are the same as before.

**Lap layout, 13:00, clear, 2 laps**
1. Start straight to turn 2: do the road surface, cracks and tar seams look real at speed and when stopped?
2. Braking for the corners: rubber and skid marks. Too strong, too weak, or right?
3. Any crack, stain, patch or skid mark that flickers, floats, or appears suddenly in front of you (they are drawn up to 170 m away).
4. Frame rate: the lowest number you see on the start straight and on State Street.

**Free roam, 13:00, clear, 5 minutes**
5. There must be no racing rubber and no skid marks from the lap here.
6. Side streets: does the colour change from street to street look natural, or is a change too sudden at a junction?
7. One parking lot, one alley, one river bridge: oil spots, faded lines, joints.

**Once at 17:00:** low sun on the road. It must not shine like it is wet.

If something looks off, press F8 and say where it was.

---
## Night build of 22 Dec: drive this first (about 15 minutes)

Nothing of this build has been driven. It was looked at in a preview that is not the game, and checked by scripts.

**A. Plain Assetto Corsa, as you drive now (CSP off), lap layout, 13:00, clear, 2 laps**
1. Robinson Street, before the turn onto DeHart: small houses on both sides. Look for walls that flicker, holes, or a house that jumps to another shape as you come closer.
2. DeHart and Vine: the same, plus the brick and siding up close. Too shiny, too dark in the shade, or right?
3. The bridges by the river: lane lines should now run on over the start and end of each bridge. No line may float or flicker.
4. River Road and State Street: shop fronts, hotel and flats. Window glass now shows a little sky. Too much, or fine?
5. Everywhere: lawns and leaves are darker and less neon than before. Better?
6. Frame rate: the lowest number you see on Vine and on State Street (it was about 130 fps on average).

**B. The same lap at 17:00 (low sun), 1 lap**
- Bricks and asphalt must stay matt. Shade sides of houses should be readable, not black.

**C. CSP presets (`csp/PRESETS.md` says how to switch and go back). Try them in this order**
1. **Balanced**, 13:00, clear, 1 lap: is it over 60 fps, does grass stay off the road, is the car paint clean?
2. Balanced, latest evening time the launcher allows: are some windows lit and others dark, do street lamps light the road?
3. **Performance** if Balanced drops below 60. **Best looking** only for replays and photos.
4. Go back with the word `Back`.

Wet roads cannot show: CSP 0.2.11 switches Rain FX off itself.
If something looks off, press F8 and say where it was.

---
Older notes:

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
