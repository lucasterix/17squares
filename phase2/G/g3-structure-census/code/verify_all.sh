#!/bin/bash
# Re-verify every exact certificate in certs/ with both checkers, and every tampered copy (*_neg*.json) must be rejected.
cd /Users/lucas/Documents/ChatGPT/maths/17squares-solo/phase2/G/g3-structure-census/code
P=/Users/lucas/Documents/ChatGPT/maths/17squares-solo/phase1/venv/bin/python
N=/opt/homebrew/bin/node
pos=0; posok=0; neg=0; negok=0
for f in ../certs/cert_*.json; do
  case "$f" in *_neg*) continue;; esac
  pos=$((pos+1)); $P make_cert_g3.py check $f > /dev/null; a=$?; $N check_cert_g3.mjs $f > /dev/null; b=$?
  if [ $a -eq 0 ] && [ $b -eq 0 ]; then posok=$((posok+1)); else echo "POSITIVE FAIL $f py=$a node=$b"; fi
done
for f in ../certs/cert_*_neg*.json; do
  neg=$((neg+1)); $P make_cert_g3.py check $f > /dev/null; a=$?; $N check_cert_g3.mjs $f --expect-fail > /dev/null; b=$?
  if [ $a -ne 0 ] && [ $b -eq 0 ]; then negok=$((negok+1)); else echo "NEGATIVE NOT REJECTED $f py=$a node=$b"; fi
done
echo "certificates accepted by both: $posok/$pos ; tampered rejected by both: $negok/$neg"
[ $posok -eq $pos ] && [ $negok -eq $neg ]
