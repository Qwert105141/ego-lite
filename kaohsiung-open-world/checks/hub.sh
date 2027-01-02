#!/bin/bash
# hub.sh PORT zone [w h] : (re)start one of my own test browsers and wait until the game is ready
P=$1; Z=${2:-z1}; W=${3:-960}; H=${4:-540}; O=$(cat w_hub_$P.pid 2>/dev/null); [ -n "$O" ] && kill -9 $O 2>/dev/null; sleep .5; LOW=1 setsid nohup node hub.js $P $Z real $W $H > w_hub_$P.log 2>&1 & sleep .4; pgrep -f "^node hub.js $P " | tail -1 > w_hub_$P.pid
for i in $(seq 1 24); do sleep 2; r=$(M=3 ./h.sh $P "APP.ready?1:0" 2>/dev/null); [ "$r" = 1 ] && break; done; M=8 ./h.sh $P "window.__hold=1;E.setWx('clear',1);E.setEnv(0,1);1" >/dev/null; echo "$P $r $((i*2))s $(./h.sh $P -e | cut -c1-400)"
