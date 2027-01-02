#!/bin/bash
# pos.sh port name x z yaw [pitch]: free mode, hero standing there
NH=${NH:-0} ./v.sh $1 $2 "GAME.playing||GAME.start('free',{st:[$3,$4,$5]});GAME.tele($3,$4,$5);GAME.P.pitch=${6:--.05}" 24
