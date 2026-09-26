#!/bin/bash
# usage: waitfor.sh <file> <egrep-pattern> <maxsec (<=460)>
f=$1; p=$2; m=${3:-300}; [ $m -gt 460 ] && m=460
i=0
while [ $i -lt $m ]; do
  if grep -Eq "$p" "$f" 2>/dev/null; then exit 0; fi
  sleep 5; i=$((i+5))
done
exit 1
