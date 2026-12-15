# CSP preset for the West Lafayette track

Aim: 60 fps on an RTX 3050 6 GB laptop at 3440x1440. Copy these files into `Documents/Assetto Corsa/cfg/extension/`.
Each file only lists the settings it changes; everything else stays at the CSP v0.2.11 default.
All settings are **untested in the game** until the owner drives with them.
Also in `cfg/video.ini`: cubemap updates one face per frame (`[CUBEMAP] FACES_PER_FRAME=1`), which CSP turns into a full update with reprojection.
Also in `cfg/video.ini`: post-processing filter `__Sol` (`[POST_PROCESS] FILTER=__Sol`), Sol's neutral filter, as its install guide asks.

## Sol 2.2.9
Installed 15 Dec from the archive the owner downloaded from Sol's official page (overtake.gg). Copied by hand into the game folder as the guide says: `content/weather`, `extension/weather/sol`, `extension/weather-controllers/sol*`, `system/cfg/ppfilters`. Sol added files only; nothing of the game's was overwritten. The list of every installed file is kept with the backup, so Sol can be taken out again without its uninstall script.
Left out: Sol's four in-game apps (Sol Config, Sol Planner, Sol Weather, Sol Custom Weather) and their icons. Sol's weather works without them; they are only needed for changing weather plans and for tuning Sol by hand.
Not used: Sol's tip of two reflection faces per frame (one is kept, for the frame rate).

Screen-space reflections are off since the first drive (15 Dec): patchy colour on the car, and no wet roads without Rain FX (CSP 0.2.11 has it switched off).
If the frame rate is too low, turn off in this order: Extra FX (`extra_fx.ini` ENABLED=0), Grass FX quality 0, shadow distance 100.
