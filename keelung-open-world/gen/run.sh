#!/bin/sh
# full rebuild from the traced map: roads and ground, houses, voxels, then export and the two checks side by side
cd "$(dirname "$0")" || exit 1
python3 -W ignore s4_world.py > "$KL_GEO/s4.log" 2>&1 && python3 -W ignore s5_build.py && python3 -W ignore s6_voxel.py && {
  python3 -W ignore s7_export.py --pic &
  python3 -W ignore audit.py > "$KL_GEO/audit.log" 2>&1 &
  python3 -W ignore drive.py > "$KL_GEO/drive.log" 2>&1 &
  wait; }
echo END
