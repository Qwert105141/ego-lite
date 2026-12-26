#!/bin/bash
# rebuild every zone, three at a time
one(){ ZONE=$1 python3 build.py > ../log/$1.txt 2>&1; echo "$1 done $?" >> ../log/all.txt; }; export -f one; : > ../log/all.txt; printf '%s\n' z1 z3 z2 z4 z5 z7 z6 z8 | xargs -P3 -I{} bash -c 'one {}'; python3 far.py > ../log/far.txt 2>&1; python3 routes.py > ../log/routes.txt 2>&1; echo all >> ../log/all.txt
