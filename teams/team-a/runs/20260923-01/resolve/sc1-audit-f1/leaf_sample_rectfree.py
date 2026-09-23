"""Resolver sc1-audit-f1: assess the auditor's proposed non-vacuity control (cell-wide counts of OK leaves whose ROBUST test
fails without the 24 rectangles, sc1-audit/rects_loadbearing.py).  For every OK leaf of the chosen cells we evaluate the
EXACT rectangle-free point test (containment + eq:box, Lemma-2 quadrants kept, own kernel) at the leaf centre and its four
corners (only at sample points in the regime F > D).
 * A sample with exact margin <= 0 is a CERTIFIED witness (explicit separated vertex pair) that the rectangles are
   load-bearing on that leaf.
 * A leaf with all samples > 0 is NOT thereby certified rectangle-free-excludable (finite sample): discovery only.
Leaf boxes are read as data from the archived cert_k{k}r{r}.jsonl (statuses only select OK leaves).
Replay: /opt/homebrew/bin/python3 leaf_sample_rectfree.py 00 01 11   (writes out/leaf_sample_rectfree.json)"""
import json, os, sys
from fractions import Fraction as Fr
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import sc1f1_kernel as K
SRC = os.path.join(HERE, '..', '..', '..', '..', '..', '..', 'archive/packing17_proof_7pc6f5x7/responses/r3_20260922/family-B')
cells = sys.argv[1:] or ['00', '01', '11']
path = os.path.join(HERE, 'out', 'leaf_sample_rectfree.json')
out = json.load(open(path)) if os.path.exists(path) else {}
for cell in cells:
    k, r = int(cell[0]), int(cell[1])
    n = certified = 0; mn = None; ex = None
    for line in open(os.path.join(SRC, 'cert_k%dr%d.jsonl' % (k, r))):
        o = json.loads(line)
        if o['status'] != 'OK':
            continue
        n += 1
        a1, b1 = map(Fr, o['u1']); a2, b2 = map(Fr, o['u2'])
        pts = [((a1 + b1) / 2, (a2 + b2) / 2), (a1, a2), (a1, b2), (b1, a2), (b1, b2)]
        hit = False
        for (u1, u2) in pts:
            if K.wf(*K.frame(u1))[1] + K.wf(*K.frame(u2))[1] <= K.D:
                continue
            res = K.branch_margins(k, r, u1, u2, use_rects=False, use_l2=True)
            m = res['min_margin']
            if m is None:
                continue
            if mn is None or m < mn:
                mn = m
            if m <= 0 and not hit:
                hit = True
                if ex is None:
                    ex = [str(u1), str(u2), '%.6g' % float(m)]
        certified += hit
    out[cell] = {'OK_leaves': n, 'leaves_with_certified_rectfree_witness': certified,
                 'min_exact_sample_margin_float': None if mn is None else float(mn), 'first_witness_u1_u2_margin': ex}
    print('cell (%d,%d): OK leaves %d ; leaves with an exact rectangle-free witness at a sample point: %d ; min exact sample margin %.6g ; example %s'
          % (k, r, n, certified, float(mn), ex), flush=True)
    os.makedirs(os.path.join(HERE, 'out'), exist_ok=True)
    json.dump(out, open(path, 'w'), indent=1)
