"""DISCOVERY scan (exact point margins, but a finite grid => discovery only): where is the rectangle-free relaxation
(containment + eq:box, Lemma-2 quadrants KEPT) NOT excluded in the regime F > D?  Grid u in {i/48}, |u| <= 19/48 < tan(pi/8),
plus u = +-33461/80782 (~ +-45 deg).  Replay: /opt/homebrew/bin/python3 scan_rectfree.py  (writes out/scan_rectfree.json)"""
import json, os, sys
from fractions import Fraction as Fr
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import sc1f1_kernel as K
us = [Fr(i, 48) for i in range(-19, 20)] + [Fr(33461, 80782), -Fr(33461, 80782)]
out = {}
for (k, r) in ((0, 0), (0, 1), (1, 1)):
    n = neg = 0; worst = None
    for u1 in us:
        for u2 in us:
            c1, s1 = K.frame(u1); c2, s2 = K.frame(u2)
            if K.wf(c1, s1)[1] + K.wf(c2, s2)[1] <= K.D:
                continue
            res = K.branch_margins(k, r, u1, u2, use_rects=False, use_l2=True)
            m = res['min_margin']; n += 1
            if m is None:
                continue
            if m <= 0:
                neg += 1
            if worst is None or m < worst[0]:
                worst = (m, str(u1), str(u2))
    out['%d%d' % (k, r)] = {'regime_points': n, 'rectfree_not_excluded': neg, 'worst_margin_float': float(worst[0]),
                            'worst_u1': worst[1], 'worst_u2': worst[2]}
    print((k, r), out['%d%d' % (k, r)], flush=True)
os.makedirs(os.path.join(HERE, 'out'), exist_ok=True)
json.dump(out, open(os.path.join(HERE, 'out', 'scan_rectfree.json'), 'w'), indent=1)
