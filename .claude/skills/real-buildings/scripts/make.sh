#!/bin/bash
# One building from its spec to a previewable game file: make.sh <id> [picture size] [samples]
K="$(cd "$(dirname "$0")" && { pwd -W 2>/dev/null || pwd; })"; cd "${RB_PROJECT:-$PWD}" && [ -f scripts/09_houses.py ] || { echo "run this from the track project folder, or set RB_PROJECT"; exit 1; }; . data/env.sh; D=data/buildings/$1; mkdir -p $D/out
[ -f $D/spec.py ] && { "$V" $D/spec.py || exit 1; }
"$V" -c "import sys;sys.path.insert(0,'$K');from rb import *;import mats;mats.build(jload('data/buildings/$1.json'),'$D/out')" || exit 1
"$B" -b --factory-startup -P $K/build_blender.py -- data/buildings/$1.json $D/out $2 $3 2>&1 | grep -E "packed|geometry|baked|triangles|MISSING|Error|error|Traceback|line " ; "$V" $K/export.py --one $1
