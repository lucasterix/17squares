"""xa_m1.py -- auditor's independent replay of M1-GAP (area-scope Proposition M1).  Own code (xa_geom, xa_kernel).
Setting: period s = 3937/4000, d = V - 4s, h = s - d; band phases Pi = [d,s]^2; band cells
B_kl = [d + ks, s + ks] x [d + ls, s + ls]; probe set of a phase p: (p + sZ^2) n (0,V)^2.
Checks (exact):
  G1  |p* + sZ^2 n (0,V)^2| = 25 for p* = (d/2,d/2); 1D counts: 5 on (0,d), 4 on [d,s] (exact endpoint analysis
      + 400 exact rational samples); hence every non-band phase has >= 20 probes, every band phase 16.
  G2  A0 (tilt 0), X6 (tan(t/2) = 13/250), both centred (3/5,3/5): B_00 inside int Q, the other 15 band cells
      disjoint, one gap-centre probe, inside [0,V]^2.  E45 at g_11: misses all band cells, one gap-centre probe,
      inside [0,V]^2.  X6 width strictly between 5479/5000 and w(6 deg) (own kernel).
  G3  16 + lam <= 16 + 9 lam on [0,1] (linear; ends).
  G4  general non-band measures: J = [1/2, s+d-1/2]; for c_x in J the unit interval (c_x-1/2, c_x+1/2) contains
      exactly one point of p_x + sZ for every band coordinate p_x in [d,s] (exact inequalities), and for every p_x
      the set {c_x in J : two points} has length <= 1-s (exact inequalities |J| < 2s-1, plus 500 exact samples
      of p_x with the exact length computed); kappa < 9/8; E45 at g_11: band count 0 and <= 2 points of ANY
      coset (analytic; plus 2500 exact rational phases); final inequality 16(kappa-1)+2 < 4."""
from fractions import Fraction as Fr
import random
from xa_kernel import V, w_deg
from xa_geom import sq, inside_open, in_box, rect_in_open, rect_int_disjoint, width, in_diamond, \
    diamond_misses_rect, diamond_in_box

S = Fr(3937, 4000); D = V - 4 * S; H = S - D
BAND = {(k, l): ((D + k * S, S + k * S), (D + l * S, S + l * S)) for k in range(4) for l in range(4)}


def pts1(px):
    return [px + k * S for k in range(-3, 9) if 0 < px + k * S < V]


def coset(p):
    return [(x, y) for x in pts1(p[0]) for y in pts1(p[1])]


def main():
    ok = True
    assert D == Fr(3693, 5000) and H == Fr(4913, 20000)
    pstar = (D / 2, D / 2)
    G = coset(pstar)
    g1 = len(G) == 25
    # 1D analysis: p in (0,d): p>0, p+4s < d+4s = V, p+5s > 5s > V, p-s < 0 -> 5 points; p in [d,s]: p+3s <= 4s < V,
    # p + 4s >= d + 4s = V (not in the open interval), p - s <= 0 -> 4 points
    g1b = (4 * S + D == V) and (5 * S > V) and (0 < D < S)
    rnd = random.Random(20260924)
    samp_ok = True
    for _ in range(400):
        px = Fr(rnd.randrange(1, 10 ** 6), 10 ** 6) * S           # in (0, s)
        n = len(pts1(px))
        samp_ok &= (n == 5) if px < D else (n == 4)
    for px in (D, S, (D + S) / 2):
        samp_ok &= len(pts1(px)) == 4
    print(f'(G1) gap-centre coset has {len(G)} probes in (0,V)^2: {g1}; 1D counts 5 on (0,d), 4 on [d,s]: '
          f'{g1b} (analytic) / {samp_ok} (400 exact samples + endpoints)')
    ok &= g1 and g1b and samp_ok

    def band_one(Q, cell):
        return rect_in_open(Q, BAND[cell]) and all(rect_int_disjoint(Q, BAND[k]) for k in BAND if k != cell)
    A0 = sq(Fr(3, 5), Fr(3, 5), 0)
    X6 = sq(Fr(3, 5), Fr(3, 5), Fr(13, 250))
    w6 = w_deg(6)
    xw = width(X6)
    tilt_ok = Fr(5479, 5000) < xw < w6[0]
    for nm, Q in (('A0', A0), ('X6', X6)):
        b1 = band_one(Q, (0, 0)); gc = sum(1 for P in G if inside_open(Q, P)); ib = in_box(Q, V)
        print(f'(G2) {nm}: B_00 in int Q and 15 other cells disjoint (N_p = 1 for all p in Pi): {b1}; '
              f'gap-centre probes {gc}; inside [0,V]^2: {ib}')
        ok &= b1 and gc == 1 and ib
    print(f'(G2) X6 width {float(xw):.7f} in (5479/5000, w(6 deg) = {float(w6[0]):.7f}): {tilt_ok}')
    ok &= tilt_ok
    g11 = (S + D / 2, S + D / 2)
    e0 = all(diamond_misses_rect(g11, BAND[k]) for k in BAND)
    egc = sum(1 for P in G if in_diamond(g11, P)); eib = diamond_in_box(g11, V)
    print(f'(G2) E45 at g_11: misses all 16 band cells: {e0}; gap-centre probes {egc}; inside [0,V]^2: {eib}')
    ok &= e0 and egc == 1 and eib
    g3 = all(16 + lam <= 16 * (1 - lam) + 25 * lam for lam in (Fr(0), Fr(1)))
    print(f'(G3) 16 + lam <= 16(1-lam) + 25 lam at lam = 0, 1 (linear): {g3}')
    ok &= g3

    # G4
    J0, J1 = Fr(1, 2), S + D - Fr(1, 2)
    lenJ = J1 - J0
    band1 = (J0 - Fr(1, 2) >= 0) and (J1 + Fr(1, 2) <= S + D) and (J0 > S - Fr(1, 2)) and (J1 < D + Fr(1, 2))
    # for c_x in J: I = (c_x-1/2, c_x+1/2) is inside (0, s+d); contains p_x for p_x in [d,s] since c_x-1/2 < d and
    # c_x + 1/2 > s (strict, from J0 > s - 1/2 and J1 < d + 1/2); p_x + s >= d + s >= right end; p_x - s <= 0.
    geo = lenJ > 0 and lenJ < 2 * S - 1 and S > Fr(1, 2)
    meas_ok = True; worst = Fr(0)
    for _ in range(500):
        px = Fr(rnd.randrange(0, 10 ** 6), 10 ** 6) * S
        tot = Fr(0)
        for k in range(-3, 8):
            a, b = px + (k + 1) * S - Fr(1, 2), px + k * S + Fr(1, 2)   # c_x-set where both px+ks, px+(k+1)s in I
            lo, hi = max(a, J0), min(b, J1)
            if hi > lo:
                tot += hi - lo
        worst = max(worst, tot)
        meas_ok &= tot <= 1 - S
        if D <= px <= S:
            meas_ok &= tot == 0
    kappa = (1 + (1 - S) / lenJ) ** 2
    kap_ok = kappa < Fr(9, 8)
    print(f'(G4) J = [1/2, s+d-1/2], |J| = {float(lenJ):.6f} < 2s-1 = {float(2*S-1):.6f}: {geo}; band count 1 on J: {band1}; '
          f'two-point c_x-measure <= 1-s on 500 exact phases (max {float(worst):.6f} vs {float(1-S):.6f}): {meas_ok}; '
          f'kappa = {float(kappa):.6f} < 9/8: {kap_ok}')
    ok &= geo and band1 and meas_ok and kap_ok
    # E45 at g_11: <= 2 points of any coset (analytic: two points of one coset inside the open diamond have
    # L1 distance < sqrt2 < 2s, so they differ by a unit lattice step; no three pairwise unit-adjacent lattice points).
    ana = 2 * (2 * S) ** 2 > 4          # (2s)^2 > 2  <=>  2s > sqrt2
    mx = 0; bandzero = True
    for i in range(50):
        for j in range(50):
            p = (S * Fr(i, 50) + Fr(1, 997), S * Fr(j, 50) + Fr(1, 991))
            n = sum(1 for P in coset(p) if in_diamond(g11, P))
            mx = max(mx, n)
            if D <= p[0] <= S and D <= p[1] <= S:
                bandzero &= n == 0
    print(f'(G4) E45 at g_11: 2s > sqrt2: {ana}; max coset count over 2500 exact phases = {mx} (<= 2); '
          f'band phases give 0: {bandzero}')
    ok &= ana and mx <= 2 and bandzero
    fin = 16 * (kappa - 1) + 2 < 4
    print(f'(G4) 16((1-lam)+lam kappa) + 2 lam < 16 + 4 lam <= capacity for lam in (0,1]  <=>  16(kappa-1)+2 < 4: {fin}')
    ok &= fin
    print('XA M1 CHECK PASS' if ok else 'XA M1 CHECK FAIL')
    return ok


if __name__ == '__main__':
    import sys
    sys.exit(0 if main() else 1)
