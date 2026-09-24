#!/bin/zsh
# mov-d (run-04): restricted verification (my byte-identical c14x_verify.py copy, 2 procs):
# all si-4 mpairs jobs + the complete si-4 mtriples jobs of {h,h,d},{h,h,e},{b,h,h},{h,h,h},
# {b,h,d},{h,d,e} (verify_v2a_jobs.json; singles are always verified by the verifier).
D=/Users/lucas/Documents/ChatGPT/maths/17squares-team-a/teams/team-a/runs/20260923-03/c14r2-shards/mov-d
cd $D
/opt/homebrew/bin/python3 -c "
import json,hashlib
jobs=json.load(open('verify_v2a_jobs.json'))
with open('verify_v2a_sha256.txt','w') as fh:
    for j in jobs:
        p='certs/'+j+'.jsonl.gz'
        fh.write(hashlib.sha256(open(p,'rb').read()).hexdigest()+'  '+p+'\n')
"
echo "START verify_v2a $(date)" >> stages.log
C14X_VERIFY_JOBS=$D/verify_v2a_jobs.json C14X_VERIFY_PROCS=2 /opt/homebrew/bin/python3 $D/c14x_verify.py $D/certs > $D/verify_v2a.log 2>&1
rc=$?
cp certs/verify.json verify_v2a.json
echo "END verify_v2a rc=$rc $(date)" >> stages.log
echo VDONE >> verify_v2a.log
