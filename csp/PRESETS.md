# Three CSP presets for West Lafayette

For Custom Shaders Patch v0.2.11 with Sol 2.2.9, an RTX 3050 6 GB laptop and 3440x1440. **Nothing here is switched on, and nothing has been tested in the game.**
Every option name was checked against CSP's own settings files (`scripts/05r_csp_names.py`). The switch was tested on made-up folders, there and back.

Known from the drives on 15 Dec: plain Assetto Corsa ran at about 130 fps, CSP with an earlier preset at about 60 to 70. So expect every preset to be slower than plain AC.

| Setting | Performance | Balanced | Best looking |
|---|---|---|---|
| Extra FX (second drawing pass) | off | off | on, with soft shading in corners (ASSAO, medium) |
| 3D grass on lawns | off | on, low | on, high, with shadows |
| Cars that cast light | 2 | 4 | 10 |
| Lamp light on trees | no | yes | yes |
| Lamp light in mirror and reflections | no | no | yes |
| Reflection picture | 512 | 512 | 1024 |
| Extra reflections fixed to places on the track | off | on, still | on, still |
| Shadow distance | 100 m | 150 m | 250 m |
| Finer clouds | no | no | yes |
| Sky in reflections | updated less often | updated less often | every time |

The same in all three: Sol weather, no motion blur, no TAA (it smeared thin window bars on 15 Dec), no screen-space reflections (patchy car paint on 15 Dec).
My guess, not measured: Performance and Balanced stay over 60 fps, Best looking may drop below and is meant for replays and photos.

## Switch (game closed)

From the project folder:

    powershell -ExecutionPolicy Bypass -File csp\switch.ps1 Balanced

Other words in place of `Balanced`: `Performance`, `Best`, `Status` (only shows what is on) and `Back`.

## Go back

    powershell -ExecutionPolicy Bypass -File csp\switch.ps1 Back

The first switch keeps a copy of your six settings files and remembers whether CSP was on. `Back` puts exactly that back: today that means CSP off and plain Assetto Corsa.
The script touches only `Documents/Assetto Corsa/cfg/extension` (six files) and the name of `dwrite.dll` in the game folder. It refuses to run while the game is open. Video settings and the filter are left alone.

## Wet roads

The track's config has them ready (puddles, soaked lawns, wet paint), but CSP v0.2.11 switches Rain FX off itself. They will only show in a CSP version that includes Rain FX.
