#!/bin/bash
# compact summary of batch outputs
ME=/Users/lucas/Documents/ChatGPT/maths/17squares-solo/phase2/G/g4a-atlas-m2
cd $ME/runs
echo "== batch.log"; cat batch.log 2>/dev/null | tail -12
for f in barriers_py.log m2_relax_py.log m2_profile_py.log m2_scan_py_hfix.log m2_nlp_py_D.log m2_nlp_py_B.log m2_box_py.log m2_scan_py_h36.log m2_nlp_py_A.log m2_scan_py_full.log; do
  if [ -f $f ]; then echo "== $f ($(wc -l < $f) lines)"; fi
done
