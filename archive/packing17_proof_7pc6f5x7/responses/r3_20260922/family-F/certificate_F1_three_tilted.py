"""Family F — Theorem F1 certificate (Fraction only; floats printed for the eye only).

THEOREM F1 (at most three squares tilted beyond delta).  Let L <= L0 = 11689/2500 and let an
admissible packing of 17 unit squares in [0,L]^2 have at most 3 squares with tilt |t| > delta
("T"), the others ("A", at least 14) with |t| <= delta, and ALL tilts |t| <= b (tilts modulo
quarter turns, representatives in [-45,45] deg).  If the four exact conditions (C1),(C4'),(C4),
(C5) below hold for (delta, b, L0), no such packing exists.  Since every condition is monotone
in L (see REPORT.md), it suffices to certify them at L = L0.

Proof skeleton (full text in REPORT.md / F1_THEOREM.md):
 (0) FC1 (audited): 17 squares => a 5-chain (x- or y-chain of inscribed axis boxes) exists; its
     cost sum(boxes interior) + end costs (w+1/w)/2 >= 1 each is <= L.
 (C1) 2 + sigma + 2*bmin > L0 with sigma <= 1/w(delta), bmin <= 1/w(b): so a 5-chain with <= 2
     interior T's is impossible; the 5-chain is A T T T A (three T's interior, A's at the ends).
 (P) pinning of the T's along the chain direction: p2 in [1+bmin/2, L-1-5bmin/2],
     p3 in [1+3bmin/2, L-1-3bmin/2], p4 in [1+5bmin/2, L-1-bmin/2].
 (Z) zone: for a square of tilt t (|t| <= b), any line perpendicular to the chain direction at
     distance u < z(b) = w(b)/2 - room*sin(b)cos(b) from its centre meets it in an open chord of
     length > room := L0 - 4 sigma  (z decreasing in t since room*w(t) > 1/2; chord formulas
     1/cos t on the flat part and (w/2-u)/(sin t cos t) on the tip part).
 (C4) lines q_k = c + k*sigma, k=0..3, with L0-1-3sigma < c < sigma: every A-box (side >= sigma,
     bottom <= L0-1, top >= 1, inside [0,L0]) contains a line q_k with 0<=k<=3 (generic c).
 (C4') 5 sigma > L0: a line meets at most 4 A-boxes (disjoint open chords of length >= sigma);
     a line that also meets a T in a chord > room meets at most 3 A-boxes.
 (C5) for k=1,2,3: p_{k+1}^max - z < q_k < p_{k+1}^min + z, so lines 1,2,3 meet T1,T2,T3 in
     chords > room.  Then 14 <= sum_k n_k <= 4+3+3+3 = 13: contradiction.
"""
from fractions import Fraction as F
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from exact_kernel import w_enc, sc_enc

L0 = F(11689, 2500)

def certify(delta, delta_unit, b, b_unit='deg', L=L0, verbose=True, tag=""):
    """Returns (ok, details).  delta, b rational; units 'deg' or 'rad'."""
    wd_lo, wd_hi = w_enc(delta, delta_unit)
    wb_lo, wb_hi = w_enc(b, b_unit)
    sc_lo, sc_hi = sc_enc(b, b_unit)
    sigma = 1 / wd_hi            # rational lower bound of 1/w(delta)  (A-box side >= sigma)
    bmin = 1 / wb_hi             # rational lower bound of 1/w(b)      (T-box side >= bmin)
    checks = []
    # (C1)
    c1 = 2 + sigma + 2 * bmin
    checks.append(("C1 five-chain with <=2 T's impossible: 2+sigma+2bmin > L", c1 > L, float(c1), float(L)))
    # (C4')
    checks.append(("C4' at most four A-boxes per line: 5 sigma > L", 5 * sigma > L, float(5 * sigma), float(L)))
    room = L - 4 * sigma
    checks.append(("room > 1/2 (monotonicity of the zone in t)", room > F(1, 2), float(room), 0.5))
    # zone lower bound z(b) >= wb_lo/2 - room*sc_hi
    z = wb_lo / 2 - room * sc_hi
    checks.append(("zone half-width z(b) > 0", z > 0, float(z), 0.0))
    # pinning ranges (lower bounds use bmin: valid since true box sides >= bmin)
    pmin = {2: 1 + bmin / 2, 3: 1 + 3 * bmin / 2, 4: 1 + 5 * bmin / 2}
    pmax = {2: L - 1 - 5 * bmin / 2, 3: L - 1 - 3 * bmin / 2, 4: L - 1 - bmin / 2}
    # window for c: covering (C4): L-1-3sigma < c < sigma ; zone (C5): pmax-z < c+k sigma < pmin+z
    lo = L - 1 - 3 * sigma; hi = sigma
    for k in (1, 2, 3):
        lo = max(lo, pmax[k + 1] - z - k * sigma)
        hi = min(hi, pmin[k + 1] + z - k * sigma)
    checks.append(("C4+C5 window for c non-empty: lo < hi", lo < hi, float(lo), float(hi)))
    ok = all(ch[1] for ch in checks)
    if verbose:
        print("== F1 certificate %s: delta = %s %s, b = %s %s, L = %s" % (tag, delta, delta_unit, b, b_unit, L))
        print("   sigma = %.9f (<= 1/w(delta)), bmin = %.9f (<= 1/w(b)), room = %.9f, z(b) >= %.9f"
              % (float(sigma), float(bmin), float(room), float(z)))
        for name, res, a, bb in checks:
            print("   [%s] %s   (%.9f vs %.9f)" % ("PASS" if res else "FAIL", name, a, bb))
        if ok:
            c = (lo + hi) / 2
            print("   witness phase c = %s (= %.9f); lines at c + k*sigma, k=0..3; window width %.3e"
                  % (c, float(c), float(hi - lo)))
        print("   VERDICT: %s" % ("EXCLUDED (all checks pass)" if ok else "NOT CERTIFIED"))
    return ok, (lo, hi)

def max_b_deg(delta, delta_unit, lo_deg, hi_deg, iters=30):
    """largest b (rational, degrees) in a bisection grid for which certify() passes; also
    checks that hi_deg fails (so the boundary is bracketed).  DISCOVERY of the threshold; each
    returned value is individually certified."""
    lo, hi = F(lo_deg), F(hi_deg)
    assert certify(delta, delta_unit, lo, verbose=False)[0]
    assert not certify(delta, delta_unit, hi, verbose=False)[0]
    for _ in range(iters):
        mid = (lo + hi) / 2
        if certify(delta, delta_unit, mid, verbose=False)[0]: lo = mid
        else: hi = mid
    return lo, hi

def main():
    total = 0; passed = 0; results = []
    cases = [
        ("F1-a  delta = 0 (exact axis A's), b = 8 deg", F(0), 'deg', F(8), 'deg', True),
        ("F1-b  delta = 1/2 deg, b = 8 deg", F(1, 2), 'deg', F(8), 'deg', True),
        ("F1-c  delta = 1/64 rad, b = 8 deg", F(1, 64), 'rad', F(8), 'deg', True),
        ("F1-d  delta = 1/2 deg, b = 8.1 deg", F(1, 2), 'deg', F(81, 10), 'deg', True),
        ("F1-e  delta = 1/64 rad, b = 7.46 deg", F(1, 64), 'rad', F(373, 50), 'deg', True),
        ("CONTROL-1 delta = 1/2 deg, b = 8.4 deg (must FAIL)", F(1, 2), 'deg', F(84, 10), 'deg', False),
        ("CONTROL-2 delta = 1/64 rad, b = 8.2 deg (must FAIL)", F(1, 64), 'rad', F(82, 10), 'deg', False),
        ("CONTROL-3 delta = 3 deg, b = 8 deg (must FAIL: sigma too small)", F(3), 'deg', F(8), 'deg', False),
    ]
    for tag, d, du, b, bu, expect in cases:
        ok, _ = certify(d, du, b, bu, tag=tag)
        total += 1
        good = (ok == expect); passed += good
        results.append((tag, ok, expect, good))
        print("   expected %s -> %s\n" % ("PASS" if expect else "FAIL", "OK" if good else "MISMATCH"))
    print("Threshold discovery (each bracket end individually certified):")
    for (d, du, name) in ((F(0), 'deg', 'delta=0'), (F(1, 2), 'deg', 'delta=1/2 deg'), (F(1, 64), 'rad', 'delta=1/64 rad')):
        lo, hi = max_b_deg(d, du, 7, 9)
        print("   %s: certified up to b = %.5f deg (fails at %.5f deg)" % (name, float(lo), float(hi)))
    print("\nDONE %d/%d checks behaved as expected." % (passed, total))
    return passed == total

if __name__ == "__main__":
    sys.exit(0 if main() else 1)
