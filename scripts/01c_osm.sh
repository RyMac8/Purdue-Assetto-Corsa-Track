#!/bin/bash
# Street map data from OpenStreetMap (ODbL)
cd "$(dirname "$0")/.."; mkdir -p data/osm
cat > data/osm/area.overpassql <<'Q'
[out:json][timeout:120][bbox:40.408,-86.935,40.442,-86.880];
(way["highway"];way["building"];relation["building"];way["waterway"];nwr["natural"="water"];way["railway"];nwr["leisure"];nwr["name"~"boathouse|boat house|rowing|crew",i];node["highway"];);
out body geom;

Q
curl -fsS -A "ac-track-builder/0.1" --data-urlencode data@data/osm/area.overpassql https://overpass-api.de/api/interpreter -o data/osm/area.json
