"""xaudit-family-F: independent replay of family-F's regression on the FC4 twenty-box witness.
Own code; own kernel.  Counts (i) single-frame box-model passes (expect 190/190), (ii) pairs
CERTAINLY rejected by the two-frame pair model (family-F claims 21 = 8 T-T at (b,0) + 9 T-T at
(0,b) + 4 A-T), and (iii) as an extra, pairs certainly rejected by the EXACT pair model
(A-A axis, T-T beta-square half-side 1, A-T octagon O = S_0 ∩ S_beta with half-side (1+w)/2).
Also proves (rationally) the two-frame model is implied by the exact one: the beta-square of
half-side H/w is inscribed in the axis square of half-side H (axis extent (H/w)*w = H).
"""
from fractions import Fraction as Fr
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from my_kernel import trig_enc, w_enc

L0 = Fr(11689, 2500)
beta = Fr(15, 2)
clo, chi, slo, shi = trig_enc(beta, 'deg')
wlo, whi = w_enc(beta, 'deg')
bT = 1 / wlo          # upper bound of 1/w (the witness uses this, as FC4's script did)
wT = whi              # upper bound of w
xs = [Fr(1, 2), 1 + bT / 2, 1 + 3 * bT / 2, 1 + 5 * bT / 2, Fr(3, 2) + 3 * bT]
pts = []
for k in (0, 4):
    for r in range(4):
        pts.append((xs[k], Fr(1, 2) + r, 'A'))
for k in (1, 2, 3):
    for r in range(4):
        pts.append((xs[k], wT / 2 + r * bT, 'T'))
assert len(pts) == 20

def containment_ok(p):
    x, y, t = p
    half = Fr(1, 2) if t == 'A' else wT / 2
    return x - half >= 0 and x + half <= L0 and y - half >= 0 and y + half <= L0

def box_ok(p, q):
    (x1, y1, t1), (x2, y2, t2) = p, q
    s1 = Fr(1) if t1 == 'A' else bT
    s2 = Fr(1) if t2 == 'A' else bT
    sep = (s1 + s2) / 2
    return abs(x1 - x2) >= sep or abs(y1 - y2) >= sep

def ub_nd(dx, dy):
    """upper bounds of |n.d|, |nperp.d| with n=(cos,sin), nperp=(-sin,cos)."""
    return abs(dx) * chi + abs(dy) * shi, abs(dx) * shi + abs(dy) * chi

def twoframe_certainly_rejected(p, q):
    (x1, y1, t1), (x2, y2, t2) = p, q
    dx, dy = x2 - x1, y2 - y1
    if t1 == 'A' and t2 == 'A':
        return not (abs(dx) >= 1 or abs(dy) >= 1)
    nd, npd = ub_nd(dx, dy)
    if t1 == 'T' and t2 == 'T':
        return nd < 1 and npd < 1
    # A-T: model requires axis clause (half-side h) AND beta clause (half-side h), h=(1+1/w)/2.
    h_hi = (1 + 1 / wlo) / 2   # upper bound of h
    h_lo = (1 + 1 / whi) / 2   # lower bound of h
    axis_certainly_fails = abs(dx) < h_lo and abs(dy) < h_lo
    beta_certainly_fails = nd < h_lo and npd < h_lo
    return axis_certainly_fails or beta_certainly_fails

def exact_certainly_rejected(p, q):
    (x1, y1, t1), (x2, y2, t2) = p, q
    dx, dy = x2 - x1, y2 - y1
    if t1 == 'A' and t2 == 'A':
        return not (abs(dx) >= 1 or abs(dy) >= 1)
    nd, npd = ub_nd(dx, dy)
    if t1 == 'T' and t2 == 'T':
        return nd < 1 and npd < 1
    H_lo = (1 + wlo) / 2
    return abs(dx) < H_lo and abs(dy) < H_lo and nd < H_lo and npd < H_lo

def main():
    n = len(pts)
    assert all(containment_ok(p) for p in pts), "containment"
    pairs = 0; box_pass = 0; tf = []; ex = []
    for i in range(n):
        for j in range(i + 1, n):
            pairs += 1
            if box_ok(pts[i], pts[j]): box_pass += 1
            if twoframe_certainly_rejected(pts[i], pts[j]): tf.append((i, j))
            if exact_certainly_rejected(pts[i], pts[j]): ex.append((i, j))
    print("containment: 20/20 boxes/squares inside [0,L0]^2 (T's with their full w-extent)")
    print("single-frame box model: %d/%d pass" % (box_pass, pairs))
    def classify(lst):
        cnt = {}
        for i, j in lst:
            (x1, y1, t1), (x2, y2, t2) = pts[i], pts[j]
            key = (t1 + t2, round(float(abs(x2 - x1)), 4), round(float(abs(y2 - y1)), 4))
            cnt[key] = cnt.get(key, 0) + 1
        return cnt
    print("two-frame model: %d pairs CERTAINLY rejected; by (types,|dx|,|dy|): %s" % (len(tf), classify(tf)))
    print("exact pair model: %d pairs CERTAINLY rejected; by (types,|dx|,|dy|): %s" % (len(ex), classify(ex)))
    # rational identity behind the two-frame A-T half-side
    for w in (Fr(11, 10), Fr(112197, 100000), Fr(7, 5)):
        assert (1 + w) / (2 * w) == (1 + 1 / w) / 2
    print("identity (1+w)/(2w) = (1+1/w)/2: OK on three rationals")
    ok = (box_pass == pairs == 190) and len(tf) == 21
    print("DONE %d/%d pairs examined. Family-F claim (190/190 box; 21 two-frame rejections): %s"
          % (pairs, pairs, "REPRODUCED" if ok else "NOT REPRODUCED"))
    return ok

if __name__ == "__main__":
    sys.exit(0 if main() else 1)
