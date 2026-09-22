"""Regression (Fraction only): the FC4 twenty-box witness (8 A at tilt 0, 12 T at tilt 7.5 deg,
columns x = 1/2, 1+b/2, 1+3b/2, 1+5b/2, 3/2+3b, four rows) is REJECTED by the two-frame pair
model used in Family F's discovery runs (T-T: beta-box disjunction |n.d|>=1 or |n_perp.d|>=1;
A-A: axis boxes; A-T: axis-box disjunction AND beta-box disjunction with half-side (1+b)/2), and
is ACCEPTED by the single-frame box model (as FC4 states).  Also checks the identity behind the
A-T two-frame model: the inscribed axis box and the inscribed beta-box of the A-T Minkowski
octagon O = S_0 ∩ S_beta (S_* of half-side (1+w)/2) both have half-side (1+w)/(2w) = (1+b)/2
(exact rational identity given b = 1/w)."""
from fractions import Fraction as F
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from exact_kernel import trig_enc, w_enc

V = F(11689, 2500)
beta = F(15, 2)
clo, chi, slo, shi = trig_enc(beta)
wlo, whi = w_enc(beta)
# witness built as in FC4: T box side bT = 1/w (use the rational upper bound, as FC4 does)
bT = 1 / wlo; wT = whi
xs = [F(1, 2), 1 + bT / 2, 1 + 3 * bT / 2, 1 + 5 * bT / 2, F(3, 2) + 3 * bT]
pts = []
for k in (0, 4):
    for r in range(4): pts.append((xs[k], F(1, 2) + r, 'A'))
for k in (1, 2, 3):
    for r in range(4): pts.append((xs[k], wT / 2 + r * bT, 'T'))

def box_ok(p, q):
    (x1, y1, t1), (x2, y2, t2) = p, q
    s = {'A': F(1), 'T': bT}
    sep = (s[t1] + s[t2]) / 2
    return abs(x1 - x2) >= sep or abs(y1 - y2) >= sep

def twoframe_ok(p, q):
    """sound REJECTION test: uses enclosures so that 'rejected' is certain.
    For T-T we need: |n.d| >= 1 or |n_perp.d| >= 1 (same tilt).  We compute upper bounds of
    |n.d| and |n_perp.d|; if both upper bounds < 1 the pair is certainly rejected."""
    (x1, y1, t1), (x2, y2, t2) = p, q
    dx, dy = x2 - x1, y2 - y1
    if t1 == 'A' and t2 == 'A':
        ok = abs(dx) >= 1 or abs(dy) >= 1
        return ok, (not ok)
    # upper bounds of |n.d| and |n_perp.d|
    nd_hi = abs(dx) * chi + abs(dy) * shi
    npd_hi = abs(dx) * shi + abs(dy) * chi
    if t1 == 'T' and t2 == 'T':
        rejected = nd_hi < 1 and npd_hi < 1
        return (not rejected), rejected
    h = (1 + bT) / 2   # (1+b)/2 with b an UPPER bound of 1/w -> h is an upper bound; for a sound
                       # rejection of the beta-box clause we need |n.d| < true h: use h_lo = (1 + 1/whi)/2
    h_lo = (1 + 1 / whi) / 2
    axis_ok = abs(dx) >= h or abs(dy) >= h
    beta_rejected = nd_hi < h_lo and npd_hi < h_lo
    return axis_ok and not beta_rejected, beta_rejected or (not axis_ok)

def main():
    n = len(pts); pairs = 0; box_pass = 0; tf_rejected = 0; first = None
    for i in range(n):
        for j in range(i + 1, n):
            pairs += 1
            if box_ok(pts[i], pts[j]): box_pass += 1
            ok, rej = twoframe_ok(pts[i], pts[j])
            if rej:
                tf_rejected += 1
                if first is None: first = (pts[i], pts[j])
    print("FC4 twenty-box witness at L = V, beta = 7.5 deg: %d points, %d pairs" % (n, pairs))
    print("  single-frame box model: %d/%d pairs pass (expected 190/190)" % (box_pass, pairs))
    print("  two-frame model: %d pairs CERTAINLY REJECTED (expected > 0)" % tf_rejected)
    if first:
        (x1, y1, t1), (x2, y2, t2) = first
        print("  first rejected pair: %s at (%.6f, %.6f) and %s at (%.6f, %.6f), displacement (%.6f, %.6f)"
              % (t1, float(x1), float(y1), t2, float(x2), float(y2), float(x2 - x1), float(y2 - y1)))
    # identity check for the A-T two-frame half-side
    b_sym = F(1)  # symbolic check: (1+w)/(2w) == (1 + 1/w)/2 for rational w
    for w in (F(11, 10), F(1129441, 1000000), F(3, 2)):
        assert (1 + w) / (2 * w) == (1 + 1 / w) / 2
    print("  identity (1+w)/(2w) = (1+1/w)/2 verified on three rationals (A-T inscribed boxes of O)")
    ok = (box_pass == pairs) and tf_rejected > 0
    print("VERDICT:", "REGRESSION OK (box accepts, two-frame rejects)" if ok else "FAILURE")
    return ok

if __name__ == "__main__":
    sys.exit(0 if main() else 1)
