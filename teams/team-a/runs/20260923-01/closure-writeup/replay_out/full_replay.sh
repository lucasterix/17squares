#!/bin/sh
# Full replays (information only) with COPIES of the non-author adversaries' verifiers.
# Nothing is written outside closure-writeup/replay_out. See REPORT.md, section Reproduction.
R=/Users/lucas/Documents/ChatGPT/maths/17squares-team-a/teams/team-a/runs/20260923-01
C=$R/closure-writeup
PY="/opt/homebrew/bin/python3 -B"
cd $C/replay_out
perl -e 'alarm shift; exec @ARGV' 1150 $PY $C/replay_copies/ax_verify_copy.py $R/joint-x-decide/certs --mode X --procs 3 --out $C/replay_out/full_ax_X.json > full_ax_X.log 2>&1
perl -e 'alarm shift; exec @ARGV' 1190 $PY $C/replay_copies/ax_verify_copy.py $R/joint-x-decide/certs_R --mode R --sc1 --procs 3 --out $C/replay_out/full_ax_R.json > full_ax_R.log 2>&1
for cls in switch0 switch1 const00 const01 const10 const11; do
  perl -e 'alarm shift; exec @ARGV' 1150 $PY $C/replay_copies/xv_verify_copy.py certs $cls 3 > full_xv_certs_$cls.log 2>&1
done
echo XJ-DONE > full_part1.flag
cd $C/replay_copies
for i in 1 2 3 4 5 6; do
  perl -e 'alarm shift; exec @ARGV' 1190 $PY xverify.py $R/core-plus-x/cert2/r1_jb $C/replay_out/xreplay_r1_ck.jsonl --procs 3 --alarm 1080 --out $C/replay_out/xreplay_r1_summary.json >> $C/replay_out/xreplay_r1.log 2>&1
  grep -q "XREPLAY" $C/replay_out/xreplay_r1.log && break
done
echo R1-DONE > $C/replay_out/full_part2.flag
for i in 1 2 3 4 5 6 7 8 9 10 11 12; do
  perl -e 'alarm shift; exec @ARGV' 1190 $PY xverify.py $R/core-plus-x/cert2/r0_jb $C/replay_out/xreplay_r0_ck.jsonl --procs 3 --alarm 1080 --out $C/replay_out/xreplay_r0_summary.json >> $C/replay_out/xreplay_r0.log 2>&1
  grep -q "XREPLAY" $C/replay_out/xreplay_r0.log && break
done
echo ALL-DONE > $C/replay_out/full_done.flag
