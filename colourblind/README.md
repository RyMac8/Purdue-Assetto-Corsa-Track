# Colour-blind options

Four post-processing filters that help a red-green colour-blind driver tell apart what matters on this track: red brick against grass and trees, red kerb blocks and chevrons against grass, red, amber and green signals, stop signs, and yellow against white paint. No filter can give back real colour. These move the red-green difference into a blue-yellow and brightness difference, which protan and deutan eyes can still see.

The default stays as it is: plain AC, CSP off, filter `__Sol`.

| # | Name | For | Settings (`[COLOR]`) |
|---|---|---|---|
| 0 | Off | the default | `__Sol` as it is: HUE 0, SATURATION 0.98 |
| 1 | Red-weak | protan (weak or no red) | HUE -30, SATURATION 1.35, BRIGHTNESS 1.05 |
| 2 | Green-weak | deutan (weak or no green), the most common kind | HUE -45, SATURATION 1.35 |
| 3 | Both | either kind, when it is not known which | HUE -38, SATURATION 1.30 |
| 4 | Bold | either kind, stronger | HUE -40, SATURATION 1.60, CONTRAST 1.15 |

## How they work

- Each option is a copy of `__Sol.ini` in the game's `system/cfg/ppfilters` folder, named `cb1_red_weak` to `cb4_bold`. Only the `[COLOR]` block differs. The settings come from [options.ini](options.ini).
- HUE turns every colour around grey: red toward rose, green toward yellow. Under the filter, red things get some blue that protan and deutan eyes can see, and green things lose it. SATURATION makes the remaining difference bigger, which helps the weak forms most. CONTRAST also adds brightness differences.
- For normal eyes the picture looks odd: pink brick, orange-yellow trees, a turquoise sky. That is expected.
- Frame rate: the game already runs this colour step on every frame with `__Sol`, so the options should cost nothing extra. This has not been measured in the game yet.

## Switching

With the game closed, from the project folder:

```
python scripts/cb_switch.py on 2      # option 2 on
python scripts/cb_switch.py next      # next option; after 4 back to off
python scripts/cb_switch.py off       # back to __Sol
python scripts/cb_switch.py status    # which one is on
python scripts/cb_switch.py install   # (re)make the four filters after a change to options.ini or __Sol.ini
```

The script refuses to change anything while `acs.exe` runs. It backs up `video.ini` (and any filter it replaces) to `backup/colourblind/`, then changes the single line `FILTER=` under `[POST_PROCESS]` in `Documents/Assetto Corsa/cfg/video.ini`.

By hand, without the script: in the game's launcher, Options > Video > Post-processing, set the filter to `cb1_red_weak`, `cb2_green_weak`, `cb3_both`, `cb4_bold`, or back to `__Sol`.

## Checking them: picture sheets

`scripts/cb_sheet.py <out folder> <pictures>` makes a sheet per picture. Rows are the options; columns show normal eyes, protan full, deutan full, protan weak and deutan weak. `scripts/cb_model.py table` prints the colour differences for the key pairs. All of it is a model:
- The filter maths is a guess at what the game does (see below).
- The colour blindness is simulated with Machado, Oliveira and Fernandes (2009) at severity 1.0 (full) and 0.6 (weak).

The sheets are in `colourblind/sheets/` (not in git).

## Not known, not tested

- **The unit and the sign of HUE.** Every filter that ships with the game uses HUE=0, so degrees, and minus meaning red toward rose, are guesses. First check in the game, by someone with normal colour vision: with any option on, red brick must look pinker and grass yellower. If brick looks orange and grass bluish instead, the sign is the other way round: flip the signs in `options.ini`, then run `install`. If nothing changes at all, the unit is different.
- Which option works for her: only a drive can tell.
- The frame rate with an option on.
- Windows 11 colour filters are another route. They are set in Settings > Accessibility > Color filters, with red-green filters for green-weak and red-weak eyes, and turned on or off with Windows + Ctrl + C once the shortcut is enabled. They are Microsoft's own correction filters and work on the whole screen. Microsoft says they cost no frame rate on most GPUs. They are not set up or tested here: it is a system setting for the owner to change.

## Sources

- Machado, Oliveira, Fernandes (2009), "A Physiologically-based Model for Simulation of Color Vision Deficiency", IEEE TVCG 15(6). The matrices come from https://www.inf.ufrgs.br/~oliveira/pubs_files/CVD_Simulation/CVD_Simulation.html
- Simon-Liedtke, Farup (2016), "Evaluating color vision deficiency daltonization methods using a behavioral visual-search method", J. Vis. Commun. Image Represent. https://ntnuopen.ntnu.no/ntnu-xmlui/handle/11250/2461824
- How common each kind is: https://mun.ca/biology/scarr/Colour_deficiency_test.html and https://en.wikipedia.org/wiki/Congenital_red%E2%80%93green_color_blindness
- Windows colour filters: https://support.microsoft.com/en-US/accessibility/windows/use-color-filters-in-windows and https://devblogs.microsoft.com/directx/enhanced-color-filter-controls-for-windows-11/
