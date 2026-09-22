"""EXACT certificates (rational interval arithmetic, dtl_lib) for the DTL bound.
Part A: tilt multiset T_E1 = {0 x10, 36.62 x1, 39.80 x6} degrees, direction
        phi = 19.9 deg, h = 1.035, rho < lambda_min, L = 3.89  -> count <= 16.
Part B: universal (any tilts), phi = 0, h = 0.7071, rho = 0.7071, L = 3.535.
Every printed decision is an exact comparison of Fractions."""
from fractions import Fraction as F
from dtl_lib import lambda_bounds, M_lower, count_upper, SQ2, section_upper
import math

def certify(name, L, beta_deg, rel_angles_deg, h, rho, c0, need=16):
    """rel_angles_deg: folded relative angles alpha_i (exact rationals, degrees)
    of all squares w.r.t. the direction. Checks admissibility and the count."""
    L, h, rho, c0 = F(L), F(h), F(rho), F(c0)
    ok = True
    # admissibility: h <= M(alpha_i) (lower bound of M) and rho < lambda_i(h) (lower bound)
    for a in rel_angles_deg:
        a = F(a)
        if a == 0:
            M_lo, lam_lo = F(1), F(1)           # exact: alpha=0 -> M=1, lambda=1 (h<=1)
            if h > 1: ok = False; print("  FAIL h>1 at alpha=0")
        else:
            M_lo = M_lower(a); lam_lo = lambda_bounds(a, h)[0]
        if not (h <= M_lo): ok = False; print(f"  FAIL h <= M at alpha={float(a)}: h={float(h)} M_lo={float(M_lo)}")
        if not (0 < rho < lam_lo): ok = False; print(f"  FAIL rho < lambda at alpha={float(a)}: rho={float(rho)} lam_lo={float(lam_lo)}")
    tot, rows = count_upper(L, beta_deg, h, rho, c0)
    print(f"[{name}] L={L} ({float(L):.5f}) beta={beta_deg} h={h} rho={rho} ({float(rho):.6f}) c0={c0}")
    for k, S, m in rows:
        print(f"   line k={k:2d}  c={float(c0 + k*rho):.5f}  S_upper={float(S):.6f}  floor(S/h)={m}")
    print(f"   admissible={ok}  count_upper={tot}  need<={need}  ->  {'CERTIFIED' if ok and tot <= need else 'NOT certified'}")
    return ok and tot <= need

if __name__ == "__main__":
    print("=== Part A: T_E1, phi = 19.9 deg (balance direction) ===")
    # relative folded angles: |0-19.9| = 19.9 ; |36.62-19.9| = 16.72 ; |39.80-19.9| = 19.9
    rel = [F(199, 10)] * 10 + [F(1672, 100)] + [F(199, 10)] * 6
    h = F(1035, 1000)
    lam_lo = min(lambda_bounds(a, h)[0] for a in set(rel))
    print("   lambda_min lower bound =", float(lam_lo), "; M lower bounds =",
          [float(M_lower(a)) for a in sorted(set(rel))])
    rho = F(math.floor(lam_lo * 10**7) - 1, 10**7)     # rational, strictly below lam_lo
    A1 = certify("T_E1 @ L=3.89", F(389, 100), F(199, 10), rel, h, rho, F(327, 1000))
    # sanity (must NOT certify): same parameters at L_0 = 4.6756 (E1 exists there)
    print("--- sanity at L_0 (expected NOT certified; E1 exists below L_0) ---")
    A2 = certify("T_E1 @ L_0", F(11689, 2500), F(199, 10), rel, h, rho, F(327, 1000))
    print("\n=== Part B: universal, phi = 0, h = rho = 0.7071 ===")
    # universal admissibility (lemma.md): h in [1/2,1], rho < sqrt2 - h works for all alpha.
    h = F(7071, 10000); rho = F(7071, 10000)
    print("   sqrt2 lower bound - h =", float(SQ2[0] - h), " rho =", float(rho),
          " rho < sqrt2_lo - h :", rho < SQ2[0] - h)
    # the certify() helper takes explicit alphas; for the universal class the
    # binding alpha is 45 deg (lambda = sqrt2 - h) and alpha = 0 (M = 1): check both.
    B1 = certify("UNIV @ L=3.535", F(3535, 1000), 0, [F(0), F(45)], h, rho, F(7068, 10000))
    print("\nSUMMARY: A1 (T_E1, L=3.89) =", A1, "| A2 sanity at L_0 (expect False) =", A2,
          "| B1 (universal, L=3.535) =", B1)
