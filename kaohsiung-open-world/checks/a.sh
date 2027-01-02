#!/bin/bash
# a.sh name x y z tx tz pitch [frames] : picture from the air, without the hero's panels
NH=1 timeout 70 ./v.sh ${PO:-8201} "$1" "GAME.goto($2,$4)" ${8:-20} "const P=GAME.P;if(P.veh)GAME.leave(true);P.fly=true;P.x=$2;P.y=$3;P.z=$4;P.yaw=P.by=Math.atan2($5-($2),-($6-($4)));P.pitch=$7;P.vx=P.vy=P.vz=0" > /dev/null
