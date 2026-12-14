#!/bin/bash
# One building from its spec to a previewable game file: make.sh <id> [picture size] [samples]
cd "$(dirname "$0")/../../../.." && . data/env.sh; K=.claude/skills/real-buildings/scripts; D=data/buildings/$1; mkdir -p $D/out
[ -f $D/spec.py ] && { "$V" $D/spec.py || exit 1; }
"$V" -c "import sys;sys.path.insert(0,'$K');from rb import *;import mats;mats.build(jload('data/buildings/$1.json'),'$D/out')" || exit 1
"$B" -b --factory-startup -P $K/build_blender.py -- data/buildings/$1.json $D/out $2 $3 2>&1 | grep -E "packed|geometry|baked|triangles|MISSING|Error|error|Traceback|line " ; "$V" $K/export.py --one $1
