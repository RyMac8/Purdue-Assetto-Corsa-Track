# West Lafayette for Assetto Corsa

A to-scale, drivable piece of West Lafayette, Indiana, for the original Assetto Corsa (2014), built entirely by scripts from open map data.
It runs from the Purdue crew boathouse on the Wabash River, through downtown, to the neighbourhoods up the hill. No Custom Shaders Patch is needed.

## What is in it
- about 4.2 square kilometres of real streets, including most of the Purdue campus, with heights from an airborne laser survey
- curbs measured street by street, lane markings, sidewalks, parking lots, three roundabouts
- about 1,740 buildings at their real size; shops, landmarks and more than 130 campus buildings are modelled more closely
- trees at their surveyed places, stop lights and traffic signs at their mapped places, the Wabash River
- buildings, tree trunks and poles are solid; thin sign posts are not

## Building it
Windows, Python 3.13, about 10 GB of free disk space.

1. `pip install -r requirements.txt`
2. `bash scripts/01_download.sh`, `python scripts/01b_ortho.py` and `bash scripts/01c_osm.sh` get the laser scan, aerial photo and street map.
3. Signs come from [Mapillary](https://www.mapillary.com). You need your own free access token; `scripts/06_mapillary.py` explains where it looks for it. Never commit the token.
4. `V=python bash scripts/build_all.sh first` makes the track in `build/final/west_lafayette`. Later runs can leave out `first`.
5. `V=python bash scripts/check_all.sh` runs the checks.
6. Copy `build/final/west_lafayette` into `assettocorsa/content/tracks`.

## Data and credits
| What | Source | Age | Licence |
|---|---|---|---|
| Streets, building outlines, river | [OpenStreetMap](https://www.openstreetmap.org/copyright) contributors | 2026 extract | ODbL 1.0 |
| Ground heights, trees, roof shapes | USGS 3DEP laser survey | 2018 | public domain |
| Ground colours, curb positions | State of Indiana aerial photo | 2023 | CC0 |
| Traffic sign and signal positions; building fronts compared by eye, no photo is included | [Mapillary](https://www.mapillary.com) | 2015 to 2025, mostly 2020 and 2021 | CC BY-SA 4.0 |

Surface textures start from CC0 materials by [ambientCG](https://ambientcg.com), listed in `TEXTURES.md`; everything else, including all 3D shapes, is made by the scripts. Google Maps was looked at by eye to see which shops stand where; none of its pictures or data are in this project.
Shop names belong to their owners and appear only as part of the street scene. This is an unofficial fan project, not connected to them, to Purdue University or to Kunos Simulazioni.

## Known limits
- Buildings newer than the 2018 scan are placed by eye.
- The order of shops in the Wabash Landing strip is approximate.
