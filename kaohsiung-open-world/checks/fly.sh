#!/bin/bash
# fly.sh port name x y z yaw pitch: a free camera
NH=1 ./v.sh $1 $2 "GAME.playing||GAME.start('free',{st:[$3,$5,$6]});GAME.tele($3,$5,$6,$4);GAME.flyMode(true);GAME.P.y=$4;GAME.P.pitch=$7" 6
