"""atcbox_sample.py -- sampling soundness control for the certificate (COMPUTED, not a proof; exact arithmetic).
For random rational tilts m in I_7 and random rational points of REFUTED leaves, the ACTUAL square (tilt m, sign
-1) must violate ATC(a) on the leaf's named line (actual open chord, slot test).  For random points of KEPT
leaves and independent random tilts in I_7, pairs of actual squares must OVERLAP (exact separating axis).
Uses feas_search.py's actual-square routines (no octagon, no box enclosure).
Usage: /opt/homebrew/bin/python3 atcbox_sample.py [n]   -> ATCBOX SAMPLE PASS / FAIL
"""
import gzip, json, os, random, sys
from fractions import Fraction as Fr
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import atcbox as ab
import feas_search as fs
import atcbox_check as ck
n = int(sys.argv[1]) if len(sys.argv) > 1 else 400
random.seed(20260924)
cert = json.load(gzip.open(os.path.join(HERE, "cert", "atcbox_cert.json.gz"), "rt"))
bad = 0
for (i, j) in cert["refuted_boxes"]:
    assert i == j
    lo, hi = (Fr(x) for x in cert["intervals"][i])
    iv = ck.Interval(lo, hi, -1)
    kept, ref = ck.decode(cert["trees"][str(i)]["preorder"])
    rnd = lambda a, b: a + (b - a) * Fr(random.randint(0, 10 ** 6), 10 ** 6)
    for _ in range(n):
        node, li = random.choice(ref)
        (x0, x1), (y0, y1) = ck.leaf_box(iv.Z, node)
        z = (rnd(x0, x1), rnd(y0, y1)); m = rnd(lo, hi)
        ax, t, slots = ab.LINES[li]
        ch = fs.chord_actual(fs.actual_square(z, m, -1), ax, t)
        if ch is None or any(ch[0] >= E and ch[1] <= Sv for (E, Sv) in slots):
            bad += 1; print("SINGLE FAIL", node, li, z, m)
    for _ in range(n):
        a, b = random.choice(kept), random.choice(kept)
        za = tuple(rnd(*r) for r in ck.leaf_box(iv.Z, a)); zb = tuple(rnd(*r) for r in ck.leaf_box(iv.Z, b))
        if fs.separated(fs.actual_square(za, rnd(lo, hi), -1), fs.actual_square(zb, rnd(lo, hi), -1)):
            bad += 1; print("PAIR FAIL", a, b)
    print("box (%d,%d): %d refuted-leaf samples, %d kept-pair samples" % (i, j, n, n))
print("ATCBOX SAMPLE PASS" if bad == 0 else "ATCBOX SAMPLE FAIL (%d)" % bad)
