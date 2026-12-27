# Tracing: from pictures to metres

Contents: what to trust · Mapillary · Street View · marking points · solving · reading · when it does not fit

Local metres: x east, y north. Height = metres above the building's reference ground (`facts.json`, `ground.reference`).

## What to trust

| Question | Best source | Typical error |
|---|---|---|
| where a roof edge or ridge is | 2018 laser scan (`edges_scan.py`, `roof_fit.py`) | 0.1 to 0.3 m |
| height | laser scan; trees overhanging a roof read too high | 0.1 m |
| where a wall stands | trace, tied to the scan's roof edges | 0.1 to 0.3 m |
| map outline | often drawn by a computer from aerial pictures (`facts.py` says when) | up to 1 m |
| aerial photo 2023 | ground lines, sidewalks, low things. Roofs lean away from the photo's centre | 0.3 m at ground level |
| windows, doors, trim, colour, tenant | Mapillary, Street View | 0.05 to 0.2 m once solved |

Sidewalk edges are visible both in the aerial photo and from the street: a free check of the position at ground level.

Newer than the 2018 scan: the height must be traced too. `rank.py` marks these `newer_than_scan`; their heights in the current generator are estimates. Use two views far apart, and mark roof edge and ground point of the same corner. Count floors as a cross-check (about 3 to 3.6 m each).

## Mapillary first

`photos.py <id> all` lists per side the photos that look at it, best first. `--get 2` downloads them with the project's token script and logs id, author and year. Their compass can be 5° off and phones vary in zoom, so they need at least 6 marked points.

## Street View, for missing sides and newer looks

Use the built-in browser. On screen only, one building at a time, pictures to a temporary folder.

1. Nearest spot: `https://www.google.com/maps/@?api=1&map_action=pano&viewpoint=LAT,LON&heading=H&pitch=0&fov=60`. Decline cookies that are not needed.
2. Exact view, once the pano id is known from the address: `https://www.google.com/maps/@LAT,LON,3a,FOVy,HEADINGh,TILTt/data=!3m6!1e1!3m4!1sPANOID!2e0!7i16384!8i8192`. Visitors' panoramas: `!2e10!7i4096!8i2048`. Tilt 90 is level; FOV is the vertical angle.
3. Window 1600 × 1000. Wait 8 to 10 s, take a screenshot, drag 2 pixels at the bottom edge, wait 7 s, take it again. The first one is often blurred, the second is sharp and shows the capture date. A drag during loading fails: wait longer.
4. Read `location.href` up to `/data`: position, heading, tilt and zoom for `trace.json`.
5. `views.sh <temporary folder> 4` copies the screenshots to a short path.

Take each side from two spots when trees, cars or poles hide parts. Views from the same day along the same street fit together best. The address is often written on screen: such pictures never go into the project or a report that leaves this computer.

## Marking points

`enlarge.py <picture> <out> x0 y0 x1 y1 [factor]` shows the pixels with a ruler. Read to about 1 pixel.

- Mark corners: wall meets ground, wall meets eave, ridge ends, window corners, chimney edges. 8 or more per view, spread over the whole picture, not all on one wall.
- Mark the same corner in every view that shows it. This is what fixes the cameras.
- Do not mark the end of an eave behind a tree: it is easy to mark the trunk. That happened in the pilot and pushed a house 1 m north and made it 10% too small.
- Only one clear direction? Give `null` for the other.
- An edge to measure is covered in one photo (branch, sign, pole)? Add a fifth entry to that reading with the covered sides, letters `l r b t`: `[x0, y0, x1, y1, "l"]`. The edge then comes from the photo that shows it, and the count of covered edges is printed. Only for edges that really cannot be seen, never to get rid of a disagreement.
- Hill houses seen from below: the photos hardly fix the height. Give eave corners the height of the roof plane in the scan, with a small tolerance, or every height can slide by half a metre while the photos still fit.
- The same shift between two photos on every reading of a bay or recess means its depth is wrong. Try depths until the shift is gone.

## Solving

`trace.json`, see the head of `trace.py` for every key.

- **Tie it to the scan.** Give roof edges and ridges the scan's coordinates with a small allowance (`"s": [.15, .2, .1]`). Without this nothing fixes the scale, and everything can shrink or drift together with a small pixel error.
- `lines` for corners above each other, `level` for equal heights.
- `azimuth` + `square` for houses with right angles.
- `loose: .5` for several Google views of the same day, `loose: 4` for visitors' panoramas, `pin` only for a camera already solved.
- Google cameras are 0.5 to 1 m off and their tilt up to 1°. Let them move.

`trace.py solve <id>`: good is a median under 2 pixels and no point above 6. One bad point: look at it again before you remove it. Never remove points only to make the number smaller.

## Reading

`walls` and `read` in the same file, then `trace.py read <id>`: every window, door and sign in metres along the wall and height, and how well two views agree. Agreement within 0.3 m is the limit, 0.1 m is usual.

Then check a size that is known from elsewhere: ridge height from the scan, a door of about 2.03 m, brick courses of 6.8 cm (US modular, 3 in 20.3 cm), wall length from the outline.

## When it does not fit

- Everything shifted the same way: the camera prior won. Anchor more roof points.
- One wall fits, the other does not: the corner between them is marked on different things.
- Model is right at the bottom and wrong at the top: tilt. Mark more high points.
- Wall stands 0.3 to 0.8 m inside the map outline: the outline was drawn around the roof. Compare with `edges_scan.py`, then trust scan and trace, and write it into the facts.
