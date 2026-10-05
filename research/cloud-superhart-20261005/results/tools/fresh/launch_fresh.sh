#!/bin/bash
# Startet fresh_cert.sh im Hintergrund mit der Cloud-Umgebung; protokolliert die PID in fresh/logs/pids.txt.
# usage: launch_fresh.sh TREE FAM NID TAG
W=/home/user/17squares/research/cloud-superhart-20261005/work
source $W/env.sh
mkdir -p $W/fresh/logs
nohup $W/fresh/tools/fresh_cert.sh "$1" "$2" "$3" "$4" > $W/fresh/logs/$2_$3_$4.log 2>&1 &
echo "$! $1 $2 $3 $4 $(date -u +%H:%M:%S)" >> $W/fresh/logs/pids.txt
