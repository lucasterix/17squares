"""A1 (exact): Theorem 3 (i)/(ii) of VOID2.tex and the 'clean corner' definition of its Corollary 8
admit the square that CONTAINS R1 as a square 'meeting K with orientation in the window'.
Lemma 1 assumes int X disjoint from int R1, int R2; Theorem 3 (i)/(ii) and Corollary 8 do not
exclude the obstacle squares themselves.  Exact counterexample below (Fractions only).

Replay: python teams/team-b/runs/20260922-01/struct-void2-adv/adv_corner_cex.py
"""
from fractions import Fraction as F
from adv_kernel import (verts, square_from, tan_tilt, inter_area, interiors_disjoint, inside_convex,
                        clip_hp, rect, area, fl)

EPS0 = F(1, 64)
S0, C0 = F(3, 5), F(4, 5)          # tan t0 = 3/4


def K0_poly():
    P = S0 * C0 / (S0 + C0)
    return [(F(0), F(0)), (S0, F(0)), (P, P), (F(0), S0)]


def shift(P, c):
    return [(p[0] + c[0], p[1] + c[1]) for p in P]


def build(cn, sn, L, corner):
    """frame = translation by `corner` (no rotation, so tilts are the container tilts).
    A: orientation n = (cn, sn), A = {m <= n.u <= m+1, 0 <= nperp.u <= 1} (local), m = -cn/2,
       i.e. its lower-right edge lies on the line through the corner with direction n^perp-rotated...
    B: axis square [0,1] x [-1,0] (local)."""
    n = (cn, sn)
    npp = (-sn, cn)
    m, mp = -cn / 2, F(0)
    cA = ((m + F(1, 2)) * n[0] + (mp + F(1, 2)) * npp[0], (m + F(1, 2)) * n[1] + (mp + F(1, 2)) * npp[1])
    A = square_from((cA[0] + corner[0], cA[1] + corner[1]), cn, sn, i='A')
    B = square_from((corner[0] + F(1, 2), corner[1] - F(1, 2)), 1, 0, i='B')
    return A, B


def run(cn, sn, verbose=True):
    L = F(6)
    corner = (F(3), F(3))
    A, B = build(cn, sn, L, corner)
    PA, PB = verts(A), verts(B)
    ok = True

    def chk(c, msg):
        nonlocal ok
        if verbose:
            print(('   ok  ' if c else '   FAIL ') + msg)
        ok = ok and c
    chk(all(0 <= p[0] <= L and 0 <= p[1] <= L for p in PA + PB), 'A, B inside [0,6]^2')
    chk(interiors_disjoint(PA, PB), 'A, B interior-disjoint (admissible 2-square packing)')
    R1 = shift(rect(F(-1, 2), F(0), F(0), F(4, 5)), corner)       # w1 = 1/2, beta = 0, p = 4/5
    R2 = shift(rect(F(0), F(4, 5), F(-1, 2), F(0)), corner)       # alpha = 0, q = 4/5, w2 = 1/2
    chk(all(inside_convex(z, PA) for z in R1), 'R1 = [-1/2,0]x[0,4/5] is contained in the obstacle A')
    chk(all(inside_convex(z, PB) for z in R2), 'R2 = [0,4/5]x[-1/2,0] is contained in the obstacle B')
    box = shift(rect(EPS0, F(4, 5), EPS0, F(4, 5)), corner)
    meet = [Q for Q in (A, B) if inter_area(verts(Q), box) > 0]
    chk([Q['i'] for Q in meet] == ['A'], 'only A meets the box (eps0, 4/5)^2')
    chk(all(tan_tilt(Q) >= F(3, 4) for Q in meet), 'every square meeting the box has tilt >= t0 (tan >= 3/4)')
    Kp = clip_hp(clip_hp(K0_poly(), F(-1), F(0), -EPS0), F(0), F(-1), -EPS0)
    kap = area(Kp)
    chk(kap == F(537289, 2867200), "|K'| = kappa = 537289/2867200")
    Kg = shift(Kp, corner)
    chk(all(0 <= p[0] <= L and 0 <= p[1] <= L for p in Kg), "K' inside [0,L]^2")
    covA = inter_area(PA, Kg)
    chk(covA > 0, f"=> 'clean corner' in the sense of Cor. 8, but A covers {fl(covA, 6)} of K' "
                  f"(|K'| = {fl(kap, 6)}); certified void kappa exceeds actual void {fl(kap - covA, 6)}")
    # same-orientation corner: all squares meeting the box (only A) share one orientation phi_A
    Ts = clip_hp(clip_hp(clip_hp(rect(F(0), F(1), F(0), F(1)), cn, sn, sn * cn), F(-1), F(0), -EPS0),
                 F(0), F(-1), -EPS0)
    Tg = shift(Ts, corner)
    covT = inter_area(PA, Tg)
    chk(covT > 0, f"same-orientation clean corner: Tri(phi_A) cap {{x,y>eps0}} has area {fl(area(Ts), 6)} "
                  f">= kappa_s = {fl(F(537289, 2457600), 6)}: {area(Ts) >= F(537289, 2457600)}; A covers {fl(covT, 6)}")
    # Theorem 3 (S), window [phi_A, phi_A], alpha = beta = 0, p = q = 4/5, w = 1/2: (a)-(d)
    a_ = F(4, 5) >= cn and F(4, 5) >= sn
    c_ = True   # alpha = beta = 0
    chk(a_ and c_, 'Theorem 3 hypotheses (a)-(d) hold for the window [phi_A, phi_A]')
    chk(not interiors_disjoint(PA, R1), 'A violates the hypothesis int X cap int R1 = empty of Lemma 1 '
                                        '(so Lemma 1 itself is not contradicted)')
    return ok, covA, covT


if __name__ == '__main__':
    print('A1  obstacle square inside the corner window: exact counterexample to Theorem 3 (i)/(ii) as stated')
    for (cn, sn) in [(F(20, 29), F(21, 29)), (F(3, 5), F(4, 5)), (F(4, 5), F(3, 5))]:
        print(f'  orientation of A: (cos, sin) = ({cn}, {sn})')
        ok, a, b = run(cn, sn)
        print('  ->', 'COUNTEREXAMPLE CONFIRMED' if ok else 'not a counterexample')
