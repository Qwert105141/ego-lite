#!/bin/bash
# build the given zones at the same time (max 3)
cd work/kh; . ./env.sh; cd gen
for z in "$@"; do (s=$(date +%s); ZONE=$z python3 build.py > ../log/$z.txt 2>&1; echo "$z exit $? $(( $(date +%s) - s ))s") & done; wait
cd ..; for z in "$@"; do grep -h "Traceback\|Error\|no house\|no room\|street fur\|market" log/$z.txt; done
