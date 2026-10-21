"""sc1-audit: are the 24 pinned rectangles (eq:rows + Lemma 1) load-bearing?  Own leaf test with use_rects=False (Lemma-2
quadrants kept) on every OK leaf of cells (0,0), (0,1), (1,1).  Replay: /opt/homebrew/bin/python3 rects_loadbearing.py"""
import json, os
from fractions import Fraction as Fr
import sc1_exact as E
HERE = os.path.dirname(os.path.abspath(__file__))
SRC = os.path.join(HERE, '..', '..', '..', '..', '..', 'archive/packing17_proof_7pc6f5x7/responses/r3_20260922/family-B')
out = {}
for (k, r) in ((0, 0), (0, 1), (1, 1)):
    n = fails = 0; mn = None
    for l in open(os.path.join(SRC, 'cert_k%dr%d.jsonl' % (k, r))):
        o = json.loads(l)
        if o['status'] != 'OK':
            continue
        st, m = E.leaf_test(k, r, Fr(o['u1'][0]), Fr(o['u1'][1]), Fr(o['u2'][0]), Fr(o['u2'][1]), use_rects=False)
        n += 1; fails += st == 'FAIL'
        if m is not None and (mn is None or m < mn): mn = m
    out['%d%d' % (k, r)] = {'OK_leaves': n, 'fail_without_rects': fails, 'min_margin_float': float(mn)}
    print('cell (%d,%d) without the 24 rectangles: %d OK leaves, %d fail, min margin %.4g' % (k, r, n, fails, float(mn)), flush=True)
json.dump(out, open(os.path.join(HERE, 'out', 'rects_loadbearing.json'), 'w'), indent=1)
