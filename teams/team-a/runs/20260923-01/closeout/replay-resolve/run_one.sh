#!/bin/zsh
# usage: run_one.sh <tag> <cwd> <script> [outputs...]   (outputs relative to cwd)
tag=$1; cwd=$2; script=$3; shift 3
LOG=/Users/lucas/Documents/ChatGPT/maths/17squares-team-a/teams/team-a/runs/20260923-01/closeout/replay-resolve/logs
mkdir -p $LOG
cd $cwd
{ for f in "$@"; do echo "BEFORE $(shasum -a 256 $f)"; done } > $LOG/$tag.sha
s=$(perl -MTime::HiRes=time -e 'printf "%.2f", time')
perl -e 'alarm shift; exec @ARGV' 1500 /opt/homebrew/bin/python3 -B $script > $LOG/$tag.out 2>&1
rc=$?
e=$(perl -MTime::HiRes=time -e 'printf "%.2f", time')
{ for f in "$@"; do echo "AFTER $(shasum -a 256 $f)"; done } >> $LOG/$tag.sha
echo "rc=$rc seconds=$(echo "$e - $s" | bc)" > $LOG/$tag.rc
