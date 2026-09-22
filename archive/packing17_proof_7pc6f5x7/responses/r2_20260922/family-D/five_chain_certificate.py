"""
FIVE-CHAIN THEOREM -- Fraction-only certificate.   python3 five_chain_certificate.py

THEOREM (five-chain bound).  Let Q_1..Q_N, N >= 17, be unit squares with pairwise disjoint
interiors inside [0,L]^2, with tilt representatives t_i in [-45deg,45deg].  Let
b = max_i |t_i|.  Then      L >= 2 + 3/w(b),      w(t) = cos t + sin t.
More generally, if every 5-term sequence (t_1..t_5) of tilts occurring in the packing has
        cost(t_1..t_5) := sum_k 1/w(t_k) + mu(t_1) + mu(t_5) > L,   mu(t) = (w(t) - 1/w(t))/2,
then N <= 16.

PROOF SKETCH (full proof in REPORT.md / FIVE_CHAIN.tex).  B_i := centred axis-parallel closed
box of side 1/w(t_i) inscribed in Q_i.  Disjoint interiors of the Q_i give disjoint interiors
of the B_i, hence for every pair  |dx| >= (b_i+b_j)/2  or  |dy| >= (b_i+b_j)/2.  Containment
gives centre coordinates in [w(t_i)/2, L - w(t_i)/2].  The graph G whose edges are the pairs
with OPEN x-projections of the boxes intersecting is an interval graph, so chi(G) = omega(G).
A clique is pairwise y-separated: sorted by y its m members satisfy
L >= sum b_k + mu(t_first) + mu(t_last) = cost.  A colour class is pairwise x-separated and
satisfies the same inequality.  If every 5-sequence has cost > L then omega <= 4 and every
colour class has <= 4 members, so N <= 16.  Finally 1/w(t) + mu(t) = (w + 1/w)/2 >= 1 (AM-GM,
equality iff t = 0) and 1/w(t) >= 1/w(b) (w increases on [0,45deg]), so the minimum cost of
a 5-sequence with all |t_k| <= b is 2 + 3/w(b), attained by (0, b, b, b, 0).

WHAT IS CERTIFIED NUMERICALLY HERE (everything else is the analytic proof above):
  (C1)  2 + 3/w(7.45 deg) > V := 11689/2500  (so every admissible 17-packing with L <= V has
        a tilt of absolute value > 7.45 deg; this supersedes delta* = 5.3116 deg of (L2)).
  (C2)  the same quantity for b in {6.5, 7, 7.2, 7.44, 7.45, 7.46, 7.5} deg, compared with V,
        and with the four gap-band certificate values 4.685136 / 4.678204 / 4.677880 / 4.682206,
        showing the five-chain bound is strictly larger on each of those domains.
  (C3)  an exhaustive rational-mesh sanity check (NOT part of the proof) that no 5-sequence
        drawn from a mesh of tilts in [-b,b] has cost below 2 + 3/w(b); printed done/total.
No floating point enters any decision; floats are printed only "for the eye".
"""
from fractions import Fraction as F
import itertools, sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from exact_trig import w_enc, trig_enc, PI_LO, PI_HI

V = F(11689, 2500)
# rigorous enclosure of U (from E1): U = 4.6755300936045509516...
U_LO = F(46755300936045509, 10**16); U_HI = F(46755300936045510, 10**16)

def bound_lo(bdeg):
    """rational LOWER bound of 2 + 3/w(b)"""
    wlo, whi = w_enc(bdeg)
    return 2 + 3 / whi

def bound_hi(bdeg):
    wlo, whi = w_enc(bdeg)
    return 2 + 3 / wlo

def cost_enclosure(tilts_deg):
    """enclosure (lo,hi) of cost(t_1..t_5) for nonnegative rational degree tilts"""
    lo = F(0); hi = F(0)
    for k, t in enumerate(tilts_deg):
        wlo, whi = w_enc(abs(t))
        lo += 1/whi; hi += 1/wlo
        if k in (0, len(tilts_deg)-1):
            # mu = (w - 1/w)/2 ; increasing in w
            lo += (wlo - 1/wlo)/2; hi += (whi - 1/whi)/2
    return lo, hi

def main():
    print("pi enclosure width %.2e" % float(PI_HI - PI_LO))
    ok_all = True
    # ---- C1
    b0 = F(745, 100)
    lo = bound_lo(b0)
    c1 = lo > V
    ok_all &= c1
    print("(C1) 2 + 3/w(%s deg) >= %s ~ %.9f  ;  V = %.6f  ;  margin %.3e  [%s]"
          % (b0, lo.limit_denominator(10**12), float(lo), float(V), float(lo - V), "PASS" if c1 else "FAIL"))
    # ---- C2
    print("(C2) table of the five-chain bound (rational lower bounds, printed as decimals for the eye):")
    gap = {"A(6,7)": (F(7), F(4685136, 10**6)), "B(5.35,7)": (F(7), F(4678204, 10**6)),
           "C(6,7.2)": (F(72, 10), F(4677880, 10**6)), "D(5.35,6.5)": (F(65, 10), F(4682206, 10**6))}
    for bdeg in (F(65,10), F(7), F(72,10), F(744,100), F(745,100), F(746,100), F(75,10), F(8)):
        lo = bound_lo(bdeg); hi = bound_hi(bdeg)
        print("   b = %5s deg : bound in [%.9f, %.9f]   > V ? %s   > U ? %s"
              % (bdeg, float(lo), float(hi), lo > V, lo > U_HI))
    for name, (bdeg, gb) in gap.items():
        lo = bound_lo(bdeg)
        better = lo > gb
        ok_all &= better
        print("   domain %-12s: five-chain %.6f  vs gap-band certificate %.6f  -> strictly larger: %s"
              % (name, float(lo), float(gb), better))
    # ---- C3 mesh sanity check (not a proof ingredient)
    b = F(745, 100)
    mesh = [F(k, 2) for k in range(0, 15)] + [b]   # 0 .. 7.0 step 0.5 deg, plus b itself
    target_hi = bound_hi(b)   # any cost must be >= target (we compare cost_lo against target_hi
                              # to be safe: a genuine violation would show cost_hi < target_lo)
    total = 0; done = 0; viol = 0
    # ends and interior: exploit symmetry only in the *mesh* choice (all 5 free)
    for seq in itertools.product(mesh, repeat=5):
        total += 1
        clo, chi = cost_enclosure(seq)
        if chi < bound_lo(b):
            viol += 1
        done += 1
        if done % 200000 == 0:
            print("   ... mesh check %d/%d" % (done, total), flush=True)
    print("(C3) mesh sanity: %d/%d sequences checked, %d with cost provably below 2+3/w(b)  [%s]"
          % (done, len(mesh)**5, viol, "consistent" if viol == 0 else "INCONSISTENT"))
    ok_all &= (viol == 0) and (done == len(mesh)**5)
    print("VERDICT:", "ALL CHECKS PASS" if ok_all else "SOME CHECK FAILED")
    return ok_all

if __name__ == "__main__":
    ok = main()
    sys.exit(0 if ok else 1)
