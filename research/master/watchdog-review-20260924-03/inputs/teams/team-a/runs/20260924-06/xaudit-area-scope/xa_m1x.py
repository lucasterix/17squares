"""xa_m1x.py -- auditor's EXTENSION of M1-GAP (not claimed by the producer): the general-phase-measure obstruction
at period s = 3937/4000 also holds on the profiles (45 ; x6^n6, 0^(16-n6)), n6 = 0..16, x6 = 2 atan(13/250).
For n6 >= 2 these points are outside CM9, F15, H16-R3, FC1b, ZB60, H16W and T12-RC (checked here exactly),
so the obstruction reaches the UNCOVERED part of U1, U1b, TP0 and TP1 (the producer's general-G statement is
only on (45;0^16), which F15 excludes).

Proof (written in REPORT.txt, section M1-X); exact facts checked here:
  X6 window Wx = [w/2, d+s-w/2]^2 (w = width of X6): (i) s - 1/(2w) < w/2 and d+s-w/2 < d + 1/(2w), so the open
  inscribed axis square (side 1/w) contains B_00; (ii) c + w/2 <= d+s, c - w/2 >= 0 (misses B_kl, (k,l) != (0,0),
  and lies in [0,V]^2).  Hence N_p = 1 at every band phase for every centre in Wx.
  lam1 = 1/cos t6 (longest horizontal/vertical chord), ell = d+s-w (window side); ell < 2s - lam1 and ell < 2s - w.
  alpha = 1 + (lam1 - s)/ell (mean count on one line), beta = 1 + (w - s)/ell (mean number of lines),
  alpha0 = 1 + (1-s)/|J| (A0 on J = [1/2, s+d-1/2]).  Inequalities for all n6:
     mixed phases (capacity 20):  n0*alpha0 + n6*alpha + 2 <= 20;  doubly non-band (capacity 25):
     n0*alpha0^2 + n6*alpha*beta + 2 <= 25;  band phases: n0 + n6 + 0 <= 16.
Sanity (not proof): exact grid averages of N_p(X6) over the window for sample phases stay below the bounds."""
import sys
from fractions import Fraction as Fr
from xa_kernel import V
from xa_geom import sq, inside_open, in_box, rect_in_open, rect_int_disjoint, width
import xa_map as M

S = Fr(3937, 4000); D = V - 4 * S; H = S - D
BAND = {(k, l): ((D + k * S, S + k * S), (D + l * S, S + l * S)) for k in range(4) for l in range(4)}
m6 = Fr(13, 250)
C6 = (1 - m6 * m6) / (1 + m6 * m6); S6 = 2 * m6 / (1 + m6 * m6)
W6 = C6 + S6


def main():
    ok = True
    lo, hi = W6 / 2, D + S - W6 / 2
    inscr = (S - 1 / (2 * W6) < lo) and (hi < D + 1 / (2 * W6))
    circ = lo >= 0 and hi + W6 / 2 <= D + S and D + S <= V
    ell = hi - lo
    lam1 = 1 / C6
    geo = ell > 0 and ell < 2 * S - lam1 and ell < 2 * S - W6 and lam1 < 2 * S and W6 < 2 * S
    # spot-check the window corners and centre exactly with the polygon tests
    spot = True
    for cx in (lo, (lo + hi) / 2, hi):
        for cy in (lo, (lo + hi) / 2, hi):
            Q = sq(cx, cy, m6)
            spot &= in_box(Q, V) and rect_in_open(Q, BAND[(0, 0)]) and all(rect_int_disjoint(Q, BAND[k]) for k in BAND if k != (0, 0))
    print(f'(W) X6 window [{float(lo):.6f}, {float(hi):.6f}]^2, side {float(ell):.6f}: inscribed-square condition {inscr}; '
          f'circumscribed/container {circ}; ell < 2s - lam1 and < 2s - w: {geo}; 9 exact spot checks {spot}')
    ok &= inscr and circ and geo and spot
    alpha = 1 + (lam1 - S) / ell
    beta = 1 + (W6 - S) / ell
    J = S + D - 1
    a0 = 1 + (1 - S) / J
    ineq = True
    worst_m = worst_d = Fr(0)
    for n6 in range(17):
        n0 = 16 - n6
        mixed = n0 * a0 + n6 * alpha + 2
        dbl = n0 * a0 * a0 + n6 * alpha * beta + 2
        worst_m, worst_d = max(worst_m, mixed), max(worst_d, dbl)
        ineq &= mixed <= 20 and dbl <= 25
    print(f'(I) alpha0 = {float(a0):.6f}, alpha = {float(alpha):.6f}, beta = {float(beta):.6f}; max over n6 of the mixed-phase '
          f'total {float(worst_m):.4f} <= 20 and doubly-non-band total {float(worst_d):.4f} <= 25: {ineq}')
    ok &= ineq
    # check of the per-line bound, exact in c_x (continuous), sampled in c_y: for fixed c_y and a line y = y0 the
    # open chord of int Q translates rigidly with c_x, so the c_x-mean of the number of coset points on it is
    # (1/ell) * sum_q |(q - b, q - a) n [0, ell]|, (a, b) = chord at c_x = lo.  Required: <= alpha for every line.
    def pts1(px):
        return [px + k * S for k in range(-3, 9) if 0 < px + k * S < V]
    def chord_iv(cx, cy, y0):
        lo_, hi_ = None, None
        for A, B in ((C6, -cx * C6 + (y0 - cy) * S6), (-S6, cx * S6 + (y0 - cy) * C6)):
            e1, e2 = (-Fr(1, 2) - B) / A, (Fr(1, 2) - B) / A
            a, b = min(e1, e2), max(e1, e2)
            lo_ = a if lo_ is None else max(lo_, a)
            hi_ = b if hi_ is None else min(hi_, b)
        return (lo_, hi_) if hi_ > lo_ else None
    def line_mean(cy, y0, px):
        iv = chord_iv(lo, cy, y0)
        if iv is None:
            return Fr(0), Fr(0)
        a, b = iv
        tot = Fr(0)
        for q in pts1(px):
            u0, u1 = max(q - b, Fr(0)), min(q - a, ell)
            if u1 > u0:
                tot += u1 - u0
        return tot / ell, b - a
    san = True; mx_line = Fr(0); mx_len = Fr(0); nlines = 0
    NY = 48
    for j in range(NY + 1):
        cy = lo + ell * Fr(j, NY)
        for px in (Fr(1, 1000), D / 5, D / 3, D / 2, 2 * D / 3, D - Fr(1, 1000)):
            for py in (Fr(1, 1000), D / 2, D - Fr(1, 1000), D, (D + S) / 2, S):
                for y0 in pts1(py):
                    if not (cy - W6 / 2 < y0 < cy + W6 / 2):
                        continue
                    mean, clen = line_mean(cy, y0, px)
                    nlines += 1
                    mx_line = max(mx_line, mean); mx_len = max(mx_len, clen)
                    san &= mean <= alpha and clen <= lam1
    print(f'(S) per-line check, exact in c_x: {nlines} (c_y, line, phase) cases; max c_x-mean {float(mx_line):.6f} <= alpha '
          f'= {float(alpha):.6f}; max chord {float(mx_len):.6f} <= 1/cos t6 = {float(lam1):.6f}: {san}')
    ok &= san
    # the points (45; x6^n6, 0^(16-n6)), n6 >= 2, are excluded by none of the listed rules (exact widths)
    x6 = M.Tilt('gen', None, 2 * m6 - 2 * m6 ** 3 / 3, 2 * m6, W6, W6)   # 2 atan m in (2m - 2m^3/3, 2m) (alternating series); w exact
    t0 = M.Tilt('gen', None, Fr(0), Fr(0), Fr(1), Fr(1))
    unc = True
    for n6 in range(2, 17):
        P = [M.D(45)] + [x6] * n6 + [t0] * (16 - n6)
        hit, und = M.classify(P, M.RULES_ALL)
        unc &= hit == [] and und == []
    P1 = [M.D(45)] + [x6] + [t0] * 15
    h1, _ = M.classify(P1, M.RULES_ALL)
    print(f'(U) (45; x6^n6, 0^(16-n6)) for n6 = 2..16 excluded by no listed rule: {unc}; n6 = 1 excluded by {h1}')
    ok &= unc and h1 != []
    print('XA M1X CHECK PASS' if ok else 'XA M1X CHECK FAIL')
    return ok


if __name__ == '__main__':
    sys.exit(0 if main() else 1)
