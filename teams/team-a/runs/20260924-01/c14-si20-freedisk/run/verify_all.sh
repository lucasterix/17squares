#!/bin/sh
# Full exact verification of the certificate (from teams/team-a/runs/20260924-01/c14-si20-freedisk).
#  1. trees: every certificate file is split into chunks (decompressed) and each chunk is checked in its own run
#  2. cover: p-box radius conditions, tilt coverage and the cover of F' in one run (--cover-only)
mkdir -p out/chunks out/verify_chunks
for f in run/r0/certs_0.jsonl.gz run/r0/certs_1.jsonl.gz run/r1/certs_0.jsonl.gz run/r1/certs_1.jsonl.gz \
         run/r2/certs_0.jsonl.gz run/r2/certs_1.jsonl.gz run/r3/certs_0.jsonl.gz run/r3/certs_1.jsonl.gz; do
  tag=$(echo $f | sed 's|run/||; s|/certs_|_|; s|.jsonl.gz||')
  gzip -dc $f | split -l 5 - out/chunks/${tag}_
done
sh run/verify_chunks.sh out/verify_chunks out/chunks/*
/opt/homebrew/bin/python3 cert/fd_verify.py --cover-only run/r*/certs_*.jsonl.gz
bad=0; for l in out/verify_chunks/*.log; do grep -q "FD VERIFY PASS" $l || { echo "NOT PASSED: $l"; bad=1; }; done
[ $bad -eq 0 ] && echo "ALL CHUNKS PASS"
