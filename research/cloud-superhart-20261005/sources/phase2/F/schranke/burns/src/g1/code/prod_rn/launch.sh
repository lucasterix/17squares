#!/bin/bash
# usage: launch.sh logname cmd...
log=$1; shift
nohup timeout 20000 "$@" > "$log" 2>&1 &
echo "launched $log pid $!"
