# CSP driving test for West Lafayette

Nothing in this list has been tested in the game yet. Everything here was only checked by scripts (file syntax against the names CSP v0.2.11 knows, mesh checks). Please drive and note what you see; one line per item is enough.

Set up once: Content Manager → Settings → Custom Shaders Patch should show v0.2.11 and the track should list `extension/ext_config.ini` as loaded (CSP's "Track config" section). Turn the in-game FPS counter on (Ctrl+F in the app bar, or CM's FPS app).

## 1. Plain AC still works (CSP off)
- CM → Custom Shaders Patch → untick "Active", start a free-roam session, drive a minute. The track must look and drive as before.
- Then tick "Active" again.

## 1b. Sol is active
- CM → Settings → Custom Shaders Patch → Weather FX: "Weather style" should read Sol. In CM's weather list the Sol weathers (Clear (Sol), Rain (Sol) …) should show.
- In game: sky and clouds look different from before; night is dark with stars.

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

## 4. Night, clear, 21:00–23:00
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
