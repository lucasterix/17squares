#!/bin/zsh
# mov-d RESUME: continue the checkpointed decoupled triple jobs of the two open si-4 multisets
# {a,h,h} (only sign mpm left; mmp is derived from it) and {c,h,h} (ppp, ppm partial; pmm, mpp,
# mpm, mmm fresh; pmp, mmp derived), then re-run the verifier.  Safe to interrupt at any time:
# only complete slices are recorded (certs/<job>.jsonl.gz + certs/mtriples_summary.json).
D=/Users/lucas/Documents/ChatGPT/maths/17squares-team-a/teams/team-a/runs/20260923-03/c14r2-shards/mov-d
cd $D
rm -f certs/*.jsonl.gz.tmp(N) certs/*.cont.json(N)
echo "START resume sel_resume.json $(date)" >> stages.log
/opt/homebrew/bin/python3 $D/c14x_cont.py run mtriples sel_resume.json --procs 2 --slice 1200 --depth 12 --symm >> $D/run_resume.log 2>&1
echo "END resume rc=$? $(date)" >> stages.log
C14X_VERIFY_PROCS=2 /opt/homebrew/bin/python3 $D/c14x_verify.py $D/certs > $D/verify_v3.log 2>&1
cp certs/verify.json verify_v3.json
