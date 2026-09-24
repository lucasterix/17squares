#!/bin/sh
# usage: verify_chunks.sh LOGDIR file1 file2 ...   (each chunk verified in its own run, <= 1150 s)
LOG=$1; shift
for f in "$@"; do
  b=$(basename $f)
  if [ -f $LOG/$b.log ] && grep -q "FD VERIFY PASS" $LOG/$b.log; then continue; fi
  perl -e 'alarm shift; exec @ARGV' 1150 /opt/homebrew/bin/python3 cert/fd_verify.py --partial $f > $LOG/$b.log 2>&1
done
