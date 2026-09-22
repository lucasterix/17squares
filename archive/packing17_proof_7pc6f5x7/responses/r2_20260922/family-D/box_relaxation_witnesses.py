"""
EXACT OBSTRUCTION WITNESSES for the single-frame l_inf ("box") relaxations.  Fraction only.
    python3 box_relaxation_witnesses.py

TYPED BOX RELAXATION (the exact content of Lemma `pair` + containment, with the additive
radii 1/(2w(t)) which are implied by that lemma):  centres c_i in [w(t_i)/2, L - w(t_i)/2]^2,
and for every pair  |dx| >= (b_i+b_j)/2  or  |dy| >= (b_i+b_j)/2,  b_i = 1/w(t_i).
UNIFORM RELAXATION (the relaxation actually used by the gap-band grid theorem): types A/T,
A-centres in [1/2, L-1/2]^2, T-centres in [1/2+eps, L-1/2-eps]^2, pairwise l_inf >= alpha
(AA), beta (AT), q (TT same sign), rho (TT opposite sign), with the five domain constants.
Every typed-feasible point is uniform-feasible.

W1  typed, domain [-1/2,1/2] u +-[6,7.5], L = V = 11689/2500 : 20 boxes (8 A at 0 deg,
    12 T at 7.5 deg).  Shows the typed box relaxation is FEASIBLE at L = V once b >= 7.5.
W2  typed, domain A = [-1/2,1/2] u +-[6,7], L = 4692/1000 : 20 boxes.  Shows the typed
    relaxation on domain A is feasible at 4.692; together with the five-chain theorem
    (infeasible below 2+3/w(7 deg) = 4.69199...) this pins its threshold to 1e-5, refuting
    the "infeasible until ~4.80 / 0.12 headroom" heuristic.
W3  uniform, domain [-3,3] u +-[6,7], L = V : 23 points (16 T, 7 A).  Shows that no argument
    using only the five uniform constants can exclude delta = 3 deg, whereas the typed
    five-chain theorem does (2 + 3/w(7) > V).
OVERLAP  for W1: two T-boxes side by side at displacement (b_T, 0) belong to squares whose
    interiors INTERSECT (all four separating axes fail strictly) -- the information lost.
"""
from fractions import Fraction as F
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from exact_trig import w_enc, trig_enc

V = F(11689, 2500)

def check_typed(points, L, tag):
    """points: list of (x, y, tdeg, b_hi, w_hi) with b_hi >= 1/w(t) and w_hi >= w(t) rational.
    Verifies containment and pairwise box separation using the *upper* bounds (sound for a witness:
    the true constraints are weaker than the ones checked)."""
    n = len(points); okc = True; okp = True
    for (x, y, t, bh, wh) in points:
        if not (x - wh/2 >= 0 and x + wh/2 <= L and y - wh/2 >= 0 and y + wh/2 <= L):
            okc = False
    pairs = 0
    for i in range(n):
        for j in range(i+1, n):
            xi, yi, ti, bi, wi = points[i]; xj, yj, tj, bj, wj = points[j]
            sep = (bi + bj)/2
            if not (abs(xi-xj) >= sep or abs(yi-yj) >= sep):
                okp = False
            pairs += 1
    print("  [%s] %d points, %d pairs checked: containment %s, pairwise separation %s"
          % (tag, n, pairs, "PASS" if okc else "FAIL", "PASS" if okp else "FAIL"))
    return okc and okp and pairs == n*(n-1)//2

def typed_witness(bdeg, L):
    """ATTTA columns: A's at tilt 0 (box 1, w 1), T's at tilt bdeg."""
    wlo, whi = w_enc(bdeg)
    bT = 1/wlo            # >= 1/w(b)   (upper bound of box side)
    wT = whi              # >= w(b)
    xs = [F(1,2), 1 + bT/2, 1 + 3*bT/2, 1 + 5*bT/2, F(3,2) + 3*bT]
    pts = []
    for k in (0, 4):
        for r in range(4):
            pts.append((xs[k], F(1,2) + r, 0, F(1), F(1)))
    for k in (1, 2, 3):
        for r in range(4):
            pts.append((xs[k], wT/2 + r*bT, bdeg, bT, wT))
    return pts

def overlap_check(bdeg):
    """two squares of tilt b at displacement d = (bT_hi, 0): show |n.d| < 1 for both edge normals
    (same tilt => only two distinct normals), hence interiors intersect."""
    clo, chi, slo, shi = trig_enc(bdeg)
    wlo, whi = w_enc(bdeg)
    bT = 1/wlo
    a1 = bT * chi     # >= |n_t . d| = bT cos t
    a2 = bT * shi     # >= |n_t^perp . d| = bT sin t
    ok = a1 < 1 and a2 < 1
    print("  [OVERLAP b=%s] displacement (%.6f, 0): |n_t.d| <= %.6f < 1, |n_t^perp.d| <= %.6f < 1 : %s"
          % (bdeg, float(bT), float(a1), float(a2), "interiors intersect (PASS)" if ok else "FAIL"))
    return ok

def uniform_witness_delta3(L):
    """domain [-3,3] u +-[6,7]; constants as in the gap-band theorem, taken as rational UPPER bounds."""
    w3lo, w3hi = w_enc(3); w4lo, w4hi = w_enc(4); w6lo, w6hi = w_enc(6); w7lo, w7hi = w_enc(7); w12lo, w12hi = w_enc(12)
    alpha_hi = 1/w3lo                     # AA bound 1/w(delta)
    beta_hi = (1 + w4hi)/(2*w7lo)          # AT bound min over domain = (1+w(a-delta... careful: min at t=7,s=3 -> w(4))
    q_hi = 1/w7lo                          # TT same sign
    rho_hi = (1 + w12hi)/(2*w7lo)          # TT opposite sign (not used: all T same sign)
    eps_hi = (w6hi - 1)/2
    # NOTE on beta: the theorem's beta is the minimum over t in [6,7], s in [-3,3] of
    # (1+w(t-s))/(2w(t)); the minimiser is t=7, s=3 (numerator smallest, denominator largest),
    # value (1+w(4))/(2w(7)).  For the witness we only need the pairwise l_inf distances to be
    # >= the constants, so an upper bound of each constant suffices.
    e = F(1,2) + eps_hi
    pts = []   # (x, y, type)
    for i in range(4):
        for j in range(4):
            pts.append((e + i*q_hi, e + j*q_hi, 'T'))
    yA = e + 3*q_hi + beta_hi
    for k in range(4):
        pts.append((F(1,2) + k*alpha_hi, yA, 'A'))
    xA = e + 3*q_hi + beta_hi
    for k in range(3):
        pts.append((xA, F(1,2) + k*alpha_hi, 'A'))
    # verify
    okc = True; okp = True; pairs = 0
    for (x, y, ty) in pts:
        lo = F(1,2) + (eps_hi if ty == 'T' else 0); hi = L - lo
        if not (lo <= x <= hi and lo <= y <= hi): okc = False
    for i in range(len(pts)):
        for j in range(i+1, len(pts)):
            xi, yi, ti = pts[i]; xj, yj, tj = pts[j]
            if ti == 'A' and tj == 'A': s = alpha_hi
            elif ti == 'T' and tj == 'T': s = q_hi
            else: s = beta_hi
            if not (abs(xi-xj) >= s or abs(yi-yj) >= s): okp = False
            pairs += 1
    n = len(pts)
    print("  [W3 uniform, delta=3, band 6-7, L=V] %d points (%d T, %d A), %d pairs: containment %s, separation %s"
          % (n, sum(1 for p in pts if p[2]=='T'), sum(1 for p in pts if p[2]=='A'), pairs,
             "PASS" if okc else "FAIL", "PASS" if okp else "FAIL"))
    print("     constants used (upper bounds): alpha %.6f beta %.6f q %.6f eps %.6f ; top A row y = %.6f, right A column x = %.6f"
          % (float(alpha_hi), float(beta_hi), float(q_hi), float(eps_hi), float(yA), float(xA)))
    return okc and okp and pairs == n*(n-1)//2

def main():
    ok = True
    print("W1: typed box relaxation, T tilt 7.5 deg, L = V")
    ok &= check_typed(typed_witness(F(15,2), V), V, "W1 typed b=7.5 L=V")
    ok &= overlap_check(F(15,2))
    print("W2: typed box relaxation, domain A (T tilt 7 deg), L = 4.692")
    ok &= check_typed(typed_witness(F(7), F(4692,1000)), F(4692,1000), "W2 typed b=7 L=4.692")
    ok &= overlap_check(F(7))
    print("W2': negative control -- the same 20-box family at L = V must FAIL for b = 7 (five-chain theorem)")
    bad = check_typed(typed_witness(F(7), V), V, "control b=7 L=V (expect FAIL)")
    ok &= (not bad)
    print("W3: uniform relaxation witness, delta = 3 deg")
    ok &= uniform_witness_delta3(V)
    print("VERDICT:", "ALL WITNESS CHECKS PASS (controls behaved)" if ok else "FAILURE")
    return ok

if __name__ == "__main__":
    sys.exit(0 if main() else 1)
