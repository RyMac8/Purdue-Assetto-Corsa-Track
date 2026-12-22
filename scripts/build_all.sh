# Builds the track. Usage: V=<python> bash scripts/build_all.sh [first]
#   first: start from the raw downloads (ground heights, curbs, paved map, trees); without it the measured files already in data/ are used
set -e -o pipefail
run(){ for s in "$@"; do echo "== $s $(date +%T)"; "$V" -u scripts/$s.py; done; }
if [ "$1" = first ]; then run 02_terrain 02b_pits 03_widths 03a_intensity 03b_curbs 03c_edges 07_canopy pave; fi
run 04_build lapsmooth 08_streets 09_houses 10_trees 11_props 08b_decals 08c_ramp
"$V" -u scripts/skin.py ground streets houses trees
run 12_merge 13_layouts 13b_lapcut 13c_ailine 13d_apex 14b_decalfit 14_csp 15_materials
echo "all done $(date +%T)"
