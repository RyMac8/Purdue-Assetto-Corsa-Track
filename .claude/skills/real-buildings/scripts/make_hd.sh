#!/bin/bash
# One detailed building from its spec to a preview file: make_hd.sh <id> [picture] [samples]   (needs build/hd from scripts/hd_tex.py)
K="$(cd "$(dirname "$0")" && { pwd -W 2>/dev/null || pwd; })"; . data/env.sh; D=data/buildings/$1; mkdir -p $D/out
"$V" $D/spec.py || exit 1
"$B" -b --factory-startup -P $K/build_hd.py -- data/buildings/$1.json $D/out ${2:-1024} ${3:-48} 2>&1 | grep -E "packed|baked|triangles|MISSING|Error|error|Traceback|line "
"$V" $K/finish_hd.py $1 && "$V" $K/export.py --one $1
