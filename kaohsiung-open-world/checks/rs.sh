#!/bin/bash
# rs.sh port name progs...: swap shaders, draw the same view once more, take the picture
P=$1; N=$2; shift 2; ./sh.sh $P "$@"; M=20 ./h.sh $P "(()=>{GAME.frame(.001);GAME.frame(.001);E.gl.finish();return E.gl.getError()})()"; M=30 ./h.sh $P -s $N
