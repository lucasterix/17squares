"""Generate code/run_regB.sh for rigorous region-B pieces: list of (tag, window as rational string, window double, lo, hi, slab)."""
import sys, math
from fractions import Fraction as Fr
ME = '/Users/lucas/Documents/ChatGPT/maths/17squares-solo/phase2/G/g4a-atlas-m2'
pieces = [p.split(':') for p in sys.argv[1:]]   # tag:w:lo:hi:slab  (w rational like 1/20; lo/hi/slab decimal strings)
L = ['#!/bin/bash', 'export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 NUMBA_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1',
     'PY=/Users/lucas/Documents/ChatGPT/maths/17squares-solo/phase1/venv/bin/python', 'ME=' + ME, 'cd $ME',
     'while pgrep -f "code/run_post.sh" > /dev/null; do sleep 20; done', 'echo "regB start $(date)" >> runs/regB.log']
for tag, w, lo, hi, slab in pieces:
    wf = Fr(w); wdeg = float(wf)
    kbb = math.ceil(math.sin(math.radians(wdeg)) * 1e8 + 1) / 1e8
    kff = math.ceil(math.sin(math.radians(2 * wdeg)) * 1e8 + 1) / 1e8
    kbb_r = '%d/100000000' % round(kbb * 1e8); kff_r = '%d/100000000' % round(kff * 1e8)
    wdbl = repr(wdeg * (1 + 1e-15))
    L += ['if [ -f runs/STOP_BATCH ]; then echo "STOP" >> runs/regB.log; exit 0; fi',
          'cd $ME/s42copy/code',
          'G4A_W=%s G4A_REGB=%s,%s,%s S42_KAPPA_BB=%s S42_KAPPA_FF=%s G4A_FAR_MAXNODES=20000 /usr/bin/time -p $PY bb_far.py regB ../cert/regB_%s.jsonl > ../runs/bb_regB_%s.log 2> ../runs/bb_regB_%s.time' % (w, lo, hi, slab, kbb_r, kff_r, tag, tag, tag),
          'echo "exit $? bb regB_%s $(date) $(grep -E \'^(user|sys)\' ../runs/bb_regB_%s.time | tr \'\\n\' \' \')" >> $ME/runs/regB.log' % (tag, tag),
          'cd $ME/s42copy/checker',
          "clang++ -O2 -ffp-contract=off -std=c++17 -DW_DEG_V=%s -DW_STR='\"%s\"' -DKAPPA_BB_V=%r -DKAPPA_FF_V=%r -DHANDOVER_V=50.5 -DCHAIN_SLAB_V=0.25 -DREGB_LO_V=%s -DREGB_HI_V=%s -DREGB_SLAB_V=%s -o check_regB_%s check_w.cpp" % (wdbl, w, kbb, kff, lo, hi, slab, tag),
          './check_regB_%s --domain regB ../cert/regB_%s.jsonl > ../runs/check_regB_%s.log 2>&1; echo "exit $? check regB_%s $(date)" >> $ME/runs/regB.log' % (tag, tag, tag, tag),
          './check_regB_%s --target 4.69 --domain regB ../cert/regB_%s.jsonl > ../runs/nc_regB_%s.log 2>&1; echo "exit $? NC raised target regB_%s (must be 1) $(date)" >> $ME/runs/regB.log' % (tag, tag, tag, tag),
          'cd $ME']
L.append('echo "regB done $(date)" >> runs/regB.log')
open(ME + '/code/run_regB.sh', 'w').write('\n'.join(L) + '\n')
print('\n'.join(L))
