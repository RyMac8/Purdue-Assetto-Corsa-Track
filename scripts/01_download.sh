#!/bin/bash
# Step 1: LiDAR tiles (USGS 3DEP, Indiana 2017-18 collection). Skips tiles already complete.
cd "$(dirname "$0")/.."
B=https://rockyweb.usgs.gov/vdelivery/Datasets/Staged/Elevation/LPC/Projects/IN_Indiana_Statewide_LiDAR_2017_B17/IN_Statewide_Opt2_B2_2017/LAZ
for t in 30001885 30001880 29951885 29951880 29901885 29901880; do
  f=USGS_LPC_IN_Indiana_Statewide_LiDAR_2017_B17_in2018_${t}_12.laz
  [ -f data/lidar/$t.laz ] && { echo "$t already here"; continue; }
  for try in $(seq 1 40); do      # resumes a partial file after every dropped connection
    curl -fsSL -C - --connect-timeout 30 --speed-limit 2000 --speed-time 30 -A "ac-track-builder/0.1" -o data/lidar/$t.part "$B/$f" && { mv data/lidar/$t.part data/lidar/$t.laz; break; }
    echo "$t try $try: $(stat -c %s data/lidar/$t.part 2>/dev/null) bytes"; sleep 5
  done
  ls -l data/lidar/
done
